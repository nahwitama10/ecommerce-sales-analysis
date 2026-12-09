"""
Clean the raw TokoKita data and load it into a SQLite database.

Steps
  1. Standardise city names            (whitespace, casing, "Kota " prefix)
  2. Parse mixed-format order dates    (ISO and dd/mm/yyyy)
  3. Remove exact duplicate orders
  4. Fill missing categorical values   ("Unknown")
  5. Drop invalid order lines          (quantity <= 0)
  6. Derive revenue / profit columns
  7. Write data/processed/*.csv and data/tokokita.db

Run: python src/clean_data.py
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
DB = ROOT / "data" / "tokokita.db"


def log(step: str, before: int, after: int) -> None:
    print(f"  {step:<40} {before:>8,} -> {after:>8,}  ({before - after:+,} removed)" if before != after
          else f"  {step:<40} {after:>8,}")


def clean_customers(customers: pd.DataFrame, cities: pd.DataFrame) -> pd.DataFrame:
    c = customers.copy()
    raw_unique = c["city"].nunique()
    c["city"] = (c["city"].str.strip()
                 .str.replace(r"^kota\s+", "", case=False, regex=True)
                 .str.title())
    print(f"  city spellings normalised               {raw_unique:>8} -> {c['city'].nunique():>8} unique values")
    unknown = set(c["city"]) - set(cities["city"])
    assert not unknown, f"Unmapped cities: {unknown}"
    missing_age = c["age_group"].isna().sum()
    c["age_group"] = c["age_group"].fillna("Unknown")
    print(f"  missing age_group filled with 'Unknown' {missing_age:>8,}")
    c["signup_date"] = pd.to_datetime(c["signup_date"])
    return c.merge(cities, on="city", how="left")


def clean_orders(orders: pd.DataFrame) -> pd.DataFrame:
    o = orders.copy()
    n0 = len(o)
    o = o.drop_duplicates()
    log("exact duplicate orders dropped", n0, len(o))
    assert o["order_id"].is_unique

    iso = pd.to_datetime(o["order_date"], format="%Y-%m-%d %H:%M:%S", errors="coerce")
    dmy = pd.to_datetime(o["order_date"], format="%d/%m/%Y %H:%M", errors="coerce")
    print(f"  dd/mm/yyyy dates re-parsed              {int(iso.isna().sum()):>8,}")
    o["order_date"] = iso.fillna(dmy)
    assert o["order_date"].notna().all()

    missing_pm = o["payment_method"].isna().sum()
    o["payment_method"] = o["payment_method"].fillna("Unknown")
    print(f"  missing payment_method -> 'Unknown'     {missing_pm:>8,}")
    return o


def clean_items(items: pd.DataFrame) -> pd.DataFrame:
    i = items.copy()
    n0 = len(i)
    i = i[i["quantity"] > 0]
    log("order lines with quantity <= 0 dropped", n0, len(i))
    i["gross_revenue"] = i["quantity"] * i["unit_price"]
    i["net_revenue"] = i["gross_revenue"] - i["discount_amount"]
    i["cogs"] = i["quantity"] * i["unit_cost"]
    i["gross_profit"] = i["net_revenue"] - i["cogs"]
    return i


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    print("Cleaning raw data")
    cities = pd.read_csv(RAW / "cities.csv")
    customers = clean_customers(pd.read_csv(RAW / "customers.csv"), cities)
    orders = clean_orders(pd.read_csv(RAW / "orders.csv"))
    items = clean_items(pd.read_csv(RAW / "order_items.csv"))
    products = pd.read_csv(RAW / "products.csv")

    # orders that lost all their lines (should be none, but be safe)
    orders = orders[orders["order_id"].isin(items["order_id"])]

    tables = {"customers": customers, "orders": orders, "order_items": items,
              "products": products, "cities": cities}
    for name, df in tables.items():
        df.to_csv(OUT / f"{name}.csv", index=False)

    if DB.exists():
        DB.unlink()
    with sqlite3.connect(DB) as con:
        for name, df in tables.items():
            df2 = df.copy()
            for col in df2.select_dtypes("datetime").columns:
                df2[col] = df2[col].dt.strftime("%Y-%m-%d %H:%M:%S")
            df2.to_sql(name, con, index=False)
        con.executescript("""
            CREATE INDEX idx_orders_customer ON orders(customer_id);
            CREATE INDEX idx_orders_date     ON orders(order_date);
            CREATE INDEX idx_items_order     ON order_items(order_id);
            CREATE INDEX idx_items_product   ON order_items(product_id);
        """)
    print(f"\nClean tables written to {OUT}")
    print(f"SQLite database written to {DB}")
    for name, df in tables.items():
        print(f"  {name:<12} {len(df):>8,} rows")


if __name__ == "__main__":
    main()

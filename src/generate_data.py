"""
Generate a realistic synthetic e-commerce dataset for "TokoKita",
a fictional Indonesian online retailer (Jan 2023 - Dec 2024).

The simulation is behaviour-driven rather than purely random:
  * daily demand follows Indonesian shopping seasonality
    (Ramadan / Lebaran, payday, 9.9 / 10.10 / 11.11 / 12.12 campaigns)
  * repeat purchases follow a self-exciting process, so retention depends on
    acquisition channel, region (delivery experience) and customer engagement
  * marketing mix shifts toward paid acquisition in 2024
  * vouchers, payment method, delivery time and ratings are correlated

It also injects common real-world data quality issues (duplicates, mixed date
formats, inconsistent city names, missing values, invalid quantities) so the
cleaning step has something meaningful to do.

Output: data/raw/*.csv
Run:    python src/generate_data.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
START = pd.Timestamp("2023-01-01")
END = pd.Timestamp("2024-12-31")

# --------------------------------------------------------------------------- #
# Reference data
# --------------------------------------------------------------------------- #
# city, province, region, population weight, retention factor
CITIES = [
    ("Jakarta", "DKI Jakarta", "Java", 0.20),
    ("Surabaya", "Jawa Timur", "Java", 0.08),
    ("Bandung", "Jawa Barat", "Java", 0.08),
    ("Bekasi", "Jawa Barat", "Java", 0.06),
    ("Tangerang", "Banten", "Java", 0.06),
    ("Depok", "Jawa Barat", "Java", 0.04),
    ("Semarang", "Jawa Tengah", "Java", 0.045),
    ("Yogyakarta", "DI Yogyakarta", "Java", 0.04),
    ("Malang", "Jawa Timur", "Java", 0.03),
    ("Medan", "Sumatera Utara", "Sumatra", 0.06),
    ("Palembang", "Sumatera Selatan", "Sumatra", 0.03),
    ("Pekanbaru", "Riau", "Sumatra", 0.025),
    ("Padang", "Sumatera Barat", "Sumatra", 0.02),
    ("Bandar Lampung", "Lampung", "Sumatra", 0.02),
    ("Makassar", "Sulawesi Selatan", "Sulawesi", 0.04),
    ("Manado", "Sulawesi Utara", "Sulawesi", 0.015),
    ("Balikpapan", "Kalimantan Timur", "Kalimantan", 0.02),
    ("Banjarmasin", "Kalimantan Selatan", "Kalimantan", 0.015),
    ("Pontianak", "Kalimantan Barat", "Kalimantan", 0.015),
    ("Denpasar", "Bali", "Bali & Nusa Tenggara", 0.03),
    ("Mataram", "Nusa Tenggara Barat", "Bali & Nusa Tenggara", 0.01),
    ("Kupang", "Nusa Tenggara Timur", "Bali & Nusa Tenggara", 0.008),
    ("Ambon", "Maluku", "Maluku & Papua", 0.007),
    ("Jayapura", "Papua", "Maluku & Papua", 0.01),
]

# region: (retention factor, delivery day range, shipping fee range, extra COD share)
REGIONS = {
    "Java": (1.00, (1, 3), (9_000, 18_000), 0.00),
    "Sumatra": (0.90, (2, 5), (18_000, 35_000), 0.08),
    "Bali & Nusa Tenggara": (0.88, (2, 6), (20_000, 40_000), 0.08),
    "Sulawesi": (0.75, (3, 7), (25_000, 45_000), 0.12),
    "Kalimantan": (0.75, (3, 7), (25_000, 45_000), 0.12),
    "Maluku & Papua": (0.58, (5, 10), (35_000, 60_000), 0.18),
}

# channel: (2023 acquisition share, 2024 acquisition share, retention factor, voucher propensity)
CHANNELS = {
    "Organic Search": (0.30, 0.20, 1.00, 0.22),
    "Paid Social": (0.18, 0.30, 0.62, 0.55),
    "Marketplace Ads": (0.17, 0.17, 0.80, 0.38),
    "Referral": (0.15, 0.09, 1.35, 0.25),
    "Email & Direct": (0.12, 0.08, 1.20, 0.18),
    "Influencer": (0.08, 0.16, 0.68, 0.60),
}

# category: (demand share, price low, price high, margin low, margin high, max qty, n products)
CATEGORIES = {
    "Fashion": (0.21, 79_000, 650_000, 0.40, 0.55, 2, 60),
    "Beauty & Personal Care": (0.16, 29_000, 420_000, 0.45, 0.60, 3, 50),
    "Home & Living": (0.14, 49_000, 1_500_000, 0.30, 0.45, 2, 45),
    "Groceries": (0.14, 12_000, 220_000, 0.10, 0.18, 4, 50),
    "Electronics": (0.10, 199_000, 4_999_000, 0.10, 0.18, 1, 45),
    "Mother & Baby": (0.09, 39_000, 850_000, 0.25, 0.35, 3, 35),
    "Sports & Outdoors": (0.08, 99_000, 2_200_000, 0.25, 0.40, 1, 35),
    "Books & Hobbies": (0.07, 29_000, 350_000, 0.30, 0.40, 2, 30),
}

PRODUCT_WORDS = {
    "Fashion": (["Batik", "Linen", "Oversized", "Denim", "Cotton", "Hijab", "Casual", "Slim Fit"],
                ["Shirt", "Dress", "Pants", "Kemeja", "Sneakers", "Jacket", "Scarf", "Tunic"]),
    "Beauty & Personal Care": (["Hydrating", "Brightening", "Matte", "Herbal", "SPF50", "Vitamin C", "Gentle"],
                               ["Serum", "Lipstick", "Sunscreen", "Toner", "Cleanser", "Moisturizer", "Shampoo"]),
    "Home & Living": (["Minimalist", "Teak", "Ceramic", "Rattan", "Non-stick", "Foldable", "LED"],
                      ["Lamp", "Shelf", "Cookware Set", "Bedsheet", "Storage Box", "Rug", "Dispenser"]),
    "Groceries": (["Premium", "Organic", "Instant", "Spicy", "Original", "Family Pack", "Low Sugar"],
                  ["Coffee", "Rice 5kg", "Noodles", "Sambal", "Cooking Oil", "Tea", "Snack Box"]),
    "Electronics": (["Pro", "Ultra", "Lite", "Smart", "Portable", "Compact", "Max"],
                    ["Earbuds", "Smartphone", "Smartwatch", "Power Bank", "Monitor", "Speaker", "Laptop"]),
    "Mother & Baby": (["Soft", "BPA-Free", "Organic", "Ergonomic", "Hypoallergenic", "Travel"],
                      ["Diapers", "Baby Bottle", "Stroller", "Baby Wipes", "Carrier", "Formula"]),
    "Sports & Outdoors": (["Pro", "Lightweight", "Waterproof", "Adjustable", "Trail", "Yoga"],
                          ["Running Shoes", "Mat", "Dumbbell Set", "Backpack", "Bicycle Helmet", "Tent"]),
    "Books & Hobbies": (["Bestseller", "Illustrated", "Beginner", "Collector", "Classic", "DIY"],
                        ["Novel", "Comic", "Puzzle", "Paint Set", "Board Game", "Planner"]),
}

LEBARAN = [pd.Timestamp("2023-04-22"), pd.Timestamp("2024-04-10")]
DOUBLE_DATES = {9: 1.8, 10: 1.7, 11: 2.6, 12: 3.0}


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def seasonality(dates: pd.DatetimeIndex) -> np.ndarray:
    """Daily demand multiplier."""
    m = np.ones(len(dates))
    weekday = np.array([1.00, 0.97, 0.97, 1.00, 1.05, 1.08, 1.03])
    m *= weekday[dates.day_of_week]

    payday = (dates.day >= 25) | (dates.day <= 2)
    m[payday] *= 1.12

    for lebaran in LEBARAN:
        d = (dates - lebaran).days.values
        m[(d >= -30) & (d < -14)] *= 1.25   # early Ramadan
        m[(d >= -14) & (d < -2)] *= 1.75    # pre-Lebaran shopping peak
        m[(d >= -2) & (d <= 4)] *= 0.65     # holiday / mudik slowdown

    for month, mult in DOUBLE_DATES.items():
        on_day = (dates.month == month) & (dates.day == month)
        around = (dates.month == month) & (np.abs(dates.day - month) <= 2) & ~on_day
        m[on_day] *= mult
        m[around] *= 1.25

    m[(dates.month == 12) & (dates.day >= 15)] *= 1.10
    return m


def campaign_flags(dates: pd.Series) -> tuple[np.ndarray, np.ndarray]:
    """Returns (is_double_date, is_pre_lebaran) boolean arrays."""
    double = np.zeros(len(dates), dtype=bool)
    for month in DOUBLE_DATES:
        double |= ((dates.dt.month == month) & (dates.dt.day == month)).values
    pre_leb = np.zeros(len(dates), dtype=bool)
    norm = dates.dt.normalize()
    for lebaran in LEBARAN:
        d = (norm - lebaran).dt.days.values
        pre_leb |= (d >= -14) & (d < -2)
    return double, pre_leb


def nice_price(x: np.ndarray) -> np.ndarray:
    """Round to retail-style prices, e.g. 149,900."""
    return np.maximum(np.round(x / 1000) * 1000 - 100, 4_900).astype(int)


# --------------------------------------------------------------------------- #
# Builders
# --------------------------------------------------------------------------- #
def build_products(rng: np.random.Generator) -> pd.DataFrame:
    rows = []
    pid = 1
    for cat, (_, lo, hi, mlo, mhi, _, n) in CATEGORIES.items():
        adjs, nouns = PRODUCT_WORDS[cat]
        # log-uniform prices, skewed toward the cheaper end
        prices = nice_price(np.exp(rng.uniform(np.log(lo), np.log(hi), n) ** 1.0))
        margins = rng.uniform(mlo, mhi, n)
        used = set()
        for i in range(n):
            for _ in range(20):
                name = f"{rng.choice(adjs)} {rng.choice(nouns)}"
                if name not in used:
                    break
                name = f"{name} {rng.choice(['Plus', 'Lite', 'Max', 'Mini', 'X', 'Pro', 'v2'])}"
                if name not in used:
                    break
            used.add(name)
            rows.append({
                "product_id": f"P{pid:04d}",
                "product_name": name,
                "category": cat,
                "list_price": int(prices[i]),
                "unit_cost": int(round(prices[i] * (1 - margins[i]), -2)),
            })
            pid += 1
    return pd.DataFrame(rows)


def simulate_orders(rng: np.random.Generator):
    """Day-by-day simulation of customer acquisition and repeat purchases."""
    days = pd.date_range(START, END, freq="D")
    T = len(days)
    season = seasonality(days)
    trend = 1 + 0.55 * np.arange(T) / T                      # business growth
    new_base = 12.0
    A, TAU, B = 0.0115, 50.0, 0.0007                          # repeat-purchase hazard

    chan_names = list(CHANNELS)
    chan_ret = np.array([CHANNELS[c][2] for c in chan_names])
    city_w = np.array([c[3] for c in CITIES]); city_w /= city_w.sum()
    city_region = [c[2] for c in CITIES]
    region_ret = np.array([REGIONS[r][0] for r in city_region])

    cap = 20_000
    c_day = np.zeros(cap, dtype=int)
    c_chan = np.zeros(cap, dtype=int)
    c_city = np.zeros(cap, dtype=int)
    c_factor = np.zeros(cap)
    last = np.zeros(cap)
    n = 0
    order_cust, order_day = [], []

    for t in range(T):
        s = season[t]
        if n:
            d = t - last[:n]
            h = c_factor[:n] * (A * np.exp(-d / TAU) + B) * s
            idx = np.nonzero(rng.random(n) < np.minimum(h, 0.9))[0]
            order_cust.extend(idx.tolist())
            order_day.extend([t] * len(idx))
            last[idx] = t

        k = rng.poisson(new_base * trend[t] * s)
        if k:
            w = t / (T - 1)
            shares = np.array([(1 - w) * CHANNELS[c][0] + w * CHANNELS[c][1] for c in chan_names])
            shares /= shares.sum()
            sl = slice(n, n + k)
            c_day[sl] = t
            c_chan[sl] = rng.choice(len(chan_names), k, p=shares)
            c_city[sl] = rng.choice(len(CITIES), k, p=city_w)
            engagement = rng.lognormal(mean=-0.18, sigma=0.6, size=k)
            c_factor[sl] = np.minimum(engagement * chan_ret[c_chan[sl]] * region_ret[c_city[sl]], 1.45)
            last[sl] = t
            order_cust.extend(range(n, n + k))
            order_day.extend([t] * k)
            n += k

    customers = pd.DataFrame({
        "cust_idx": np.arange(n),
        "first_day": c_day[:n],
        "channel": np.array(chan_names)[c_chan[:n]],
        "city_idx": c_city[:n],
    })
    orders = pd.DataFrame({"cust_idx": order_cust, "day": order_day})
    return days, customers, orders


def build_customers(rng, sim_customers: pd.DataFrame, days) -> pd.DataFrame:
    n = len(sim_customers)
    first_date = days[sim_customers["first_day"].values]
    lag = np.where(rng.random(n) < 0.6, 0, rng.geometric(0.08, n))
    signup = first_date - pd.to_timedelta(lag, unit="D")
    signup = signup.where(signup >= START - pd.Timedelta(days=60), START - pd.Timedelta(days=60))
    cust = pd.DataFrame({
        "customer_id": [f"C{i + 1:05d}" for i in range(n)],
        "signup_date": signup.strftime("%Y-%m-%d"),
        "gender": rng.choice(["Female", "Male"], n, p=[0.58, 0.42]),
        "age_group": rng.choice(["18-24", "25-34", "35-44", "45+"], n, p=[0.30, 0.38, 0.20, 0.12]),
        "city": [CITIES[i][0] for i in sim_customers["city_idx"]],
        "acquisition_channel": sim_customers["channel"].values,
        "preferred_device": rng.choice(["Mobile App", "Mobile Web", "Desktop"], n, p=[0.64, 0.21, 0.15]),
    })
    return cust


def build_order_table(rng, sim_orders, customers, days):
    o = sim_orders.copy()
    o["order_date"] = days[o["day"].values]
    # random time of day, with an evening peak
    hours = np.clip(rng.normal(19, 4.5, len(o)), 0, 23.99)
    o["order_date"] = o["order_date"] + pd.to_timedelta(hours * 3600, unit="s").round("min")
    o = o.sort_values(["order_date", "cust_idx"]).reset_index(drop=True)
    o["order_id"] = [f"TK{i + 1:07d}" for i in range(len(o))]

    cust = customers.reset_index(drop=True)
    o["customer_id"] = cust.loc[o["cust_idx"], "customer_id"].values
    channel = cust.loc[o["cust_idx"], "acquisition_channel"].values
    city = cust.loc[o["cust_idx"], "city"].values
    region = np.array([dict((c[0], c[2]) for c in CITIES)[x] for x in city])
    pref_dev = cust.loc[o["cust_idx"], "preferred_device"].values

    n = len(o)
    double, pre_leb = campaign_flags(o["order_date"])

    # device: mostly the customer's preferred device
    other_dev = rng.choice(["Mobile App", "Mobile Web", "Desktop"], n, p=[0.6, 0.25, 0.15])
    o["device"] = np.where(rng.random(n) < 0.85, pref_dev, other_dev)

    # payment method (COD more common outside Java)
    extra_cod = np.array([REGIONS[r][3] for r in region])
    pm = rng.choice(["E-Wallet", "Bank Transfer", "COD", "PayLater", "Credit Card"], n,
                    p=[0.36, 0.20, 0.18, 0.15, 0.11])
    o["payment_method"] = np.where(rng.random(n) < extra_cod, "COD", pm)

    # vouchers: channel propensity + campaign days
    v_prop = np.array([CHANNELS[c][3] for c in channel]) + 0.25 * (double | pre_leb)
    o["voucher_used"] = (rng.random(n) < v_prop).astype(int)
    pct = rng.choice([0.05, 0.10, 0.15, 0.20, 0.25, 0.30], n, p=[0.15, 0.30, 0.20, 0.18, 0.10, 0.07])
    o["discount_pct"] = np.where(o["voucher_used"] == 1, pct, 0.0)

    # shipping & delivery
    lo_fee = np.array([REGIONS[r][2][0] for r in region])
    hi_fee = np.array([REGIONS[r][2][1] for r in region])
    o["shipping_fee"] = (np.round(rng.uniform(lo_fee, hi_fee) / 500) * 500).astype(int)
    lo_d = np.array([REGIONS[r][1][0] for r in region])
    hi_d = np.array([REGIONS[r][1][1] for r in region])
    o["delivery_days"] = rng.integers(lo_d, hi_d + 1) + double * rng.integers(1, 3, n) + pre_leb * rng.integers(0, 2, n)

    o["region"] = region
    o["is_double"] = double
    o["is_pre_leb"] = pre_leb
    return o


def build_items(rng, orders, products, customers):
    cats = list(CATEGORIES)
    base_p = np.array([CATEGORIES[c][0] for c in cats])
    base_p = base_p / base_p.sum()
    n_orders = len(orders)
    n_items = rng.choice([1, 2, 3, 4], n_orders, p=[0.58, 0.26, 0.11, 0.05])
    oi = np.repeat(np.arange(n_orders), n_items)
    m = len(oi)

    # customer category preference
    cust_pref = rng.choice(len(cats), len(customers), p=base_p)
    cust_pos = orders["cust_idx"].values[oi]
    pref = cust_pref[cust_pos]

    probs = np.tile(base_p, (m, 1))
    pre_leb = orders["is_pre_leb"].values[oi]
    double = orders["is_double"].values[oi]
    boost_leb = np.array([1.7 if c in ("Fashion", "Groceries") else 1.2 if c == "Home & Living" else 1.0 for c in cats])
    boost_dbl = np.array([2.0 if c == "Electronics" else 1.3 if c == "Beauty & Personal Care" else 1.0 for c in cats])
    probs[pre_leb] *= boost_leb
    probs[double] *= boost_dbl
    probs /= probs.sum(axis=1, keepdims=True)
    cum = probs.cumsum(axis=1)
    general = (rng.random(m)[:, None] > cum).sum(axis=1)
    general = np.minimum(general, len(cats) - 1)
    cat_idx = np.where(rng.random(m) < 0.45, pref, general)

    # product within category (Zipf-like popularity)
    product_ids = np.empty(m, dtype=object)
    list_price = np.zeros(m)
    unit_cost = np.zeros(m)
    for ci, cat in enumerate(cats):
        mask = cat_idx == ci
        sub = products[products["category"] == cat].reset_index(drop=True)
        w = 1 / np.arange(1, len(sub) + 1) ** 0.7
        w = rng.permutation(w)
        w /= w.sum()
        pick = rng.choice(len(sub), mask.sum(), p=w)
        product_ids[mask] = sub.loc[pick, "product_id"].values
        list_price[mask] = sub.loc[pick, "list_price"].values
        unit_cost[mask] = sub.loc[pick, "unit_cost"].values

    # quantities
    max_q = np.array([CATEGORIES[c][5] for c in cats])[cat_idx]
    q = 1 + (rng.random(m) < 0.25) * rng.integers(0, 4, m)
    q = np.minimum(q, max_q)

    # 2024 price increase (~4% inflation)
    yr = orders["order_date"].dt.year.values[oi]
    infl = np.where(yr == 2024, 1.04, 1.0)
    unit_price = nice_price(list_price * infl)
    unit_cost = (np.round(unit_cost * infl, -2)).astype(int)

    disc = orders["discount_pct"].values[oi]
    discount_amount = np.round(q * unit_price * disc, -2).astype(int)

    items = pd.DataFrame({
        "order_item_id": np.arange(1, m + 1),
        "order_id": orders["order_id"].values[oi],
        "product_id": product_ids,
        "quantity": q.astype(int),
        "unit_price": unit_price,
        "unit_cost": unit_cost,
        "discount_amount": discount_amount,
        "_cat": np.array(cats)[cat_idx],
    })
    return items


def assign_status_and_reviews(rng, orders, items):
    n = len(orders)
    has_fashion = orders["order_id"].isin(items.loc[items["_cat"] == "Fashion", "order_id"]).values
    outside_java = (orders["region"] != "Java").values
    pm = orders["payment_method"].values

    p_cancel = np.select([pm == "COD", pm == "PayLater"], [0.15, 0.06], 0.035) + 0.03 * outside_java
    r = rng.random(n)
    status = np.where(r < p_cancel, "Cancelled", "Completed")
    p_return = 0.02 + 0.05 * has_fashion
    status = np.where((status == "Completed") & (rng.random(n) < p_return), "Returned", status)
    orders["status"] = status

    dd = orders["delivery_days"].values
    score = 4.7 - 0.25 * np.maximum(dd - 2, 0) + rng.normal(0, 0.75, n)
    score = np.where(status == "Returned", rng.choice([1, 2, 3], n, p=[0.5, 0.35, 0.15]), score)
    score = np.clip(np.round(score), 1, 5)
    reviewed = (rng.random(n) < 0.55) & (status != "Cancelled")
    orders["review_score"] = np.where(reviewed, score, np.nan)
    orders.loc[status == "Cancelled", "delivery_days"] = np.nan
    return orders


def inject_quality_issues(rng, customers, orders, items):
    customers = customers.copy()
    orders = orders.copy()
    items = items.copy()

    # 1) inconsistent city spelling (~4%)
    idx = rng.choice(len(customers), int(0.04 * len(customers)), replace=False)
    variants = [str.upper, str.lower, lambda s: s + "  ", lambda s: "Kota " + s, lambda s: " " + s.lower()]
    customers.loc[idx, "city"] = [variants[i % len(variants)](c) for i, c in zip(range(len(idx)), customers.loc[idx, "city"])]

    # 2) missing age group (~2%)
    idx = rng.choice(len(customers), int(0.02 * len(customers)), replace=False)
    customers.loc[idx, "age_group"] = np.nan

    # 3) mixed date formats (~2%)
    orders["order_date"] = orders["order_date"].dt.strftime("%Y-%m-%d %H:%M:%S")
    idx = rng.choice(len(orders), int(0.02 * len(orders)), replace=False)
    orders.loc[idx, "order_date"] = pd.to_datetime(orders.loc[idx, "order_date"]).dt.strftime("%d/%m/%Y %H:%M")

    # 4) missing payment method (~1.5%)
    idx = rng.choice(len(orders), int(0.015 * len(orders)), replace=False)
    orders.loc[idx, "payment_method"] = np.nan

    # 5) duplicated order rows (~0.6%)
    dup = orders.sample(frac=0.006, random_state=SEED)
    orders = pd.concat([orders, dup]).sort_index(kind="stable").reset_index(drop=True)

    # 6) invalid quantities (~0.2%)
    idx = rng.choice(len(items), int(0.002 * len(items)), replace=False)
    items.loc[idx, "quantity"] = rng.choice([0, -1], len(idx))

    return customers, orders, items


def main() -> None:
    rng = np.random.default_rng(SEED)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    products = build_products(rng)
    days, sim_customers, sim_orders = simulate_orders(rng)
    customers = build_customers(rng, sim_customers, days)
    orders = build_order_table(rng, sim_orders, customers, days)
    items = build_items(rng, orders, products, customers)
    orders = assign_status_and_reviews(rng, orders, items)

    order_cols = ["order_id", "customer_id", "order_date", "status", "payment_method", "device",
                  "voucher_used", "shipping_fee", "delivery_days", "review_score"]
    orders = orders[order_cols]
    items = items.drop(columns="_cat")
    cities = pd.DataFrame([c[:3] for c in CITIES], columns=["city", "province", "region"])

    customers, orders, items = inject_quality_issues(rng, customers, orders, items)

    customers.to_csv(RAW_DIR / "customers.csv", index=False)
    products.to_csv(RAW_DIR / "products.csv", index=False)
    orders.to_csv(RAW_DIR / "orders.csv", index=False)
    items.to_csv(RAW_DIR / "order_items.csv", index=False)
    cities.to_csv(RAW_DIR / "cities.csv", index=False)

    print(f"customers   : {len(customers):>7,}")
    print(f"products    : {len(products):>7,}")
    print(f"orders      : {len(orders):>7,}  (incl. injected duplicates)")
    print(f"order_items : {len(items):>7,}")
    print(f"Saved to {RAW_DIR}")


if __name__ == "__main__":
    main()

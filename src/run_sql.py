"""
Run every query in sql/analysis_queries.sql against data/tokokita.db
and save each result to outputs/sql_results/<query_name>.csv

Run: python src/run_sql.py
"""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SQL_FILE = ROOT / "sql" / "analysis_queries.sql"
DB = ROOT / "data" / "tokokita.db"
OUT = ROOT / "outputs" / "sql_results"


def load_queries(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"^-- name:\s*(\S+)\s*$", text, flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 160)
    pd.set_option("display.max_columns", 20)
    with sqlite3.connect(DB) as con:
        for name, sql in load_queries(SQL_FILE).items():
            df = pd.read_sql_query(sql, con)
            df.to_csv(OUT / f"{name}.csv", index=False)
            print(f"\n=== {name}  ({len(df)} rows) ===")
            print(df.head(12).to_string(index=False))
    print(f"\nResults saved to {OUT}")


if __name__ == "__main__":
    main()

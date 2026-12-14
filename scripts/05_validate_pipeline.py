"""Zero-trust data integrity, star-schema, SQL, and PBIR JSON validation checks."""

import json
import sqlite3
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[1]
RAW_FILE = PROJECT_DIR / "raw" / "Coffee_Shop_Sales.xlsx"
OUTPUT_DIR = PROJECT_DIR / "output"
SQL_FILE = PROJECT_DIR / "sql" / "01_coffee_shop_analysis.sql"
PBIR_DIR = PROJECT_DIR / "powerbi" / "coffee_shop_dashboard.Report"


def main() -> None:
    raw = pd.read_excel(RAW_FILE, sheet_name="Transactions")
    raw_rev = round(float((raw["transaction_qty"] * raw["unit_price"]).sum()), 2)

    fact = pd.read_csv(OUTPUT_DIR / "fact_transactions.csv")
    dim_date = pd.read_csv(OUTPUT_DIR / "dim_date.csv")
    dim_stores = pd.read_csv(OUTPUT_DIR / "dim_stores.csv")
    dim_products = pd.read_csv(OUTPUT_DIR / "dim_products.csv")

    # 1. Zero nulls, unique primary keys, valid dates & numeric bounds
    for name, df, pk in [
        ("fact_transactions", fact, "transaction_id"),
        ("dim_date", dim_date, "date_key"),
        ("dim_stores", dim_stores, "store_id"),
        ("dim_products", dim_products, "product_id"),
    ]:
        nulls = int(df.isna().sum().sum())
        assert nulls == 0, f"Null values found in {name}: {nulls}"
        assert df[pk].is_unique, f"Duplicate primary keys found in {name}.{pk}"

    parsed_dates = pd.to_datetime(fact["date_key"], format="%Y-%m-%d", errors="coerce")
    assert parsed_dates.notna().all(), "Invalid transaction dates detected"
    assert parsed_dates.min() == pd.Timestamp("2023-01-01"), f"Unexpected min date: {parsed_dates.min()}"
    assert parsed_dates.max() == pd.Timestamp("2023-06-30"), f"Unexpected max date: {parsed_dates.max()}"
    assert len(dim_date) == 181, f"Expected 181 calendar days, got {len(dim_date)}"
    assert (fact["transaction_qty"] > 0).all(), "Non-positive transaction_qty found"
    assert (fact["unit_price"] > 0).all(), "Non-positive unit_price found"
    assert (fact["revenue"] > 0).all(), "Non-positive revenue found"
    assert ((fact["transaction_qty"] * fact["unit_price"] - fact["revenue"]).abs() < 0.01).all(), "Line revenue math mismatch"

    # 2. Exact revenue & row-count parity
    fact_rev = round(float(fact["revenue"].sum()), 2)
    assert len(fact) == len(raw), f"Row mismatch: {len(fact)} != {len(raw)}"
    assert abs(fact_rev - raw_rev) < 0.01, f"Revenue mismatch: {fact_rev} != {raw_rev}"

    # 3. Referential integrity across star schema
    assert set(fact["date_key"]).issubset(set(dim_date["date_key"])), "Orphan date_key found"
    assert set(fact["store_id"]) == set(dim_stores["store_id"]), "Unused or orphan store_id found"
    assert set(fact["product_id"]) == set(dim_products["product_id"]), "Unused or orphan product_id found"

    # 4. Independent category reconciliation against raw source
    raw_cats = (
        raw.assign(product_category=raw["product_category"].astype(str).str.strip(), rev=raw["transaction_qty"] * raw["unit_price"])
        .groupby("product_category")
        .agg(raw_rev=("rev", "sum"), raw_u=("transaction_qty", "sum"))
    )
    merged = fact.merge(dim_products[["product_id", "product_category"]], on="product_id", how="left")
    cats = merged.groupby("product_category").agg(rev=("revenue", "sum"), u=("transaction_qty", "sum"))
    cmp = cats.join(raw_cats, how="outer")
    assert cmp.notna().all().all(), "Category mismatch between raw and star schema"
    assert (cmp["rev"] - cmp["raw_rev"]).abs().max() < 0.01, "Category revenue mismatch vs raw"
    assert (cmp["u"] == cmp["raw_u"]).all(), "Category unit total mismatch vs raw"
    assert (((cmp["rev"] / cmp["u"]) * cmp["raw_u"]) - cmp["raw_rev"]).abs().max() < 0.01, "Weighted price reconciliation failed"

    # 5. Execute all SQL queries
    conn = sqlite3.connect(":memory:")
    for name, df in [("fact_transactions", fact), ("dim_date", dim_date), ("dim_stores", dim_stores), ("dim_products", dim_products)]:
        df.to_sql(name, conn, index=False, if_exists="replace")
    raw_sql = SQL_FILE.read_text(encoding="utf-8")
    stmts = [s.strip() for s in raw_sql.split(";") if s.strip() and not all(ln.strip().startswith("--") or not ln.strip() for ln in s.splitlines())]
    for s in stmts:
        res = pd.read_sql_query(s, conn)
        assert len(res) > 0, "Empty SQL result"
    conn.close()

    # 6. Validate PBIR JSON files, Auto Date/Time disabled, and HTML dashboard sync
    pbir_files = list(PBIR_DIR.rglob("*.json"))
    assert len(pbir_files) > 0, "No PBIR JSON files found"
    for f in pbir_files:
        json.loads(f.read_text(encoding="utf-8"))
    tmdl_dir = PROJECT_DIR / "powerbi" / "coffee_shop_dashboard.SemanticModel" / "definition" / "tables"
    assert not list(tmdl_dir.glob("LocalDateTable_*.tmdl")), "Auto Date/Time LocalDateTable found"
    assert not list(tmdl_dir.glob("DateTableTemplate_*.tmdl")), "Auto Date/Time DateTableTemplate found"
    html_rep = (PROJECT_DIR / "reports" / "coffee_shop_interactive_dashboard.html").read_text(encoding="utf-8")
    html_docs = (PROJECT_DIR / "docs" / "index.html").read_text(encoding="utf-8")
    assert html_rep == html_docs, "docs/index.html is out of sync with reports interactive HTML"

    print(f"VALIDATION_PASSED: rows={len(fact)}, rev=${fact_rev:,.2f}, sql_queries={len(stmts)}, pbir_json={len(pbir_files)}")


if __name__ == "__main__":
    main()

"""Clean Coffee Shop Sales raw POS export and build Power BI star-schema tables."""

from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[1]
RAW_FILE = PROJECT_DIR / "raw" / "Coffee_Shop_Sales.xlsx"
OUTPUT_DIR = PROJECT_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def classify_daypart(hour: int) -> str:
    if hour < 11:
        return "Morning Rush (06-10)"
    if hour < 15:
        return "Midday (11-14)"
    if hour < 18:
        return "Afternoon (15-17)"
    return "Evening (18-20)"


def main() -> None:
    df = pd.read_excel(RAW_FILE, sheet_name="Transactions")
    raw_rows = len(df)

    # Trim string columns
    str_cols = ["store_location", "product_category", "product_type", "product_detail"]
    for col in str_cols:
        df[col] = df[col].astype(str).str.strip()

    # Validate date & time parsing strictly before feature extraction
    df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
    assert df["transaction_date"].notna().all(), "Invalid transaction_date rows detected"
    time_str = df["transaction_time"].astype(str).str.strip()
    parsed_time = pd.to_datetime(time_str, format="%H:%M:%S", errors="coerce")
    assert parsed_time.notna().all(), "Invalid transaction_time rows detected"
    df["transaction_hour"] = parsed_time.dt.hour
    df["transaction_minute"] = parsed_time.dt.minute
    df["daypart"] = df["transaction_hour"].apply(classify_daypart)

    # Derive revenue and calendar helper columns
    df["revenue"] = (df["transaction_qty"] * df["unit_price"]).round(2)
    df["year_month"] = df["transaction_date"].dt.to_period("M").astype(str)
    df["month_name"] = df["transaction_date"].dt.strftime("%b %Y")
    df["day_of_week"] = df["transaction_date"].dt.day_name()
    df["day_num"] = df["transaction_date"].dt.day_of_week + 1  # Mon=1..Sun=7
    df["is_weekend"] = df["day_num"].isin([6, 7])

    # Remove any exact duplicates (audited: 0 expected)
    df = df.drop_duplicates().copy()

    # Save full cleaned flat dataset
    cleaned_path = OUTPUT_DIR / "cleaned_coffee_shop_sales.csv"
    df.to_csv(cleaned_path, index=False)

    # Build Power BI star schema tables
    fact_transactions = df[
        [
            "transaction_id",
            "transaction_date",
            "transaction_time",
            "transaction_hour",
            "daypart",
            "store_id",
            "product_id",
            "transaction_qty",
            "unit_price",
            "revenue",
        ]
    ].copy()
    fact_transactions["date_key"] = fact_transactions["transaction_date"].dt.strftime("%Y-%m-%d")
    fact_transactions.to_csv(OUTPUT_DIR / "fact_transactions.csv", index=False)

    date_range = pd.date_range(df["transaction_date"].min(), df["transaction_date"].max(), freq="D")
    dim_date = pd.DataFrame({"date": date_range})
    dim_date["date_key"] = dim_date["date"].dt.strftime("%Y-%m-%d")
    dim_date["year"] = dim_date["date"].dt.year
    dim_date["quarter"] = "Q" + dim_date["date"].dt.quarter.astype(str)
    dim_date["month_num"] = dim_date["date"].dt.month
    dim_date["month_name"] = dim_date["date"].dt.strftime("%b")
    dim_date["year_month"] = dim_date["date"].dt.to_period("M").astype(str)
    dim_date["day_of_week"] = dim_date["date"].dt.day_name()
    dim_date["day_num"] = dim_date["date"].dt.day_of_week + 1
    dim_date["is_weekend"] = dim_date["day_num"].isin([6, 7])
    dim_date.to_csv(OUTPUT_DIR / "dim_date.csv", index=False)

    dim_stores = (
        df[["store_id", "store_location"]]
        .drop_duplicates()
        .sort_values("store_id")
        .reset_index(drop=True)
    )
    dim_stores.to_csv(OUTPUT_DIR / "dim_stores.csv", index=False)

    dim_products = (
        df[["product_id", "product_category", "product_type", "product_detail", "unit_price"]]
        .groupby(["product_id", "product_category", "product_type", "product_detail"], as_index=False)
        .agg(catalog_unit_price=("unit_price", "median"))
        .sort_values("product_id")
        .reset_index(drop=True)
    )
    dim_products.to_csv(OUTPUT_DIR / "dim_products.csv", index=False)

    # Print verified summary metrics
    total_rev = df["revenue"].sum()
    total_qty = int(df["transaction_qty"].sum())
    total_tx = len(df)
    avg_line = df["revenue"].mean()
    print(f"RAW_ROWS={raw_rows} CLEAN_ROWS={len(df)} NULLS={int(df.isna().sum().sum())}")
    print(f"DATE_MIN={df['transaction_date'].min().date()} DATE_MAX={df['transaction_date'].max().date()}")
    print(f"TOTAL_REVENUE=${total_rev:,.2f} TOTAL_UNITS={total_qty:,} TOTAL_TX={total_tx:,} AVG_LINE=${avg_line:.2f}")
    print(f"STORES={len(dim_stores)} PRODUCTS={len(dim_products)}")

    print("\n--- BY MONTH ---")
    monthly = df.groupby("year_month").agg(
        revenue=("revenue", "sum"),
        units=("transaction_qty", "sum"),
        tx=("transaction_id", "count"),
    )
    monthly["mom_rev_pct"] = monthly["revenue"].pct_change() * 100
    print(monthly.to_string())

    print("\n--- BY STORE ---")
    stores = df.groupby("store_location").agg(
        revenue=("revenue", "sum"),
        units=("transaction_qty", "sum"),
        tx=("transaction_id", "count"),
        avg_ticket=("revenue", "mean"),
    ).sort_values("revenue", ascending=False)
    stores["rev_share_pct"] = stores["revenue"] / total_rev * 100
    print(stores.to_string())

    print("\n--- BY CATEGORY ---")
    cats = df.groupby("product_category").agg(
        revenue=("revenue", "sum"),
        units=("transaction_qty", "sum"),
        tx=("transaction_id", "count"),
    ).sort_values("revenue", ascending=False)
    cats["weighted_avg_price"] = cats["revenue"] / cats["units"]
    cats["rev_share_pct"] = cats["revenue"] / total_rev * 100
    print(cats.to_string())

    print("\n--- BY DAYPART ---")
    total_days = df["transaction_date"].nunique()
    dp_hrs = df.groupby("daypart")["transaction_hour"].nunique()
    dp = df.groupby("daypart").agg(
        revenue=("revenue", "sum"),
        units=("transaction_qty", "sum"),
        tx=("transaction_id", "count"),
    ).sort_values("revenue", ascending=False)
    dp["active_hours"] = dp.index.map(dp_hrs)
    dp["six_mo_rev_per_clock_hr"] = dp["revenue"] / dp["active_hours"]
    dp["avg_daily_rev_per_hr"] = dp["six_mo_rev_per_clock_hr"] / total_days
    dp["rev_share_pct"] = dp["revenue"] / total_rev * 100
    print(dp.to_string())

    print("\n--- TOP 10 PRODUCTS BY REVENUE ---")
    prods = df.groupby(["product_detail", "product_category"]).agg(
        revenue=("revenue", "sum"),
        units=("transaction_qty", "sum"),
    ).sort_values("revenue", ascending=False)
    prods["weighted_avg_price"] = prods["revenue"] / prods["units"]
    print(prods.head(10).to_string())

    print("\n--- BOTTOM 10 PRODUCTS BY REVENUE ---")
    print(prods.tail(10).to_string())


if __name__ == "__main__":
    main()

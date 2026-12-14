import numpy as np
import pandas as pd


def clean_sales_data(input_path="data/raw_daily_sales.csv", output_path="data/clean_daily_sales.csv"):
    """Clean raw daily sales data according to A1 rules and save to CSV."""
    df = pd.read_csv(input_path)
    print(f"Initial -> Rows: {len(df)}, Distinct SKUs: {df['sku_id'].nunique()}")

    # Rule 1: Drop exact duplicate rows
    df = df.drop_duplicates()
    print(f"After Rule 1 (drop duplicates) -> Rows: {len(df)}, Distinct SKUs: {df['sku_id'].nunique()}")

    # Rule 2: Strip spaces and uppercase sku_id
    df["sku_id"] = df["sku_id"].str.strip().str.upper()
    print(f"After Rule 2 (clean sku_id) -> Rows: {len(df)}, Distinct SKUs: {df['sku_id'].nunique()}")

    # Rule 3: Clean selling_price into integer price_inr
    df["price_inr"] = df["selling_price"].str.replace(r"[^0-9]", "", regex=True).astype(int)
    df = df.drop(columns=["selling_price"])
    print(f"After Rule 3 (price_inr) -> Rows: {len(df)}, Distinct SKUs: {df['sku_id'].nunique()}")

    # Rule 4: Blank out units_sold > 1000
    blank_before = df["units_sold"].isna().sum()
    df.loc[df["units_sold"] > 1000, "units_sold"] = np.nan
    blank_after = df["units_sold"].isna().sum()
    print(f"After Rule 4 (units_sold > 1000 blanked: {blank_after - blank_before}) -> Rows: {len(df)}, Distinct SKUs: {df['sku_id'].nunique()}")

    # Rule 5: Leave remaining blanks as NaN and save
    print(f"After Rule 5 (keep blanks) -> Rows: {len(df)}, Distinct SKUs: {df['sku_id'].nunique()}, Total blank units_sold: {df['units_sold'].isna().sum()}")
    df = df[["sale_date", "sku_id", "units_sold", "price_inr"]]
    df.to_csv(output_path, index=False)


if __name__ == "__main__":
    clean_sales_data()
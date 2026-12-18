import os
import pandas as pd
import numpy as np
from forecast import make_forecast


def ape(actual, forecast):
    """Absolute percentage error, in percent."""
    return abs(actual - forecast) / actual * 100


def run_backtest(weekly_df, sku_df, calendar_df, origins=(94, 113, 134)):
    """Run make_forecast at historical origins and attach actuals, no-uplift forecast, and APE."""
    parts = []
    for origin in origins:
        fc = make_forecast(weekly_df, sku_df, calendar_df, origin=origin).copy()
        fc.insert(0, "origin", origin)
        parts.append(fc)

    bt = pd.concat(parts, ignore_index=True)

    # Attach actual weekly_units and is_festive_week
    actuals = weekly_df[["sku_id", "week_no", "is_festive_week", "weekly_units"]].rename(
        columns={"weekly_units": "actual_units"}
    )
    bt = bt.merge(actuals, on=["sku_id", "week_no"], how="left")

    # No-uplift forecast is the baseline alone
    bt["no_uplift_units"] = bt["baseline_units"]

    # Calculate APE using the supplied helper (unchanged)
    bt["ape_model"] = ape(bt["actual_units"], bt["forecast_units"])
    bt["ape_no_uplift"] = ape(bt["actual_units"], bt["no_uplift_units"])

    return bt

if __name__ == "__main__":
    os.makedirs("outputs", exist_ok=True)
    weekly_df = pd.read_csv("data/weekly_demand.csv")
    sku_df = pd.read_csv("data/sku_master.csv")
    calendar_df = pd.read_csv("data/calendar.csv")

    # C1: Run backtest
    bt = run_backtest(weekly_df, sku_df, calendar_df, origins=(94, 113, 134))
    bt.to_csv("outputs/backtest.csv", index=False)
    print(f"C1: Saved outputs/backtest.csv with {len(bt)} rows (missing actuals: {bt['actual_units'].isna().sum()}).")

    # Attach category for C2 breakdown
    bt_cat = bt.merge(sku_df[["sku_id", "category"]], on="sku_id", how="left")

    # C2: Accuracy tables (MAPE)
    print("\n--- C2: Overall MAPE (%) ---")
    print(f"Model:     {bt['ape_model'].mean():.2f}%")
    print(f"No-uplift: {bt['ape_no_uplift'].mean():.2f}%")

    print("\n--- C2: Festive vs Non-Festive MAPE (%) ---")
    fest_tbl = (
        bt.groupby("is_festive_week", as_index=False)
        .agg(
            rows=("ape_model", "count"),
            mape_model=("ape_model", "mean"),
            mape_no_uplift=("ape_no_uplift", "mean"),
        )
    )
    fest_tbl["week_type"] = fest_tbl["is_festive_week"].map({0: "Non-festive", 1: "Festive"})
    print(fest_tbl[["week_type", "rows", "mape_model", "mape_no_uplift"]].to_string(index=False))

    print("\n--- C2: MAPE by Category (%) ---")
    cat_tbl = (
        bt_cat.groupby("category", as_index=False)
        .agg(
            rows=("ape_model", "count"),
            mape_model=("ape_model", "mean"),
            mape_no_uplift=("ape_no_uplift", "mean"),
        )
        .sort_values("mape_model")
    )
    print(cat_tbl.to_string(index=False))

    # C3: Accuracy band using relative error e = (actual - forecast) / forecast
    e = (bt["actual_units"] - bt["forecast_units"]) / bt["forecast_units"]
    mu = e.mean()
    s = e.std(ddof=1)

    within_1s = ((e >= mu - 1 * s) & (e <= mu + 1 * s)).mean() * 100
    within_2s = ((e >= mu - 2 * s) & (e <= mu + 2 * s)).mean() * 100

    lower_mult = 1 + mu - 1.96 * s
    upper_mult = 1 + mu + 1.96 * s

    bt["lower_units"] = bt["forecast_units"] * lower_mult
    bt["upper_units"] = bt["forecast_units"] * upper_mult
    coverage = ((bt["actual_units"] >= bt["lower_units"]) & (bt["actual_units"] <= bt["upper_units"])).mean() * 100

    print("\n--- C3: Accuracy Band Summary ---")
    print(f"Mean relative error (mu): {mu:.4f}")
    print(f"Std dev (s):              {s:.4f}")
    print(f"Lower factor (1+mu-1.96s): {lower_mult:.4f}")
    print(f"Upper factor (1+mu+1.96s): {upper_mult:.4f}")
    print(f"Within mu +/- 1s: {within_1s:.2f}% (empirical rule: ~68%)")
    print(f"Within mu +/- 2s: {within_2s:.2f}% (empirical rule: ~95%)")
    print(f"Backtest actuals inside band: {coverage:.2f}%")

    # Add lower_units and upper_units to outputs/forecast_next4w.csv
    fc_path = "outputs/forecast_next4w.csv"
    fc = pd.read_csv(fc_path)
    fc["lower_units"] = fc["forecast_units"] * lower_mult
    fc["upper_units"] = fc["forecast_units"] * upper_mult
    fc.to_csv(fc_path, index=False)
    print(f"\nUpdated {fc_path} with lower_units and upper_units ({len(fc)} rows).")
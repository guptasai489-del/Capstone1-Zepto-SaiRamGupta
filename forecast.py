# import pandas as pd
# import numpy as np

# def baseline(weekly_df, sku_id, week_no):
#     """Calculate the non-festive 12-week rolling baseline for a SKU before week_no."""
#     past_normal = weekly_df[
#         (weekly_df["sku_id"] == sku_id) &
#         (weekly_df["week_no"] >= week_no - 12) &   
#         (weekly_df["week_no"] <= week_no - 1) &   
#         (weekly_df["is_festive_week"] == 0)
#     ]["weekly_units"].dropna()

#     if len(past_normal) >= 4:
#         return past_normal.mean()
#     return np.nan



# def festive_multipliers(weekly_df, sku_df, origin):
#     """Compute mean festive uplift multipliers by (category, festival_label) up to origin."""
#     hist = weekly_df[weekly_df["week_no"] <= origin].copy()
#     hist = hist.merge(sku_df[["sku_id", "category"]], on="sku_id", how="left")

#     festive = hist[hist["is_festive_week"] == 1].copy()
#     festive["baseline_units"] = festive.apply(
#         lambda r: baseline(hist, r["sku_id"], r["week_no"]), axis=1
#     )
#     festive = festive.dropna(subset=["baseline_units", "weekly_units"])
#     festive["ratio"] = festive["weekly_units"] / festive["baseline_units"]

#     mult = (
#         festive.groupby(["category", "festival_label"], as_index=False)["ratio"]
#         .mean()
#         .rename(columns={"ratio": "multiplier"})
#     )
#     return mult



# def make_forecast(weekly_df, sku_df, calendar_df, origin=144):
#     """Generate 4-week ahead demand forecast from origin (weeks origin+1 to origin+4)."""
#     mult_df = festive_multipliers(weekly_df, sku_df, origin)

#     # Unique week info for the 4 forecast weeks from calendar
#     future_weeks = (
#         calendar_df[
#             (calendar_df["week_no"] >= origin + 1) &
#             (calendar_df["week_no"] <= origin + 4)
#         ][["week_no", "week_start", "is_festive_week", "festival_label"]]
#         .drop_duplicates()
#         .sort_values("week_no")
#     )

#     # Latest known price_inr per SKU up to origin
#     hist_prices = (
#         weekly_df[weekly_df["week_no"] <= origin]
#         .sort_values("week_no")
#         .groupby("sku_id", as_index=False)["price_inr"]
#         .last()
#     )

#     # Baseline for every SKU anchored at origin + 1
#     skus = sku_df[["sku_id", "category"]].copy()
#     skus["baseline_units"] = skus["sku_id"].apply(
#         lambda s: baseline(weekly_df, s, origin + 1)
#     )
#     skus = skus.merge(hist_prices, on="sku_id", how="left")

#     # Cross join SKUs with the 4 future weeks
#     fc = skus.merge(future_weeks, how="cross")
#     fc = fc.merge(mult_df, on=["category", "festival_label"], how="left")

#     # Non-festive weeks (or unseen category-festival pairs) get multiplier 1.0
#     fc["multiplier"] = np.where(
#         fc["is_festive_week"] == 1,
#         fc["multiplier"].fillna(1.0),
#         1.0,
#     )
#     fc["forecast_units"] = fc["baseline_units"] * fc["multiplier"]

#     cols = [
#         "sku_id",
#         "category",
#         "week_no",
#         "week_start",
#         "is_festive_week",
#         "festival_label",
#         "baseline_units",
#         "multiplier",
#         "forecast_units",
#         "price_inr",
#     ]
#     return fc[cols].sort_values(["sku_id", "week_no"]).reset_index(drop=True)


# if __name__ == "__main__":
#     import os
#     os.makedirs("outputs", exist_ok=True)
#     weekly_df = pd.read_csv("data/weekly_demand.csv")
#     sku_df = pd.read_csv("data/sku_master.csv")
#     calendar_df = pd.read_csv("data/calendar.csv")

#     forecast_df = make_forecast(weekly_df, sku_df, calendar_df, origin=144)
#     forecast_df.to_csv("outputs/forecast_next4w.csv", index=False)
#     print(f"Saved outputs/forecast_next4w.csv with {len(forecast_df)} rows.")

















import os
import pandas as pd
import numpy as np


def baseline(weekly_df, sku_id, week_no):
    """Calculate the non-festive 12-week rolling baseline (R2) for a SKU before week_no."""
    past_normal = weekly_df[
        (weekly_df["sku_id"] == sku_id) &
        (weekly_df["week_no"] >= week_no - 12) &
        (weekly_df["week_no"] <= week_no - 1) &
        (weekly_df["is_festive_week"] == 0)
    ]["weekly_units"].dropna()

    if len(past_normal) >= 4:
        return past_normal.mean()
    return np.nan


def festive_multipliers(weekly_df, sku_df, origin):
    """Compute mean festive uplift multipliers (R3, R4) by (category, festival_label) up to origin."""
    hist = weekly_df[weekly_df["week_no"] <= origin].copy()
    hist = hist.merge(sku_df[["sku_id", "category"]], on="sku_id", how="left")

    festive = hist[hist["is_festive_week"] == 1].copy()
    festive["baseline_units"] = festive.apply(
        lambda r: baseline(hist, r["sku_id"], r["week_no"]), axis=1
    )
    festive = festive.dropna(subset=["baseline_units", "weekly_units"])
    festive["ratio"] = festive["weekly_units"] / festive["baseline_units"]

    mult = (
        festive.groupby(["category", "festival_label"], as_index=False)["ratio"]
        .mean()
        .rename(columns={"ratio": "multiplier"})
    )
    return mult


def make_forecast(weekly_df, sku_df, calendar_df, origin=144):
    """Generate 4-week ahead demand forecast (R5) for qualifying SKUs from origin."""
    hist = weekly_df[weekly_df["week_no"] <= origin].copy()
    mult_df = festive_multipliers(hist, sku_df, origin)

    future_weeks = (
        calendar_df[
            (calendar_df["week_no"] >= origin + 1) &
            (calendar_df["week_no"] <= origin + 4)
        ][["week_no", "week_start", "is_festive_week", "festival_label"]]
        .drop_duplicates()
        .sort_values("week_no")
    )

    hist_prices = (
        hist.sort_values("week_no")
        .groupby("sku_id", as_index=False)["price_inr"]
        .last()
    )

    skus = sku_df[["sku_id", "category"]].copy()
    skus["baseline_units"] = skus["sku_id"].apply(
        lambda s: baseline(hist, s, origin + 1)
    )
    # Keep only qualifying SKUs (exclude cold-start SKUs with NaN baseline)
    skus = skus.dropna(subset=["baseline_units"]).merge(hist_prices, on="sku_id", how="left")

    fc = skus.merge(future_weeks, how="cross")
    fc = fc.merge(mult_df, on=["category", "festival_label"], how="left")

    fc["multiplier"] = np.where(
        fc["is_festive_week"] == 1,
        fc["multiplier"].fillna(1.0),
        1.0,
    )
    fc["forecast_units"] = fc["baseline_units"] * fc["multiplier"]
    fc["value_inr"] = fc["forecast_units"] * fc["price_inr"]

    cols = [
        "sku_id",
        "week_no",
        "week_start",
        "festival_label",
        "baseline_units",
        "multiplier",
        "forecast_units",
        "price_inr",
        "value_inr",
    ]
    return fc[cols].sort_values(["sku_id", "week_no"]).reset_index(drop=True)


if __name__ == "__main__":
    os.makedirs("outputs", exist_ok=True)
    weekly_df = pd.read_csv("data/weekly_demand.csv")
    sku_df = pd.read_csv("data/sku_master.csv")
    calendar_df = pd.read_csv("data/calendar.csv")

    forecast_df = make_forecast(weekly_df, sku_df, calendar_df, origin=144)
    forecast_df.to_csv("outputs/forecast_next4w.csv", index=False)

    qualifying = set(forecast_df["sku_id"].unique())
    cold_start = sku_df[~sku_df["sku_id"].isin(qualifying)][["sku_id", "sku_name"]]

    weekly_summary = (
        forecast_df.groupby(["week_no", "week_start", "festival_label"], dropna=False, as_index=False)
        .agg(cluster_units=("forecast_units", "sum"), cluster_value_inr=("value_inr", "sum"))
    )

    print(f"Saved outputs/forecast_next4w.csv with {len(forecast_df)} rows.")
    print("\nWeekly Cluster Forecast (origin=144):")
    print(weekly_summary.to_string(index=False))
    print("\nCold-start SKUs left out:")
    print(cold_start.to_string(index=False))
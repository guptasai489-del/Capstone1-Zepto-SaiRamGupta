import os
import pandas as pd
from forecast import baseline, festive_multipliers


def run_cold_start(weekly_df, sku_df, calendar_df, origin=144):
    # Identify cold-start SKUs (< 4 non-festive weeks in origin-11..origin)
    window = weekly_df[
        (weekly_df["week_no"].between(origin - 11, origin))
        & (weekly_df["is_festive_week"] == 0)
    ]
    nf_counts = (
        sku_df[["sku_id", "sku_name", "category", "launch_date"]]
        .merge(
            window.groupby("sku_id")["weekly_units"].count().rename("non_festive_weeks"),
            on="sku_id",
            how="left",
        )
        .fillna({"non_festive_weeks": 0})
    )
    cold_skus = nf_counts[nf_counts["non_festive_weeks"] < 4].copy()

    # Qualifying SKU baselines in each category
    qual_rows = []
    for sku_id, cat in zip(sku_df["sku_id"], sku_df["category"]):
        if sku_id in cold_skus["sku_id"].values:
            continue
        b = baseline(weekly_df, sku_id, origin + 1)
        if pd.notna(b):
            qual_rows.append({"sku_id": sku_id, "category": cat, "baseline_units": b})
    cat_base = (
        pd.DataFrame(qual_rows)
        .groupby("category", as_index=False)["baseline_units"]
        .mean()
        .rename(columns={"baseline_units": "cat_avg_baseline"})
    )

    # Festive multipliers up to origin
    mults = festive_multipliers(weekly_df, sku_df, origin)

    # Target weeks: origin+1 .. origin+4
    future_cal = (
        calendar_df[calendar_df["week_no"].between(origin + 1, origin + 4)][
            ["week_no", "week_start", "is_festive_week", "festival_label"]
        ]
        .drop_duplicates()
        .sort_values("week_no")
    )

    # Latest known price for each cold-start SKU
    prices = (
        weekly_df[weekly_df["week_no"] <= origin]
        .sort_values("week_no")
        .groupby("sku_id", as_index=False)["price_inr"]
        .last()
    )

    rows = []
    for _, sku in cold_skus.iterrows():
        sku_id = sku["sku_id"]
        cat = sku["category"]
        base_u = float(cat_base.loc[cat_base["category"] == cat, "cat_avg_baseline"].iloc[0])
        price = float(prices.loc[prices["sku_id"] == sku_id, "price_inr"].iloc[0])

        for _, wk in future_cal.iterrows():
            fest = wk["festival_label"]
            if wk["is_festive_week"] == 1 and pd.notna(fest):
                m_match = mults[(mults["category"] == cat) & (mults["festival_label"] == fest)]
                m = float(m_match["multiplier"].iloc[0]) if len(m_match) else 1.0
            else:
                m = 1.0

            fc_u = base_u * m
            rows.append({
                "sku_id": sku_id,
                "sku_name": sku["sku_name"],
                "category": cat,
                "week_no": int(wk["week_no"]),
                "week_start": wk["week_start"],
                "festival_label": fest if pd.notna(fest) else "",
                "baseline_units": round(base_u, 2),
                "multiplier": round(m, 4),
                "forecast_units": round(fc_u, 2),
                "lower_units": round(fc_u * 0.65, 2),
                "upper_units": round(fc_u * 1.35, 2),
                "price_inr": int(price),
                "forecast_value_inr": round(fc_u * price, 2),
            })

    return pd.DataFrame(rows)


if __name__ == "__main__":
    os.makedirs("outputs", exist_ok=True)
    weekly_df = pd.read_csv("data/weekly_demand.csv")
    sku_df = pd.read_csv("data/sku_master.csv")
    calendar_df = pd.read_csv("data/calendar.csv")

    cs = run_cold_start(weekly_df, sku_df, calendar_df, origin=144)
    out_path = "outputs/forecast_cold_start.csv"
    cs.to_csv(out_path, index=False)

    print(f"Saved {out_path} with {len(cs)} rows.")
    print(f"Total 4-week cold-start units: {cs['forecast_units'].sum():,.2f}")
    print(f"Total 4-week cold-start value: INR {cs['forecast_value_inr'].sum():,.2f}")
    print("\nSummary by SKU:")
    print(
        cs.groupby(["sku_id", "sku_name", "category"], as_index=False)
        .agg(total_units=("forecast_units", "sum"), total_value_inr=("forecast_value_inr", "sum"))
        .to_string(index=False)
    )
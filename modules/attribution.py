import json
import pandas as pd
import numpy as np

def load_campaigns():
    with open("data/campaigns.json", "r") as f:
        return json.load(f)

def run_attribution_analysis():
    campaigns = load_campaigns()
    df = pd.DataFrame(campaigns)

    # ── LAST TOUCH ATTRIBUTION ──────────────────────────
    last_touch = df.groupby("channel").agg(
        total_conversions=("conversions", "sum"),
        total_revenue=("revenue_generated", "sum"),
        total_spend=("budget_spent", "sum")
    ).reset_index()

    last_touch["revenue_pct"] = (
        last_touch["total_revenue"] /
        last_touch["total_revenue"].sum() * 100
    ).round(2)

    last_touch["roas"] = (
        last_touch["total_revenue"] /
        last_touch["total_spend"]
    ).round(2)

    last_touch["cac"] = (
        last_touch["total_spend"] /
        last_touch["total_conversions"]
    ).round(2)

    # ── LINEAR ATTRIBUTION ──────────────────────────────
    linear = last_touch.copy()
    linear["linear_revenue_pct"] = round(100 / len(linear), 2)

    # ── TIME DECAY ATTRIBUTION ──────────────────────────
    decay_weights = {
        "Instagram Ads": 0.25,
        "Google Search": 0.30,
        "YouTube Ads": 0.10,
        "Influencer": 0.20,
        "Email": 0.10,
        "Affiliate": 0.05
    }

    total_revenue = df["revenue_generated"].sum()
    time_decay = []
    for channel, weight in decay_weights.items():
        channel_data = df[df["channel"] == channel]
        time_decay.append({
            "channel": channel,
            "decay_weight": weight,
            "attributed_revenue": round(total_revenue * weight),
            "attributed_pct": round(weight * 100, 2)
        })

    time_decay_df = pd.DataFrame(time_decay)

    # ── POSITION BASED (U-SHAPED) ATTRIBUTION ──────────
    position_weights = {
        "Instagram Ads": 0.30,
        "Google Search": 0.25,
        "Influencer": 0.20,
        "YouTube Ads": 0.12,
        "Email": 0.08,
        "Affiliate": 0.05
    }

    position_based = []
    for channel, weight in position_weights.items():
        position_based.append({
            "channel": channel,
            "position_weight": weight,
            "attributed_revenue": round(total_revenue * weight),
            "attributed_pct": round(weight * 100, 2)
        })

    position_df = pd.DataFrame(position_based)

    # ── MONTHLY PERFORMANCE ─────────────────────────────
    monthly = df.groupby("month").agg(
        total_spend=("budget_spent", "sum"),
        total_revenue=("revenue_generated", "sum"),
        total_conversions=("conversions", "sum")
    ).reset_index()

    monthly["roas"] = (
        monthly["total_revenue"] / monthly["total_spend"]
    ).round(2)

    monthly["cac"] = (
        monthly["total_spend"] / monthly["total_conversions"]
    ).round(2)

    # ── CHANNEL EFFICIENCY SCORE ────────────────────────
    last_touch["efficiency_score"] = (
        (last_touch["roas"] / last_touch["roas"].max() * 50) +
        (last_touch["total_conversions"] / last_touch["total_conversions"].max() * 30) +
        ((1 - last_touch["cac"] / last_touch["cac"].max()) * 20)
    ).round(2)

    best_channel = last_touch.loc[last_touch["efficiency_score"].idxmax(), "channel"]
    worst_channel = last_touch.loc[last_touch["efficiency_score"].idxmin(), "channel"]

    return {
        "df": df,
        "last_touch": last_touch,
        "time_decay": time_decay_df,
        "position_based": position_df,
        "monthly": monthly,
        "total_spend": round(df["budget_spent"].sum()),
        "total_revenue": round(df["revenue_generated"].sum()),
        "total_conversions": int(df["conversions"].sum()),
        "overall_roas": round(df["revenue_generated"].sum() / df["budget_spent"].sum(), 2),
        "best_channel": best_channel,
        "worst_channel": worst_channel
    }

if __name__ == "__main__":
    results = run_attribution_analysis()
    print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("MODULE 2 — CAMPAIGN ATTRIBUTION")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"Total Spend      : ₹{results['total_spend']:,}")
    print(f"Total Revenue    : ₹{results['total_revenue']:,}")
    print(f"Total Conversions: {results['total_conversions']:,}")
    print(f"Overall ROAS     : {results['overall_roas']}x")
    print(f"Best Channel     : {results['best_channel']}")
    print(f"Worst Channel    : {results['worst_channel']}")
    print("\nCHANNEL PERFORMANCE (Last Touch):")
    print(results["last_touch"][["channel","total_conversions","roas","cac","efficiency_score"]].to_string(index=False))
    print("\nTIME DECAY ATTRIBUTION:")
    print(results["time_decay"][["channel","attributed_pct","attributed_revenue"]].to_string(index=False))
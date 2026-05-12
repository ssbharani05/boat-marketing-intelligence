import json
import pandas as pd
import numpy as np

def load_customers():
    with open("data/customers.json", "r") as f:
        return json.load(f)

def run_clv_analysis():
    customers = load_customers()

    clv_data = []
    for c in customers:
        avg_order_value = c["monetary"] / c["frequency"] if c["frequency"] > 0 else 0
        purchase_frequency = c["frequency"]
        retention_prob = 0.30 if c["is_retained"] else 0.05

        # CLV = AOV x Frequency x Gross Margin x (Retention / (1 - Retention))
        gross_margin = 0.286
        clv_1yr = avg_order_value * purchase_frequency * gross_margin
        clv_3yr = clv_1yr * (retention_prob / (1 - retention_prob + 0.001)) * 3

        # Tier classification
        if clv_3yr > 15000:
            tier = "💎 Platinum"
        elif clv_3yr > 8000:
            tier = "🥇 Gold"
        elif clv_3yr > 3000:
            tier = "🥈 Silver"
        else:
            tier = "🥉 Bronze"

        clv_data.append({
            "customer_id": c["customer_id"],
            "city": c["city"],
            "age_group": c["age_group"],
            "segment": c["segment"],
            "avg_order_value": round(avg_order_value, 2),
            "purchase_frequency": purchase_frequency,
            "monetary": c["monetary"],
            "retention_prob": retention_prob,
            "clv_1yr": round(clv_1yr, 2),
            "clv_3yr": round(clv_3yr, 2),
            "clv_tier": tier,
            "is_retained": c["is_retained"]
        })

    df = pd.DataFrame(clv_data)

    # Tier summary
    tier_summary = df.groupby("clv_tier").agg(
        count=("customer_id", "count"),
        avg_clv_1yr=("clv_1yr", "mean"),
        avg_clv_3yr=("clv_3yr", "mean"),
        total_clv_3yr=("clv_3yr", "sum")
    ).round(2).reset_index()

    tier_summary["portfolio_pct"] = (
        tier_summary["total_clv_3yr"] /
        tier_summary["total_clv_3yr"].sum() * 100
    ).round(2)

    # Age group CLV
    age_clv = df.groupby("age_group").agg(
        avg_clv_3yr=("clv_3yr", "mean"),
        avg_aov=("avg_order_value", "mean"),
        count=("customer_id", "count")
    ).round(2).reset_index().sort_values("avg_clv_3yr", ascending=False)

    # City CLV
    city_clv = df.groupby("city").agg(
        avg_clv_3yr=("clv_3yr", "mean"),
        total_clv=("clv_3yr", "sum"),
        count=("customer_id", "count")
    ).round(2).reset_index().sort_values("avg_clv_3yr", ascending=False)

    # Segment CLV
    segment_clv = df.groupby("segment").agg(
        avg_clv_3yr=("clv_3yr", "mean"),
        avg_aov=("avg_order_value", "mean"),
        count=("customer_id", "count")
    ).round(2).reset_index().sort_values("avg_clv_3yr", ascending=False)

    total_portfolio_clv = df["clv_3yr"].sum()
    avg_clv = df["clv_3yr"].mean()
    retained_clv = df[df["is_retained"]]["clv_3yr"].mean()
    lost_clv = df[~df["is_retained"]]["clv_3yr"].mean()
    clv_gap = round(retained_clv - lost_clv, 2)

    return {
        "df": df,
        "tier_summary": tier_summary,
        "age_clv": age_clv,
        "city_clv": city_clv,
        "segment_clv": segment_clv,
        "total_portfolio_clv": round(total_portfolio_clv, 2),
        "avg_clv": round(avg_clv, 2),
        "retained_clv": round(retained_clv, 2),
        "lost_clv": round(lost_clv, 2),
        "clv_gap": clv_gap
    }

if __name__ == "__main__":
    results = run_clv_analysis()
    print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("MODULE 3 — CUSTOMER LIFETIME VALUE")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"Total Portfolio CLV : ₹{results['total_portfolio_clv']:,.2f}")
    print(f"Avg CLV per customer: ₹{results['avg_clv']:,.2f}")
    print(f"Retained Customer CLV: ₹{results['retained_clv']:,.2f}")
    print(f"Lost Customer CLV   : ₹{results['lost_clv']:,.2f}")
    print(f"CLV Gap (Retained vs Lost): ₹{results['clv_gap']:,.2f}")
    print("\nCLV TIER BREAKDOWN:")
    print(results["tier_summary"][["clv_tier","count","avg_clv_3yr","portfolio_pct"]].to_string(index=False))
    print("\nCLV BY AGE GROUP:")
    print(results["age_clv"].to_string(index=False))
    print("\nTOP CITIES BY CLV:")
    print(results["city_clv"].head(5).to_string(index=False))
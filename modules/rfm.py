import json
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from sklearn.cluster import KMeans

def load_customers():
    with open("data/customers.json", "r") as f:
        return json.load(f)

def run_rfm_analysis():
    customers = load_customers()

    # Build RFM dataframe
    rfm_data = []
    for c in customers:
        rfm_data.append({
            "customer_id": c["customer_id"],
            "city": c["city"],
            "age_group": c["age_group"],
            "segment": c["segment"],
            "recency": c["recency_days"],
            "frequency": c["frequency"],
            "monetary": c["monetary"]
        })

    df = pd.DataFrame(rfm_data)

    # Score R, F, M on 1-5 scale
    df["r_score"] = pd.qcut(df["recency"], q=5, labels=[5,4,3,2,1])
    df["f_score"] = pd.qcut(df["frequency"].rank(method="first"), q=5, labels=[1,2,3,4,5])
    df["m_score"] = pd.qcut(df["monetary"], q=5, labels=[1,2,3,4,5])

    df["rfm_score"] = (
        df["r_score"].astype(int) +
        df["f_score"].astype(int) +
        df["m_score"].astype(int)
    )

    # Segment based on RFM score
    def assign_segment(score):
        if score >= 13:
            return "🏆 Champions"
        elif score >= 10:
            return "💚 Loyal Customers"
        elif score >= 7:
            return "⚠️ At Risk"
        elif score >= 4:
            return "😴 Hibernating"
        else:
            return "❌ Lost"

    df["rfm_segment"] = df["rfm_score"].apply(assign_segment)

    # Summary stats
    segment_summary = df.groupby("rfm_segment").agg(
        count=("customer_id", "count"),
        avg_recency=("recency", "mean"),
        avg_frequency=("frequency", "mean"),
        avg_monetary=("monetary", "mean"),
        total_revenue=("monetary", "sum")
    ).round(2).reset_index()

    segment_summary["revenue_pct"] = (
        segment_summary["total_revenue"] /
        segment_summary["total_revenue"].sum() * 100
    ).round(2)

    # City breakdown
    city_summary = df.groupby("city").agg(
        customers=("customer_id", "count"),
        avg_monetary=("monetary", "mean"),
        avg_rfm_score=("rfm_score", "mean")
    ).round(2).reset_index().sort_values("avg_monetary", ascending=False)

    # Age group breakdown
    age_summary = df.groupby("age_group").agg(
        customers=("customer_id", "count"),
        avg_monetary=("monetary", "mean"),
        avg_frequency=("frequency", "mean")
    ).round(2).reset_index()

    return {
        "df": df,
        "segment_summary": segment_summary,
        "city_summary": city_summary,
        "age_summary": age_summary,
        "total_customers": len(df),
        "avg_order_value": round(df["monetary"].mean(), 2),
        "retention_rate": round((df["frequency"] > 1).sum() / len(df) * 100, 2)
    }

if __name__ == "__main__":
    results = run_rfm_analysis()
    print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("MODULE 1 — RFM CUSTOMER SEGMENTATION")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"Total Customers  : {results['total_customers']}")
    print(f"Avg Order Value  : ₹{results['avg_order_value']}")
    print(f"Retention Rate   : {results['retention_rate']}%")
    print("\nSEGMENT BREAKDOWN:")
    print(results["segment_summary"][["rfm_segment","count","avg_monetary","revenue_pct"]].to_string(index=False))
    print("\nTOP CITIES BY SPEND:")
    print(results["city_summary"].head(5).to_string(index=False))
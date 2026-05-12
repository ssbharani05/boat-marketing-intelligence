import json
import pandas as pd
import numpy as np
from statsmodels.tsa.holtwinters import ExponentialSmoothing

def load_financials():
    with open("data/financials.json") as f:
        return json.load(f)

def run_forecast_analysis():
    financials = load_financials()
    df = pd.DataFrame(financials)
    df["month"] = pd.to_datetime(df["month"])
    df = df.sort_values("month").reset_index(drop=True)

    # ── REVENUE FORECAST ────────────────────────────────
    revenue_series = df["revenue"]

    model = ExponentialSmoothing(
        revenue_series,
        trend="add",
        seasonal="add",
        seasonal_periods=6
    ).fit()

    forecast_periods = 6
    forecast = model.forecast(forecast_periods)

    last_date = df["month"].iloc[-1]
    forecast_dates = pd.date_range(
        start=last_date + pd.DateOffset(months=1),
        periods=forecast_periods,
        freq="MS"
    )

    forecast_df = pd.DataFrame({
        "month": forecast_dates.strftime("%Y-%m"),
        "predicted_revenue": forecast.values.round().astype(int),
        "lower_bound": (forecast.values * 0.92).round().astype(int),
        "upper_bound": (forecast.values * 1.08).round().astype(int),
        "is_forecast": True
    })

    # Historical df
    historical_df = df[["month", "revenue", "marketing_spend", "gross_margin_pct"]].copy()
    historical_df["month"] = historical_df["month"].dt.strftime("%Y-%m")
    historical_df["is_forecast"] = False

    # ── MARKETING SPEND FORECAST ────────────────────────
    spend_model = ExponentialSmoothing(
        df["marketing_spend"],
        trend="add",
        seasonal="add",
        seasonal_periods=6
    ).fit()

    spend_forecast = spend_model.forecast(forecast_periods)
    forecast_df["predicted_spend"] = spend_forecast.values.round().astype(int)
    forecast_df["predicted_roas"] = (
        forecast_df["predicted_revenue"] /
        forecast_df["predicted_spend"]
    ).round(2)

    # ── GROWTH METRICS ──────────────────────────────────
    avg_monthly_growth = df["revenue"].pct_change().mean() * 100
    festive_lift = df[df["is_festive"]]["revenue"].mean() / df[~df["is_festive"]]["revenue"].mean()
    next_quarter_revenue = forecast_df["predicted_revenue"].iloc[:3].sum()
    current_quarter_revenue = df["revenue"].iloc[-3:].sum()
    qoq_growth = (next_quarter_revenue - current_quarter_revenue) / current_quarter_revenue * 100

    # ── CHANNEL REVENUE CONTRIBUTION ────────────────────
    channel_contribution = pd.DataFrame({
        "channel": ["Online (Amazon/Flipkart)", "D2C Website", "Offline Retail", "Quick Commerce"],
        "current_pct": [55.6, 15.0, 24.4, 5.0],
        "projected_pct": [50.0, 20.0, 22.0, 8.0],
        "trend": ["Declining", "Growing", "Stable", "Emerging"]
    })

    # ── RETENTION IMPACT ON REVENUE ─────────────────────
    retention_scenarios = []
    base_customers = 15_000_000
    avg_clv = 1726.91

    for retention_rate in [0.30, 0.35, 0.40, 0.45, 0.50]:
        retained = base_customers * retention_rate
        lost = base_customers * (1 - retention_rate)
        revenue_impact = (retained * avg_clv * 0.3) - (lost * 500)
        retention_scenarios.append({
            "retention_rate": f"{int(retention_rate*100)}%",
            "retained_customers": int(retained),
            "estimated_revenue_impact": round(revenue_impact)
        })

    retention_df = pd.DataFrame(retention_scenarios)

    return {
        "historical_df": historical_df,
        "forecast_df": forecast_df,
        "avg_monthly_growth": round(avg_monthly_growth, 2),
        "festive_lift": round(festive_lift, 2),
        "next_quarter_revenue": next_quarter_revenue,
        "current_quarter_revenue": current_quarter_revenue,
        "qoq_growth": round(qoq_growth, 2),
        "channel_contribution": channel_contribution,
        "retention_df": retention_df,
        "total_forecast_6m": int(forecast_df["predicted_revenue"].sum())
    }

if __name__ == "__main__":
    results = run_forecast_analysis()
    print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("MODULE 6 — REVENUE FORECASTING")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"Avg Monthly Growth  : {results['avg_monthly_growth']}%")
    print(f"Festive Season Lift : {results['festive_lift']}x")
    print(f"QoQ Growth (Next Q) : {results['qoq_growth']}%")
    print(f"6 Month Forecast    : Rs {results['total_forecast_6m']:,}")
    print("\n6 MONTH REVENUE FORECAST:")
    print(results["forecast_df"][["month","predicted_revenue","lower_bound","upper_bound","predicted_roas"]].to_string(index=False))
    print("\nRETENTION IMPACT ON REVENUE:")
    print(results["retention_df"].to_string(index=False))
    print("\nCHANNEL REVENUE CONTRIBUTION:")
    print(results["channel_contribution"].to_string(index=False))
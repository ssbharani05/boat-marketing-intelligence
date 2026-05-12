import json
import pandas as pd
import numpy as np
from statsmodels.regression.linear_model import OLS
from statsmodels.tools import add_constant

def load_data():
    with open("data/campaigns.json") as f:
        campaigns = json.load(f)
    with open("data/financials.json") as f:
        financials = json.load(f)
    return campaigns, financials

def run_mmm_analysis():
    campaigns, financials = load_data()

    camp_df = pd.DataFrame(campaigns)
    fin_df = pd.DataFrame(financials)

    monthly_spend = camp_df.pivot_table(
        index="month",
        columns="channel",
        values="budget_spent",
        aggfunc="sum"
    ).reset_index()

    merged = pd.merge(fin_df[["month","revenue","is_festive"]], monthly_spend, on="month")
    merged["festive_flag"] = merged["is_festive"].astype(int)
    merged = merged.dropna()

    channels = ["Instagram Ads", "Google Search", "YouTube Ads", "Influencer", "Email", "Affiliate"]

    X = merged[channels + ["festive_flag"]]
    X_const = add_constant(X)
    y = merged["revenue"]

    model = OLS(y, X_const).fit()

    coefs = pd.DataFrame({
        "channel": channels + ["festive_flag"],
        "coefficient": model.params[1:len(channels)+2].values,
        "p_value": model.pvalues[1:len(channels)+2].values
    })

    coefs["roi_contribution"] = (
        coefs["coefficient"] /
        coefs["coefficient"].abs().sum() * 100
    ).round(2)

    coefs = coefs[coefs["channel"] != "festive_flag"].sort_values(
        "roi_contribution", ascending=False
    )

    total_monthly_budget = fin_df["marketing_spend"].mean()

    current_alloc = camp_df.groupby("channel")["budget_spent"].sum()
    current_alloc_pct = (current_alloc / current_alloc.sum() * 100).round(2)

    positive_coefs = coefs[coefs["coefficient"] > 0].copy()
    positive_coefs["optimal_pct"] = (
        positive_coefs["coefficient"] /
        positive_coefs["coefficient"].sum() * 100
    ).round(2)

    all_channels_alloc = []
    for ch in channels:
        current_pct = float(current_alloc_pct.get(ch, 0))
        opt_row = positive_coefs[positive_coefs["channel"] == ch]
        optimal_pct = float(opt_row["optimal_pct"].values[0]) if len(opt_row) > 0 else 5.0

        current_budget = total_monthly_budget * current_pct / 100
        optimal_budget = total_monthly_budget * optimal_pct / 100
        delta = optimal_budget - current_budget

        all_channels_alloc.append({
            "channel": ch,
            "current_pct": current_pct,
            "optimal_pct": optimal_pct,
            "current_budget": round(current_budget),
            "optimal_budget": round(optimal_budget),
            "budget_delta": round(delta),
            "action": "Increase" if delta > 0 else "Decrease"
        })

    allocation_df = pd.DataFrame(all_channels_alloc)

    # Scenario analysis using mean channel spend
    scenarios = []
    mean_channel_spend = merged[channels].mean()

    for multiplier, label in [
        (0.8, "Budget Cut 20%"),
        (1.0, "Current Budget"),
        (1.2, "Budget Increase 20%"),
        (1.5, "Budget Increase 50%")
    ]:
        scenario_row = (mean_channel_spend * multiplier).to_dict()
        scenario_row["festive_flag"] = 0

        scenario_df = pd.DataFrame([scenario_row])
        scenario_df_const = add_constant(scenario_df, has_constant="add")

        # Align columns exactly with training data
        scenario_df_const = scenario_df_const.reindex(columns=X_const.columns, fill_value=0)

        predicted_revenue = model.predict(scenario_df_const).values[0]
        scenario_budget = total_monthly_budget * multiplier

        scenarios.append({
            "scenario": label,
            "budget": round(scenario_budget),
            "predicted_revenue": round(predicted_revenue),
            "predicted_roas": round(predicted_revenue / scenario_budget, 2)
        })

    scenarios_df = pd.DataFrame(scenarios)

    return {
        "model_r2": round(model.rsquared, 4),
        "coefs": coefs,
        "allocation_df": allocation_df,
        "scenarios_df": scenarios_df,
        "total_monthly_budget": round(total_monthly_budget),
        "model_summary": model.summary()
    }

if __name__ == "__main__":
    results = run_mmm_analysis()
    print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("MODULE 5 — MARKETING MIX MODEL")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"Model R2 Score   : {results['model_r2']}")
    print(f"Monthly Budget   : Rs {results['total_monthly_budget']:,}")
    print("\nCHANNEL ROI CONTRIBUTION:")
    print(results["coefs"][["channel","roi_contribution","p_value"]].to_string(index=False))
    print("\nBUDGET OPTIMIZATION:")
    print(results["allocation_df"][["channel","current_pct","optimal_pct","action"]].to_string(index=False))
    print("\nSCENARIO ANALYSIS:")
    print(results["scenarios_df"].to_string(index=False))

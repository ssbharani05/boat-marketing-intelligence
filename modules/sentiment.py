import json
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

def load_reviews():
    with open("data/reviews.json", "r") as f:
        return json.load(f)

def run_sentiment_analysis():
    reviews = load_reviews()
    analyzer = SentimentIntensityAnalyzer()

    results = []
    for r in reviews:
        scores = analyzer.polarity_scores(r["review_text"])

        # VADER compound score → sentiment label
        compound = scores["compound"]
        if compound >= 0.05:
            vader_sentiment = "positive"
        elif compound <= -0.05:
            vader_sentiment = "negative"
        else:
            vader_sentiment = "neutral"

        results.append({
            "review_id": r["review_id"],
            "product": r["product"],
            "category": r["category"],
            "platform": r["platform"],
            "rating": r["rating"],
            "review_text": r["review_text"],
            "actual_sentiment": r["actual_sentiment"],
            "vader_sentiment": vader_sentiment,
            "compound_score": round(compound, 4),
            "positive_score": round(scores["pos"], 4),
            "negative_score": round(scores["neg"], 4),
            "neutral_score": round(scores["neu"], 4),
            "date": r["date"]
        })

    df = pd.DataFrame(results)

    # Accuracy check
    accuracy = (df["actual_sentiment"] == df["vader_sentiment"]).mean() * 100

    # Overall sentiment breakdown
    sentiment_counts = df["vader_sentiment"].value_counts().reset_index()
    sentiment_counts.columns = ["sentiment", "count"]
    sentiment_counts["percentage"] = (
        sentiment_counts["count"] / len(df) * 100
    ).round(2)

    # Sentiment by product
    product_sentiment = df.groupby(["product", "vader_sentiment"]).size().unstack(fill_value=0).reset_index()
    product_sentiment["total"] = product_sentiment.get("positive", 0) + product_sentiment.get("negative", 0) + product_sentiment.get("neutral", 0)
    product_sentiment["positive_pct"] = (product_sentiment.get("positive", 0) / product_sentiment["total"] * 100).round(2)
    product_sentiment["negative_pct"] = (product_sentiment.get("negative", 0) / product_sentiment["total"] * 100).round(2)
    product_sentiment = product_sentiment.sort_values("positive_pct", ascending=False)

    # Sentiment by category
    category_sentiment = df.groupby("category").agg(
        avg_compound=("compound_score", "mean"),
        avg_rating=("rating", "mean"),
        total_reviews=("review_id", "count"),
        positive_count=("vader_sentiment", lambda x: (x == "positive").sum()),
        negative_count=("vader_sentiment", lambda x: (x == "negative").sum())
    ).round(2).reset_index()

    category_sentiment["sentiment_score"] = (
        category_sentiment["avg_compound"] * 100
    ).round(2)

    # Sentiment by platform
    platform_sentiment = df.groupby("platform").agg(
        avg_rating=("rating", "mean"),
        avg_compound=("compound_score", "mean"),
        total_reviews=("review_id", "count")
    ).round(2).reset_index().sort_values("avg_compound", ascending=False)

    # Monthly sentiment trend
    df["month"] = pd.to_datetime(df["date"]).dt.to_period("M").astype(str)
    monthly_sentiment = df.groupby("month").agg(
        avg_compound=("compound_score", "mean"),
        avg_rating=("rating", "mean"),
        total_reviews=("review_id", "count")
    ).round(3).reset_index()

    # Net Promoter Score proxy
    promoters = len(df[df["rating"] >= 4])
    detractors = len(df[df["rating"] <= 2])
    nps_proxy = round((promoters - detractors) / len(df) * 100, 2)

    # Top positive and negative reviews
    top_positive = df[df["vader_sentiment"] == "positive"].nlargest(3, "compound_score")[["product", "review_text", "compound_score"]]
    top_negative = df[df["vader_sentiment"] == "negative"].nsmallest(3, "compound_score")[["product", "review_text", "compound_score"]]

    return {
        "df": df,
        "accuracy": round(accuracy, 2),
        "sentiment_counts": sentiment_counts,
        "product_sentiment": product_sentiment,
        "category_sentiment": category_sentiment,
        "platform_sentiment": platform_sentiment,
        "monthly_sentiment": monthly_sentiment,
        "nps_proxy": nps_proxy,
        "total_reviews": len(df),
        "avg_compound": round(df["compound_score"].mean(), 4),
        "avg_rating": round(df["rating"].mean(), 2),
        "top_positive": top_positive,
        "top_negative": top_negative
    }

if __name__ == "__main__":
    results = run_sentiment_analysis()
    print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("MODULE 4 — SOCIAL SENTIMENT ANALYSIS")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"Total Reviews    : {results['total_reviews']}")
    print(f"VADER Accuracy   : {results['accuracy']}%")
    print(f"Avg Compound     : {results['avg_compound']}")
    print(f"Avg Rating       : {results['avg_rating']}/5")
    print(f"NPS Proxy Score  : {results['nps_proxy']}")
    print("\nSENTIMENT BREAKDOWN:")
    print(results["sentiment_counts"].to_string(index=False))
    print("\nSENTIMENT BY CATEGORY:")
    print(results["category_sentiment"][["category","avg_rating","sentiment_score","total_reviews"]].to_string(index=False))
    print("\nSENTIMENT BY PLATFORM:")
    print(results["platform_sentiment"].to_string(index=False))
import json
import random
from datetime import datetime, timedelta

random.seed(42)

# ── CUSTOMERS ─────────────────────────────────────────────
products = [
    {"name": "Airdopes 141", "price": 1299, "category": "TWS"},
    {"name": "Airdopes 441", "price": 2999, "category": "TWS"},
    {"name": "Rockerz 450", "price": 1499, "category": "Headphone"},
    {"name": "Rockerz 550", "price": 2499, "category": "Headphone"},
    {"name": "Stone 1400", "price": 1999, "category": "Speaker"},
    {"name": "Stone 650", "price": 3499, "category": "Speaker"},
    {"name": "Wave Sigma", "price": 1999, "category": "Smartwatch"},
    {"name": "Wave Matrix", "price": 2999, "category": "Smartwatch"},
    {"name": "Nirvana Ion", "price": 4999, "category": "TWS Premium"},
    {"name": "Immortal 1000D", "price": 3999, "category": "Gaming"}
]

channels = ["Amazon", "Flipkart", "boAt Website", "Offline Store", "Myntra"]
channel_weights = [0.40, 0.25, 0.15, 0.15, 0.05]
cities = ["Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Chennai", "Pune", "Kolkata", "Ahmedabad"]
segments_map = ["Trendsetter", "Fitness Freak", "Gamer", "Casual Listener", "Premium Buyer"]

customers = []
base_date = datetime(2024, 1, 1)

for i in range(1000):
    # 30% retention — real boAt number
    is_retained = random.random() < 0.30
    num_orders = random.randint(2, 8) if is_retained else 1

    orders = []
    last_purchase = base_date + timedelta(days=random.randint(0, 500))

    for j in range(num_orders):
        product = random.choice(products)
        order_date = last_purchase - timedelta(days=random.randint(0, 300))
        orders.append({
            "order_id": f"ORD{i:04d}{j:02d}",
            "date": order_date.strftime("%Y-%m-%d"),
            "product": product["name"],
            "category": product["category"],
            "amount": product["price"] + random.randint(-100, 200),
            "channel": random.choices(channels, weights=channel_weights)[0]
        })

    total_spend = sum(o["amount"] for o in orders)
    days_since_last = (datetime(2025, 6, 30) - last_purchase).days

    customers.append({
        "customer_id": f"CUST{i:04d}",
        "city": random.choice(cities),
        "age_group": random.choices(["18-24", "25-30", "31-35", "36-45"], weights=[0.35, 0.30, 0.20, 0.15])[0],
        "segment": random.choice(segments_map),
        "recency_days": days_since_last,
        "frequency": num_orders,
        "monetary": round(total_spend, 2),
        "orders": orders,
        "is_retained": is_retained
    })

with open("data/customers.json", "w") as f:
    json.dump(customers, f, indent=2)
print(f"customers.json — {len(customers)} customers created")

# ── CAMPAIGNS ─────────────────────────────────────────────
campaign_channels = {
    "Instagram Ads": {"budget_pct": 0.28, "avg_ctr": 0.032, "avg_cpc": 18},
    "Google Search": {"budget_pct": 0.22, "avg_ctr": 0.045, "avg_cpc": 22},
    "YouTube Ads": {"budget_pct": 0.18, "avg_ctr": 0.015, "avg_cpc": 12},
    "Influencer": {"budget_pct": 0.20, "avg_ctr": 0.055, "avg_cpc": 35},
    "Email": {"budget_pct": 0.07, "avg_ctr": 0.021, "avg_cpc": 3},
    "Affiliate": {"budget_pct": 0.05, "avg_ctr": 0.028, "avg_cpc": 8}
}

monthly_budget = 389_00_00_000 / 12  # ₹389 Cr annual / 12

campaigns = []
for month_offset in range(18):
    month_date = datetime(2024, 1, 1) + timedelta(days=30 * month_offset)
    month_str = month_date.strftime("%Y-%m")

    is_festive = month_date.month in [10, 11, 12]
    budget_multiplier = 1.4 if is_festive else 1.0

    for channel, metrics in campaign_channels.items():
        budget = monthly_budget * metrics["budget_pct"] * budget_multiplier
        impressions = int(budget / metrics["avg_cpc"] * 1000 * random.uniform(0.85, 1.15))
        clicks = int(impressions * metrics["avg_ctr"] * random.uniform(0.9, 1.1))
        conversions = int(clicks * random.uniform(0.02, 0.06))
        revenue_generated = conversions * random.randint(1500, 3500)

        campaigns.append({
            "month": month_str,
            "channel": channel,
            "budget_spent": round(budget, 2),
            "impressions": impressions,
            "clicks": clicks,
            "ctr": round(clicks / impressions * 100, 2),
            "conversions": conversions,
            "revenue_generated": revenue_generated,
            "roas": round(revenue_generated / budget, 2),
            "cac": round(budget / conversions if conversions > 0 else 0, 2),
            "is_festive_season": is_festive
        })

with open("data/campaigns.json", "w") as f:
    json.dump(campaigns, f, indent=2)
print(f"campaigns.json — {len(campaigns)} campaign records created")

# ── REVIEWS ───────────────────────────────────────────────
positive_reviews = [
    "Amazing sound quality for the price. Best TWS under 2000.",
    "Battery life is incredible. Using it for 6 months no issues.",
    "boAt Airdopes connectivity is seamless. Worth every rupee.",
    "Great bass, comfortable fit. Highly recommend for gym use.",
    "Excellent product. Looks premium and sounds great.",
    "Value for money. Much better than other brands in this range.",
    "Fast delivery, great packaging, product works perfectly.",
    "Crystal clear audio, mic quality is surprisingly good.",
    "Been using for 3 months. Zero complaints. Love it.",
    "Bought as a gift. The person absolutely loved it."
]

negative_reviews = [
    "Left earbud stopped working after 2 months. Poor quality.",
    "Customer service is terrible. No response for 2 weeks.",
    "Sound quality degraded after 3 months of use. Disappointed.",
    "Charging case broke within a month. Not durable at all.",
    "ANC is almost non-existent. False advertising.",
    "Connectivity keeps dropping. Very frustrating product.",
    "Build quality is cheap. Feels like it will break any day.",
    "Battery drains too fast. Not as advertised.",
    "Returned the product. Did not match the description.",
    "Warranty claim rejected without proper reason. Awful experience."
]

neutral_reviews = [
    "Decent product for the price. Nothing exceptional.",
    "Average sound quality. Expected better from boAt.",
    "Works fine but nothing outstanding. Just okay.",
    "Build quality is average. Gets the job done.",
    "Okay product. Neither great nor terrible.",
    "Sound is decent. Could be better for this price range.",
    "Packaging was good. Product is average.",
    "Performance is acceptable. Not the best in category.",
    "Works as described. Basic features only.",
    "Standard boAt quality. Nothing new to offer."
]

reviews = []
for i in range(500):
    sentiment_roll = random.random()
    if sentiment_roll < 0.55:
        text = random.choice(positive_reviews)
        rating = random.randint(4, 5)
        sentiment = "positive"
    elif sentiment_roll < 0.80:
        text = random.choice(neutral_reviews)
        rating = random.randint(3, 4)
        sentiment = "neutral"
    else:
        text = random.choice(negative_reviews)
        rating = random.randint(1, 2)
        sentiment = "negative"

    product = random.choice(products)
    review_date = datetime(2024, 1, 1) + timedelta(days=random.randint(0, 540))

    reviews.append({
        "review_id": f"REV{i:04d}",
        "product": product["name"],
        "category": product["category"],
        "rating": rating,
        "review_text": text,
        "actual_sentiment": sentiment,
        "platform": random.choices(["Amazon", "Flipkart", "Google Play", "boAt Website"],
                                   weights=[0.40, 0.30, 0.20, 0.10])[0],
        "date": review_date.strftime("%Y-%m-%d"),
        "helpful_votes": random.randint(0, 150)
    })

with open("data/reviews.json", "w") as f:
    json.dump(reviews, f, indent=2)
print(f"reviews.json — {len(reviews)} reviews created")

# ── FINANCIALS ────────────────────────────────────────────
financials = []
base_monthly_revenue = 3100_00_00_000 / 12

for month_offset in range(18):
    month_date = datetime(2024, 1, 1) + timedelta(days=30 * month_offset)
    month_str = month_date.strftime("%Y-%m")

    is_festive = month_date.month in [10, 11, 12]
    seasonal_multiplier = random.uniform(1.3, 1.6) if is_festive else random.uniform(0.85, 1.1)

    revenue = base_monthly_revenue * seasonal_multiplier
    marketing_spend = revenue * random.uniform(0.11, 0.14)
    cogs = revenue * (1 - 0.286)
    gross_profit = revenue - cogs
    ebitda = gross_profit - marketing_spend - (revenue * 0.08)

    financials.append({
        "month": month_str,
        "revenue": round(revenue),
        "cogs": round(cogs),
        "gross_profit": round(gross_profit),
        "gross_margin_pct": round((gross_profit / revenue) * 100, 2),
        "marketing_spend": round(marketing_spend),
        "ebitda": round(ebitda),
        "ebitda_margin_pct": round((ebitda / revenue) * 100, 2),
        "online_revenue_pct": round(random.uniform(68, 73), 2),
        "offline_revenue_pct": round(random.uniform(27, 32), 2),
        "new_customers": random.randint(80000, 150000),
        "returning_customers": random.randint(25000, 45000),
        "is_festive": is_festive
    })

with open("data/financials.json", "w") as f:
    json.dump(financials, f, indent=2)
print(f"financials.json — {len(financials)} monthly records created")

print("\n✅ All data files generated successfully!")
print("📊 Based on real boAt FY25 filings, DRHP, and IDC India reports")
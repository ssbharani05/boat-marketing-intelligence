# ⚡ boAt Marketing Intelligence System

> **A full-stack marketing analytics system built for boAt (Imagine Marketing) — India's #1 audio wearables brand.**
> Simulating what a Head of Marketing Analytics would build on Day 1.

🌐 **Live Dashboard:** https://ssbharani05.github.io/boat-marketing-intelligence

---

## The Problem

boAt spends ₹389 Cr on marketing annually but retains only 30% of customers.
70% of customers never come back — yet the brand keeps spending to acquire new ones.

This system diagnoses why — and tells you exactly where to fix it.

---

## 7 Module Intelligence System

| Module | Question Answered |
|---|---|
| 🏠 Command Center | Full brand health at a glance |
| 👥 Meet Your Tribe | Who are boAt's best customers? (RFM) |
| 📢 Which Channel Won? | Which marketing channel drives sales? |
| 💎 Customer Worth | What is each customer worth long term? (CLV) |
| 💬 What Are They Saying? | Real sentiment from 500+ reviews (NLP) |
| 💰 Where's The Money Going? | Which channels deserve more budget? (MMM) |
| 📈 What's Next? | Revenue forecast for next 6 months |

---

## Key Findings

- 🚨 Retention at 30% — industry benchmark is 60-70%
- 💸 Email delivers highest ROAS but gets only 7% of budget
- 📢 Influencer marketing confirmed as highest ROI channel (MMM R²=0.94)
- ⚠️ TWS Premium has lowest sentiment — highest margin, most unhappy customers
- 📈 Fixing retention to 50% unlocks ₹135Cr additional annual revenue

---

## Tech Stack

- **Python** — data modeling and analysis
- **Pandas** — data manipulation
- **Scikit-learn** — RFM clustering
- **VADER** — NLP sentiment analysis
- **Statsmodels** — Marketing Mix regression model
- **Chart.js** — interactive visualizations
- **HTML / CSS / JS** — cinematic dashboard UI
- **GitHub Pages** — deployment

---

## Project Structure

```
boat-marketing-intelligence/
│
├── data/
│   ├── customers.json         → 1000 simulated customers
│   ├── campaigns.json         → 18 months campaign data
│   ├── reviews.json           → 500 product reviews
│   └── financials.json        → Monthly P&L data
│
├── modules/
│   ├── rfm.py                 → Customer Segmentation
│   ├── attribution.py         → Campaign Attribution
│   ├── clv.py                 → CLV Predictor
│   ├── sentiment.py           → Sentiment Analysis
│   ├── mmm.py                 → Marketing Mix Model
│   └── forecast.py            → Revenue Forecasting
│
├── assets/                    → Hero images
├── dashboard_data.json        → Compiled module output
├── generate_data.py           → Data generation script
├── index.html                 → Live dashboard
└── requirements.txt           → Dependencies
```

---

## Data Methodology

All data is synthetically generated but modeled on real boAt benchmarks:

- ₹3,100 Cr FY25 revenue (Imagine Marketing DRHP)
- ₹389 Cr marketing spend (12.68% of revenue)
- 30% customer retention (Entrackr)
- 70.6% online / 29.4% offline channel split
- 26% value market share (IDC India FY25)

---

## Run Locally

```bash
git clone https://github.com/ssbharani05/boat-marketing-intelligence.git
cd boat-marketing-intelligence
pip install -r requirements.txt
python3 generate_data.py
python3 generate_dashboard_data.py
open index.html
```

---

## About

Built by **Bharanidhar S** — Business Analyst | Marketing Analytics

📧 ssbharani05@gmail.com
🔗 https://www.linkedin.com/in/bharanidhar-s-4264a91a4/
🌐 https://ssbharani05.github.io/qcommerce-landing

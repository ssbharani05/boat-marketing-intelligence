
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.rfm import run_rfm_analysis
from modules.attribution import run_attribution_analysis
from modules.clv import run_clv_analysis
from modules.sentiment import run_sentiment_analysis
from modules.mmm import run_mmm_analysis
from modules.forecast import run_forecast_analysis

st.set_page_config(page_title="boAt War Room", page_icon="⚡", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Poppins:wght@300;400;500;600;700;900&display=swap');
html, body, [class*="css"] { font-family: 'Poppins', sans-serif; background-color: #0A0A0A; color: #FFFFFF; }
.stApp { background-color: #0A0A0A; }
section[data-testid="stSidebar"] { background-color: #0D0D0D; border-right: 1px solid rgba(0,217,255,0.1); }
div[data-testid="metric-container"] { background: #1A1F3A; border-left: 3px solid #00D9FF; border-radius: 0px; padding: 1.2rem 1.5rem; }
div[data-testid="metric-container"] label { font-size: 0.65rem; letter-spacing: 0.15em; text-transform: uppercase; color: #8B92A8; }
div[data-testid="metric-container"] [data-testid="metric-value"] { font-family: 'Bebas Neue', sans-serif; font-size: 2.2rem; color: #00D9FF; }
.section-tag { font-family: 'Bebas Neue', sans-serif; font-size: 1.4rem; letter-spacing: 0.15em; color: #FFFFFF; border-bottom: 2px solid #00D9FF; padding-bottom: 0.4rem; margin-bottom: 1.2rem; margin-top: 1.5rem; }
.insight-box { background: #1A1F3A; border-left: 3px solid #00D9FF; padding: 1rem 1.25rem; margin-bottom: 0.75rem; font-size: 0.82rem; line-height: 1.8; color: #C8D0E7; }
.war-room-title { font-family: 'Bebas Neue', sans-serif; font-size: 3.5rem; letter-spacing: 0.1em; line-height: 1; margin-bottom: 0.2rem; }
.war-room-sub { font-size: 0.7rem; letter-spacing: 0.2em; text-transform: uppercase; color: #8B92A8; margin-bottom: 2rem; }
</style>
""", unsafe_allow_html=True)

PLOT_LAYOUT = dict(paper_bgcolor="#0A0A0A", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#FFFFFF", family="Poppins"), margin=dict(t=40, b=30, l=20, r=20), xaxis=dict(gridcolor="rgba(255,255,255,0.04)", showline=False), yaxis=dict(gridcolor="rgba(255,255,255,0.04)", showline=False))
COLORS = ["#00D9FF", "#1E90FF", "#FF6B35", "#E8173A", "#4CAF50", "#FFD700"]

with st.sidebar:
    st.markdown('<div style="font-family:Bebas Neue,sans-serif;font-size:1.8rem;letter-spacing:0.15em;color:#00D9FF;">⚡ boAt</div>', unsafe_allow_html=True)
    st.markdown('<div style="font-size:0.6rem;letter-spacing:0.2em;text-transform:uppercase;color:#8B92A8;margin-bottom:1.5rem;">WAR ROOM — INTELLIGENCE SYSTEM</div>', unsafe_allow_html=True)
    module = st.selectbox("NAVIGATE", ["🏠 COMMAND CENTER","👑 MEET YOUR TRIBE","🎯 WHICH CHANNEL WON?","💎 CUSTOMER WORTH","💬 WHAT ARE THEY SAYING?","💰 WHERE'S THE MONEY GOING?","🚀 WHAT'S NEXT?"])
    st.markdown('<div style="font-size:0.6rem;color:#3a4060;line-height:2;margin-top:1rem;">BRAND — boAt (Imagine Marketing)<br>REVENUE — ₹3,100 Cr FY25<br>CUSTOMERS — 15M boAtheads<br>ANALYST — Bharanidhar S</div>', unsafe_allow_html=True)

@st.cache_data
def load_all():
    return {"rfm": run_rfm_analysis(), "attr": run_attribution_analysis(), "clv": run_clv_analysis(), "sent": run_sentiment_analysis(), "mmm": run_mmm_analysis(), "fore": run_forecast_analysis()}

with st.spinner("⚡ Firing up the War Room..."):
    data = load_all()

if module == "🏠 COMMAND CENTER":
    st.markdown('<div class="war-room-title">⚡ boAt <span style="color:#00D9FF;">WAR ROOM</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="war-room-sub">Marketing Intelligence System — FY25/26 · Built by Bharanidhar S</div>', unsafe_allow_html=True)
    c1,c2,c3,c4,c5 = st.columns(5)
    with c1: st.metric("REVENUE FY25", "₹3,100 Cr", "+18% YoY")
    with c2: st.metric("MARKETING SPEND", "₹389 Cr", "12.68% of rev")
    with c3: st.metric("RETENTION RATE", f"{data['rfm']['retention_rate']}%", "⚠️ 70% lost")
    with c4: st.metric("NPS PROXY", f"{data['sent']['nps_proxy']}", "Out of 100")
    with c5: st.metric("AVG CLV 3YR", f"₹{data['clv']['avg_clv']:,.0f}", "Per boAthead")
    st.divider()
    col1,col2 = st.columns(2)
    with col1:
        st.markdown('<div class="section-tag">👑 TRIBE BREAKDOWN</div>', unsafe_allow_html=True)
        fig = px.pie(data["rfm"]["segment_summary"], names="rfm_segment", values="count", color_discrete_sequence=COLORS, hole=0.4)
        fig.update_layout(**PLOT_LAYOUT, height=320)
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.markdown('<div class="section-tag">🎯 CHANNEL ROAS</div>', unsafe_allow_html=True)
        attr = data["attr"]["last_touch"].sort_values("roas", ascending=True)
        fig = px.bar(attr, x="roas", y="channel", orientation="h", color="roas", color_continuous_scale=["#E8173A","#FF6B35","#00D9FF"], text="roas")
        fig.update_layout(**PLOT_LAYOUT, height=320, coloraxis_showscale=False)
        fig.update_traces(texttemplate="%{text:.0f}x", textposition="outside", textfont_color="white")
        st.plotly_chart(fig, use_container_width=True)
    st.divider()
    st.markdown('<div class="section-tag">⚡ INTELLIGENCE ALERTS</div>', unsafe_allow_html=True)
    col3,col4 = st.columns(2)
    with col3:
        st.markdown(f'<div class="insight-box" style="border-left-color:#E8173A;">🚨 <b>RETENTION CRISIS</b> — Only {data["rfm"]["retention_rate"]}% of boAtheads return. Fixing retention to 50% unlocks ₹135Cr additional revenue annually.</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="insight-box" style="border-left-color:#E8173A;">💸 <b>BUDGET BLEED</b> — Email delivers {data["attr"]["last_touch"][data["attr"]["last_touch"]["channel"]=="Email"]["roas"].values[0]:.0f}x ROAS but gets only 7% of budget.</div>', unsafe_allow_html=True)
        st.markdown('<div class="insight-box" style="border-left-color:#FF6B35;">⚠️ <b>PREMIUM DISSATISFACTION</b> — TWS Premium scores lowest sentiment. Highest margin category, most unhappy customers.</div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="insight-box" style="border-left-color:#4CAF50;">✅ <b>CLV OPPORTUNITY</b> — Retained boAtheads have ₹{data["clv"]["clv_gap"]:,.0f} higher 3-year CLV.</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="insight-box" style="border-left-color:#4CAF50;">📈 <b>INFLUENCER EDGE</b> — MMM model (R²={data["mmm"]["model_r2"]}) confirms Influencer delivers highest ROI. Optimal budget: 49%.</div>', unsafe_allow_html=True)
        st.markdown('<div class="insight-box" style="border-left-color:#00D9FF;">🛒 <b>QUICK COMMERCE RISING</b> — Q-Commerce projected to grow from 5% to 8% revenue mix.</div>', unsafe_allow_html=True)

elif module == "👑 MEET YOUR TRIBE":
    st.markdown('<div class="war-room-title">👑 MEET YOUR <span style="color:#00D9FF;">TRIBE</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="war-room-sub">RFM Customer Segmentation — Who are boAt''s boAtheads?</div>', unsafe_allow_html=True)
    rfm = data["rfm"]
    c1,c2,c3 = st.columns(3)
    with c1: st.metric("TOTAL BOATHEADS", f"{rfm['total_customers']:,}")
    with c2: st.metric("AVG ORDER VALUE", f"₹{rfm['avg_order_value']:,}")
    with c3: st.metric("RETENTION RATE", f"{rfm['retention_rate']}%")
    col1,col2 = st.columns(2)
    with col1:
        st.markdown('<div class="section-tag">SEGMENTS BY SIZE</div>', unsafe_allow_html=True)
        fig = px.bar(rfm["segment_summary"], x="rfm_segment", y="count", color="revenue_pct", color_continuous_scale=["#E8173A","#FF6B35","#00D9FF"], text="count")
        fig.update_layout(**PLOT_LAYOUT, height=340, coloraxis_showscale=False)
        fig.update_traces(textposition="outside", textfont_color="white")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.markdown('<div class="section-tag">REVENUE BY SEGMENT</div>', unsafe_allow_html=True)
        fig = px.pie(rfm["segment_summary"], names="rfm_segment", values="total_revenue", color_discrete_sequence=COLORS, hole=0.4)
        fig.update_layout(**PLOT_LAYOUT, height=340)
        st.plotly_chart(fig, use_container_width=True)
    col3,col4 = st.columns(2)
    with col3:
        st.markdown('<div class="section-tag">TOP CITIES BY SPEND</div>', unsafe_allow_html=True)
        fig = px.bar(rfm["city_summary"], x="city", y="avg_monetary", color="avg_monetary", color_continuous_scale=["#1E90FF","#00D9FF"], text="avg_monetary")
        fig.update_layout(**PLOT_LAYOUT, height=320, coloraxis_showscale=False)
        fig.update_traces(texttemplate="₹%{text:,.0f}", textposition="outside", textfont_color="white")
        st.plotly_chart(fig, use_container_width=True)
    with col4:
        st.markdown('<div class="section-tag">SPEND BY AGE GROUP</div>', unsafe_allow_html=True)
        fig = px.bar(rfm["age_summary"], x="age_group", y="avg_monetary", color="avg_frequency", color_continuous_scale=["#FF6B35","#00D9FF"], text="avg_monetary")
        fig.update_layout(**PLOT_LAYOUT, height=320, coloraxis_showscale=False)
        fig.update_traces(texttemplate="₹%{text:,.0f}", textposition="outside", textfont_color="white")
        st.plotly_chart(fig, use_container_width=True)
    st.dataframe(rfm["segment_summary"], use_container_width=True, hide_index=True)

elif module == "🎯 WHICH CHANNEL WON?":
    st.markdown('<div class="war-room-title">🎯 WHICH CHANNEL <span style="color:#00D9FF;">WON?</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="war-room-sub">Campaign Attribution — Where is the money actually working?</div>', unsafe_allow_html=True)
    attr = data["attr"]
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.metric("TOTAL SPEND", f"₹{attr['total_spend']/1e7:.1f}Cr")
    with c2: st.metric("OVERALL ROAS", f"{attr['overall_roas']}x")
    with c3: st.metric("🏆 BEST", attr["best_channel"])
    with c4: st.metric("💀 WORST", attr["worst_channel"])
    model_type = st.selectbox("ATTRIBUTION MODEL", ["Last Touch", "Time Decay", "Position Based"])
    plot_df = attr["last_touch"].rename(columns={"revenue_pct":"attributed_pct"}) if model_type=="Last Touch" else attr["time_decay"] if model_type=="Time Decay" else attr["position_based"]
    col1,col2 = st.columns(2)
    with col1:
        fig = px.pie(plot_df, names="channel", values="attributed_pct", color_discrete_sequence=COLORS, hole=0.4)
        fig.update_layout(**PLOT_LAYOUT, height=340)
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.bar(attr["last_touch"].sort_values("roas"), x="roas", y="channel", orientation="h", color="roas", color_continuous_scale=["#E8173A","#FF6B35","#00D9FF"], text="roas")
        fig.update_layout(**PLOT_LAYOUT, height=340, coloraxis_showscale=False)
        fig.update_traces(texttemplate="%{text:.0f}x", textposition="outside", textfont_color="white")
        st.plotly_chart(fig, use_container_width=True)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=attr["monthly"]["month"], y=attr["monthly"]["total_spend"], mode="lines+markers", name="Spend", line=dict(color="#E8173A", width=2)))
    fig.add_trace(go.Scatter(x=attr["monthly"]["month"], y=attr["monthly"]["total_revenue"], mode="lines+markers", name="Revenue", line=dict(color="#00D9FF", width=2)))
    fig.update_layout(**PLOT_LAYOUT, height=340)
    st.plotly_chart(fig, use_container_width=True)

elif module == "💎 CUSTOMER WORTH":
    st.markdown('<div class="war-room-title">💎 CUSTOMER <span style="color:#00D9FF;">WORTH</span></div>', unsafe_allow_html=True)
    clv = data["clv"]
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.metric("AVG CLV 3YR", f"₹{clv['avg_clv']:,.0f}")
    with c2: st.metric("RETAINED CLV", f"₹{clv['retained_clv']:,.0f}")
    with c3: st.metric("LOST CLV", f"₹{clv['lost_clv']:,.0f}")
    with c4: st.metric("CLV GAP", f"₹{clv['clv_gap']:,.0f}")
    col1,col2 = st.columns(2)
    with col1:
        fig = px.bar(clv["tier_summary"], x="clv_tier", y="count", color="avg_clv_3yr", color_continuous_scale=["#E8173A","#FF6B35","#00D9FF"], text="count")
        fig.update_layout(**PLOT_LAYOUT, height=340, coloraxis_showscale=False)
        fig.update_traces(textposition="outside", textfont_color="white")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.bar(clv["city_clv"], x="city", y="avg_clv_3yr", color="avg_clv_3yr", color_continuous_scale=["#1E90FF","#00D9FF"], text="avg_clv_3yr")
        fig.update_layout(**PLOT_LAYOUT, height=340, coloraxis_showscale=False)
        fig.update_traces(texttemplate="₹%{text:,.0f}", textposition="outside", textfont_color="white")
        st.plotly_chart(fig, use_container_width=True)
    col3,col4 = st.columns(2)
    with col3:
        fig = px.bar(clv["age_clv"], x="age_group", y="avg_clv_3yr", color="avg_clv_3yr", color_continuous_scale=["#FF6B35","#00D9FF"], text="avg_clv_3yr")
        fig.update_layout(**PLOT_LAYOUT, height=320, coloraxis_showscale=False)
        fig.update_traces(texttemplate="₹%{text:,.0f}", textposition="outside", textfont_color="white")
        st.plotly_chart(fig, use_container_width=True)
    with col4:
        fig = px.bar(clv["segment_clv"], x="segment", y="avg_clv_3yr", color="avg_clv_3yr", color_continuous_scale=["#E8173A","#00D9FF"], text="avg_clv_3yr")
        fig.update_layout(**PLOT_LAYOUT, height=320, coloraxis_showscale=False)
        fig.update_traces(texttemplate="₹%{text:,.0f}", textposition="outside", textfont_color="white")
        st.plotly_chart(fig, use_container_width=True)

elif module == "💬 WHAT ARE THEY SAYING?":
    st.markdown('<div class="war-room-title">💬 WHAT ARE THEY <span style="color:#00D9FF;">SAYING?</span></div>', unsafe_allow_html=True)
    sent = data["sent"]
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.metric("TOTAL REVIEWS", sent["total_reviews"])
    with c2: st.metric("AVG RATING", f"{sent['avg_rating']}/5 ⭐")
    with c3: st.metric("NPS PROXY", sent["nps_proxy"])
    with c4: st.metric("ACCURACY", f"{sent['accuracy']}%")
    col1,col2 = st.columns(2)
    with col1:
        fig = px.pie(sent["sentiment_counts"], names="sentiment", values="count", color_discrete_map={"positive":"#00D9FF","negative":"#E8173A","neutral":"#FF6B35"}, hole=0.4)
        fig.update_layout(**PLOT_LAYOUT, height=340)
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.bar(sent["category_sentiment"].sort_values("sentiment_score"), x="sentiment_score", y="category", orientation="h", color="sentiment_score", color_continuous_scale=["#E8173A","#FF6B35","#00D9FF"], text="sentiment_score")
        fig.update_layout(**PLOT_LAYOUT, height=340, coloraxis_showscale=False)
        fig.update_traces(textposition="outside", textfont_color="white")
        st.plotly_chart(fig, use_container_width=True)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=sent["monthly_sentiment"]["month"], y=sent["monthly_sentiment"]["avg_compound"], mode="lines+markers", line=dict(color="#00D9FF", width=2), fill="tozeroy", fillcolor="rgba(0,217,255,0.05)"))
    fig.add_hline(y=0, line_dash="dash", line_color="#E8173A", annotation_text="NEUTRAL LINE")
    fig.update_layout(**PLOT_LAYOUT, height=320)
    st.plotly_chart(fig, use_container_width=True)
    col3,col4 = st.columns(2)
    with col3:
        st.markdown('<div class="section-tag">🔥 CRUSHING IT</div>', unsafe_allow_html=True)
        for _,row in sent["top_positive"].iterrows():
            st.markdown(f'<div class="insight-box" style="border-left-color:#4CAF50;"><b style="color:#4CAF50">{row["product"]}</b> · {row["review_text"]}</div>', unsafe_allow_html=True)
    with col4:
        st.markdown('<div class="section-tag">🚨 SAVE THEM NOW</div>', unsafe_allow_html=True)
        for _,row in sent["top_negative"].iterrows():
            st.markdown(f'<div class="insight-box" style="border-left-color:#E8173A;"><b style="color:#E8173A">{row["product"]}</b> · {row["review_text"]}</div>', unsafe_allow_html=True)

elif module == "💰 WHERE'S THE MONEY GOING?":
    st.markdown('<div class="war-room-title">💰 WHERE''S THE <span style="color:#00D9FF;">MONEY GOING?</span></div>', unsafe_allow_html=True)
    mmm = data["mmm"]
    c1,c2 = st.columns(2)
    with c1: st.metric("MODEL R²", mmm["model_r2"])
    with c2: st.metric("MONTHLY BUDGET", f"₹{mmm['total_monthly_budget']/1e7:.1f}Cr")
    col1,col2 = st.columns(2)
    with col1:
        fig = px.bar(mmm["coefs"].sort_values("roi_contribution"), x="roi_contribution", y="channel", orientation="h", color="roi_contribution", color_continuous_scale=["#E8173A","#FF6B35","#00D9FF"], text="roi_contribution")
        fig.update_layout(**PLOT_LAYOUT, height=350, coloraxis_showscale=False)
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", textfont_color="white")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        alloc = mmm["allocation_df"]
        fig = go.Figure()
        fig.add_trace(go.Bar(name="CURRENT %", x=alloc["channel"], y=alloc["current_pct"], marker_color="#8B92A8"))
        fig.add_trace(go.Bar(name="OPTIMAL %", x=alloc["channel"], y=alloc["optimal_pct"], marker_color="#00D9FF"))
        fig.update_layout(**PLOT_LAYOUT, barmode="group", height=350)
        st.plotly_chart(fig, use_container_width=True)
    fig = px.bar(mmm["scenarios_df"], x="scenario", y="predicted_revenue", color="predicted_roas", color_continuous_scale=["#E8173A","#FF6B35","#00D9FF"], text="predicted_roas")
    fig.update_layout(**PLOT_LAYOUT, height=320, coloraxis_showscale=False)
    fig.update_traces(texttemplate="%{text:.1f}x ROAS", textposition="outside", textfont_color="white")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(mmm["allocation_df"], use_container_width=True, hide_index=True)

elif module == "🚀 WHAT'S NEXT?":
    st.markdown('<div class="war-room-title">🚀 WHAT''S <span style="color:#00D9FF;">NEXT?</span></div>', unsafe_allow_html=True)
    fore = data["fore"]
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.metric("AVG MONTHLY GROWTH", f"{fore['avg_monthly_growth']}%")
    with c2: st.metric("FESTIVE LIFT", f"{fore['festive_lift']}x")
    with c3: st.metric("QoQ GROWTH", f"{fore['qoq_growth']}%")
    with c4: st.metric("6M FORECAST", f"₹{fore['total_forecast_6m']/1e9:.1f}B")
    hist = fore["historical_df"]
    fcast = fore["forecast_df"]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=hist["month"], y=hist["revenue"], mode="lines+markers", name="HISTORICAL", line=dict(color="#00D9FF", width=2)))
    fig.add_trace(go.Scatter(x=fcast["month"], y=fcast["predicted_revenue"], mode="lines+markers", name="FORECAST", line=dict(color="#FFD700", width=2, dash="dash")))
    fig.add_trace(go.Scatter(x=list(fcast["month"])+list(fcast["month"])[::-1], y=list(fcast["upper_bound"])+list(fcast["lower_bound"])[::-1], fill="toself", fillcolor="rgba(255,215,0,0.07)", line=dict(color="rgba(255,255,255,0)"), name="CONFIDENCE BAND"))
    fig.update_layout(**PLOT_LAYOUT, height=400)
    st.plotly_chart(fig, use_container_width=True)
    col1,col2 = st.columns(2)
    with col1:
        fig = px.bar(fore["retention_df"], x="retention_rate", y="estimated_revenue_impact", color="estimated_revenue_impact", color_continuous_scale=["#E8173A","#FF6B35","#4CAF50"], text="estimated_revenue_impact")
        fig.update_layout(**PLOT_LAYOUT, height=320, coloraxis_showscale=False)
        fig.update_traces(texttemplate="₹%{text:,.0f}", textposition="outside", textfont_color="white")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.bar(fore["channel_contribution"], x="channel", y=["current_pct","projected_pct"], barmode="group", color_discrete_sequence=["#8B92A8","#00D9FF"])
        fig.update_layout(**PLOT_LAYOUT, height=320)
        st.plotly_chart(fig, use_container_width=True)
    st.dataframe(fore["forecast_df"], use_container_width=True, hide_index=True)

st.markdown('<div style="font-size:0.6rem;color:#3a4060;letter-spacing:0.1em;text-transform:uppercase;text-align:center;margin-top:3rem;padding-top:1.5rem;border-top:1px solid rgba(0,217,255,0.05);">⚡ boAt War Room · Marketing Intelligence System 2026 · Built by Bharanidhar S</div>', unsafe_allow_html=True)

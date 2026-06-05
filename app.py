"""
app.py — Main Streamlit Dashboard Application
CO2 Mauna Loa Observatory — Atmospheric CO₂ Analysis Dashboard
EDA Course Project | Instructor: Ali Hassan Sherazi
"""

import streamlit as st
import pandas as pd
import numpy as np

from filters import load_data, apply_filters, get_kpis
import charts

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CO₂ Dashboard | Mauna Loa",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Inter:wght@300;400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #0D1B2A;
    color: #E0F2FE;
}
.main { background-color: #0D1B2A; }
.block-container { padding-top: 1.5rem; }

h1, h2, h3 { font-family: 'Space Mono', monospace; color: #00B4D8; }

/* KPI Cards */
.kpi-card {
    background: linear-gradient(135deg, #1B2A3B 0%, #0D1B2A 100%);
    border: 1px solid #263D52;
    border-radius: 10px;
    padding: 16px 20px;
    text-align: center;
    box-shadow: 0 4px 15px rgba(0,180,216,0.1);
}
.kpi-label { font-size: 11px; color: #90E0EF; text-transform: uppercase; letter-spacing: 1px; }
.kpi-value { font-size: 26px; font-family: 'Space Mono', monospace; color: #00B4D8; font-weight: 700; }
.kpi-sub   { font-size: 11px; color: #ADE8F4; }

/* Section headers */
.section-header {
    background: linear-gradient(90deg, #0077B6, transparent);
    padding: 6px 14px;
    border-radius: 4px;
    font-family: 'Space Mono', monospace;
    color: #E0F2FE;
    font-size: 13px;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin: 20px 0 10px 0;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #111D2B;
    border-right: 1px solid #263D52;
}
[data-testid="stSidebar"] label { color: #90E0EF !important; font-size: 12px; }
</style>
""", unsafe_allow_html=True)

# ── Load data ─────────────────────────────────────────────────────────────────
@st.cache_data
def get_data():
    return load_data("data/co2-mm-mlo.csv")

df_full = get_data()

# ── Sidebar filters ────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🌍 CO₂ Dashboard")
    st.markdown("*Mauna Loa Observatory*")
    st.divider()

    st.markdown("### 🔍 Filters")

    # 1. Date / Year range
    yr_min, yr_max = int(df_full["Year"].min()), int(df_full["Year"].max())
    year_range = st.slider("📅 Year Range", yr_min, yr_max, (yr_min, yr_max))

    # 2. Season multi-select
    all_seasons = ["Winter", "Spring", "Summer", "Autumn"]
    seasons = st.multiselect("🌦 Season", all_seasons, default=all_seasons)

    # 3. Month multi-select
    month_names = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",
                   7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}
    selected_month_names = st.multiselect("📆 Month", list(month_names.values()), default=list(month_names.values()))
    selected_months = [k for k,v in month_names.items() if v in selected_month_names]

    # 4. CO2 numerical range slider
    co2_min = float(df_full["Interpolated"].dropna().min())
    co2_max = float(df_full["Interpolated"].dropna().max())
    co2_range = st.slider("💨 CO₂ Range (ppm)", co2_min, co2_max, (co2_min, co2_max), step=0.5)

    # 5. Search / text filter
    search_year = st.text_input("🔎 Search by Year (e.g. 2020)", "")

    # 6. Reset button
    if st.button("🔄 Reset All Filters"):
        st.rerun()

    st.divider()
    st.markdown(f"<small style='color:#4A90A4'>Dataset: co2-mm-mlo.csv<br>{yr_min} – {yr_max} | {len(df_full)} records</small>", unsafe_allow_html=True)

# ── Apply filters ──────────────────────────────────────────────────────────────
df = apply_filters(df_full, year_range, seasons if seasons else all_seasons,
                   selected_months if selected_months else list(month_names.keys()),
                   co2_range, search_year)

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("# 🌍 Atmospheric CO₂ Analysis Dashboard")
st.markdown("<p style='color:#90E0EF;font-size:13px'>Keeling Curve Data | Mauna Loa Observatory, Hawaii | NOAA / Scripps Institution of Oceanography</p>", unsafe_allow_html=True)

if df.empty:
    st.warning("No data matches current filters. Please adjust your selections.")
    st.stop()

# ── KPI Cards ──────────────────────────────────────────────────────────────────
kpis = get_kpis(df)
k1, k2, k3, k4, k5, k6 = st.columns(6)

def kpi_card(label, value, sub=""):
    return f"""<div class='kpi-card'>
        <div class='kpi-label'>{label}</div>
        <div class='kpi-value'>{value}</div>
        <div class='kpi-sub'>{sub}</div>
    </div>"""

k1.markdown(kpi_card("Total Records", kpis["total_records"], "monthly readings"), unsafe_allow_html=True)
k2.markdown(kpi_card("Latest CO₂", f"{kpis['latest_co2']}", "ppm"), unsafe_allow_html=True)
k3.markdown(kpi_card("Highest CO₂", f"{kpis['max_co2']}", "ppm recorded"), unsafe_allow_html=True)
k4.markdown(kpi_card("Lowest CO₂", f"{kpis['min_co2']}", "ppm recorded"), unsafe_allow_html=True)
k5.markdown(kpi_card("Mean CO₂", f"{kpis['avg_co2']}", "ppm avg"), unsafe_allow_html=True)
k6.markdown(kpi_card("Year Span", kpis["year_span"], f"{kpis['total_records']} pts"), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Section 1: Trend Charts ────────────────────────────────────────────────────
st.markdown("<div class='section-header'>📈 Section 1 — CO₂ Trend Over Time</div>", unsafe_allow_html=True)
st.pyplot(charts.line_chart(df))
st.pyplot(charts.area_chart(df))

# ── Section 2: Distribution Charts ────────────────────────────────────────────
st.markdown("<div class='section-header'>📊 Section 2 — Distribution & Spread</div>", unsafe_allow_html=True)
c1, c2 = st.columns(2)
with c1:
    st.pyplot(charts.histogram(df))
with c2:
    st.pyplot(charts.box_plot(df))

c3, c4 = st.columns(2)
with c3:
    st.pyplot(charts.violin_plot(df))
with c4:
    st.pyplot(charts.pie_chart(df))

# ── Section 3: Categorical & Aggregate ────────────────────────────────────────
st.markdown("<div class='section-header'>📦 Section 3 — Aggregate & Categorical</div>", unsafe_allow_html=True)
c5, c6 = st.columns(2)
with c5:
    st.pyplot(charts.bar_chart(df))
with c6:
    st.pyplot(charts.count_plot(df))

# ── Section 4: Correlation & Multi-var ────────────────────────────────────────
st.markdown("<div class='section-header'>🔗 Section 4 — Relationships & Correlation</div>", unsafe_allow_html=True)
st.pyplot(charts.scatter_plot(df))
st.pyplot(charts.heatmap(df))

# ── Section 5: Bonus ──────────────────────────────────────────────────────────
st.markdown("<div class='section-header'>🎯 Bonus — Year-over-Year Change</div>", unsafe_allow_html=True)
st.pyplot(charts.yoy_chart(df))

# ── Footer ─────────────────────────────────────────────────────────────────────
st.divider()
st.markdown("""
<p style='text-align:center;color:#4A90A4;font-size:11px'>
CO₂ Dashboard | EDA Project | Instructor: Ali Hassan Sherazi | Dataset: co2-mm-mlo.csv (NOAA Mauna Loa)
</p>""", unsafe_allow_html=True)

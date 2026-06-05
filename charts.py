"""
charts.py — All chart/visualization functions (Matplotlib + Seaborn)
CO2 Mauna Loa Dashboard Project
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import pandas as pd
import numpy as np

# ── Consistent theme ──────────────────────────────────────────────────────────
PALETTE = ["#0077B6","#00B4D8","#48CAE4","#90E0EF","#ADE8F4","#CAF0F8"]
BG      = "#0D1B2A"
PANEL   = "#1B2A3B"
TEXT    = "#E0F2FE"
ACCENT  = "#00B4D8"
RED     = "#EF476F"
GREEN   = "#06D6A0"
ORANGE  = "#FFD166"

def _style(fig, ax_list=None):
    fig.patch.set_facecolor(BG)
    axes = ax_list if ax_list else fig.get_axes()
    for ax in axes:
        ax.set_facecolor(PANEL)
        ax.tick_params(colors=TEXT, labelsize=8)
        ax.xaxis.label.set_color(TEXT)
        ax.yaxis.label.set_color(TEXT)
        if ax.get_title(): ax.title.set_color(TEXT)
        for spine in ax.spines.values():
            spine.set_edgecolor("#263D52")

def _fig(w=9, h=4):
    return plt.subplots(figsize=(w, h))


# 1. Line Chart — CO2 trend over time
def line_chart(df):
    fig, ax = _fig(10, 4)
    ax.plot(df["Date"], df["Interpolated"], color=ACCENT, lw=1.2, label="CO₂ (ppm)")
    ax.plot(df["Date"], df["Trend"], color=ORANGE, lw=1.5, linestyle="--", label="Long-term Trend")
    ax.set_title("Atmospheric CO₂ Over Time — Mauna Loa Observatory", color=TEXT, fontsize=11, pad=10)
    ax.set_xlabel("Year"); ax.set_ylabel("CO₂ (ppm)")
    ax.legend(facecolor=PANEL, labelcolor=TEXT, fontsize=8)
    ax.fill_between(df["Date"], df["Interpolated"], df["Interpolated"].min(), alpha=0.1, color=ACCENT)
    _style(fig); fig.tight_layout(); return fig


# 2. Area Chart — cumulative CO2 over decades
def area_chart(df):
    fig, ax = _fig(10, 4)
    ax.fill_between(df["Date"], df["Interpolated"], alpha=0.5, color=ACCENT, label="CO₂ ppm")
    ax.plot(df["Date"], df["Interpolated"], color=ACCENT, lw=0.8)
    ax.set_title("Area Chart: CO₂ Accumulation Over Time", color=TEXT, fontsize=11, pad=10)
    ax.set_xlabel("Year"); ax.set_ylabel("CO₂ (ppm)")
    _style(fig); fig.tight_layout(); return fig


# 3. Bar Chart — average CO2 per decade
def bar_chart(df):
    grouped = df.groupby("Decade")["Interpolated"].mean().reset_index()
    fig, ax = _fig(8, 4)
    bars = ax.bar(grouped["Decade"].astype(str), grouped["Interpolated"],
                  color=PALETTE[:len(grouped)], edgecolor=BG, linewidth=0.5)
    ax.bar_label(bars, fmt="%.1f", color=TEXT, fontsize=7, padding=2)
    ax.set_title("Average CO₂ per Decade", color=TEXT, fontsize=11, pad=10)
    ax.set_xlabel("Decade"); ax.set_ylabel("Avg CO₂ (ppm)")
    _style(fig); fig.tight_layout(); return fig


# 4. Histogram — distribution of CO2 readings
def histogram(df):
    fig, ax = _fig(8, 4)
    ax.hist(df["Interpolated"].dropna(), bins=40, color=ACCENT, edgecolor=BG, alpha=0.85)
    ax.axvline(df["Interpolated"].mean(), color=ORANGE, lw=1.5, linestyle="--", label=f'Mean: {df["Interpolated"].mean():.1f}')
    ax.set_title("Frequency Distribution of CO₂ Readings", color=TEXT, fontsize=11, pad=10)
    ax.set_xlabel("CO₂ (ppm)"); ax.set_ylabel("Count")
    ax.legend(facecolor=PANEL, labelcolor=TEXT, fontsize=8)
    _style(fig); fig.tight_layout(); return fig


# 5. Scatter Plot — Average vs Trend
def scatter_plot(df):
    fig, ax = _fig(8, 4)
    sc = ax.scatter(df["Interpolated"], df["Trend"], c=df["Year"],
                    cmap="cool", alpha=0.6, s=10, edgecolors="none")
    cb = fig.colorbar(sc, ax=ax)
    cb.ax.tick_params(colors=TEXT, labelsize=7)
    cb.set_label("Year", color=TEXT, fontsize=8)
    ax.set_title("Scatter: Interpolated CO₂ vs Long-term Trend", color=TEXT, fontsize=11, pad=10)
    ax.set_xlabel("Interpolated CO₂ (ppm)"); ax.set_ylabel("Trend CO₂ (ppm)")
    _style(fig); fig.tight_layout(); return fig


# 6. Box Plot — CO2 distribution by season
def box_plot(df):
    fig, ax = _fig(8, 4)
    order = ["Winter","Spring","Summer","Autumn"]
    order = [s for s in order if s in df["Season"].unique()]
    sns.boxplot(data=df, x="Season", y="Interpolated", hue="Season", order=order, legend=False,
                palette={"Winter":"#90E0EF","Spring":"#06D6A0","Summer":"#FFD166","Autumn":"#EF476F"},
                ax=ax, linewidth=0.8, fliersize=2)
    ax.set_title("Box Plot: CO₂ Distribution by Season", color=TEXT, fontsize=11, pad=10)
    ax.set_xlabel("Season"); ax.set_ylabel("CO₂ (ppm)")
    _style(fig); fig.tight_layout(); return fig


# 7. Heatmap — monthly average CO2 by year (pivot)
def heatmap(df):
    pivot = df.pivot_table(index="Month_Name", columns="Year", values="Interpolated", aggfunc="mean")
    month_order = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    pivot = pivot.reindex([m for m in month_order if m in pivot.index])
    # Sample every 5 years for readability
    cols = [c for i,c in enumerate(sorted(pivot.columns)) if i % 5 == 0]
    pivot = pivot[cols]
    fig, ax = _fig(12, 5)
    sns.heatmap(pivot, ax=ax, cmap="YlOrRd", linewidths=0.3, linecolor="#0D1B2A",
                cbar_kws={"shrink":0.7})
    ax.set_title("Heatmap: Monthly Average CO₂ by Year (every 5th year)", color=TEXT, fontsize=11, pad=10)
    ax.set_xlabel("Year"); ax.set_ylabel("Month")
    ax.tick_params(colors=TEXT, labelsize=7)
    cb = ax.collections[0].colorbar
    cb.ax.tick_params(colors=TEXT, labelsize=7)
    _style(fig); fig.tight_layout(); return fig


# 8. Pie Chart — proportion of readings per season
def pie_chart(df):
    counts = df["Season"].value_counts()
    colors = [{"Winter":"#90E0EF","Spring":"#06D6A0","Summer":"#FFD166","Autumn":"#EF476F"}.get(s, ACCENT) for s in counts.index]
    fig, ax = _fig(6, 4)
    wedges, texts, autotexts = ax.pie(counts, labels=counts.index, autopct="%1.1f%%",
                                      colors=colors, startangle=90,
                                      wedgeprops=dict(edgecolor=BG, linewidth=1.5))
    for t in texts+autotexts: t.set_color(TEXT); t.set_fontsize(8)
    ax.set_title("Seasonal Distribution of CO₂ Records", color=TEXT, fontsize=11, pad=10)
    _style(fig); fig.tight_layout(); return fig


# 9. Count Plot — records per decade
def count_plot(df):
    fig, ax = _fig(8, 4)
    order = sorted(df["Decade"].unique())
    sns.countplot(data=df, x="Decade", hue="Decade", order=order, palette="cool", legend=False, ax=ax, edgecolor=BG, linewidth=0.5)
    ax.set_title("Count Plot: Number of Monthly Records per Decade", color=TEXT, fontsize=11, pad=10)
    ax.set_xlabel("Decade"); ax.set_ylabel("Record Count")
    for p in ax.patches:
        ax.annotate(f"{int(p.get_height())}", (p.get_x()+p.get_width()/2, p.get_height()),
                    ha="center", va="bottom", color=TEXT, fontsize=7)
    _style(fig); fig.tight_layout(); return fig


# 10. Violin Plot — CO2 distribution by decade
def violin_plot(df):
    fig, ax = _fig(10, 5)
    decades = sorted(df["Decade"].unique())
    palette = sns.color_palette("cool", len(decades))
    sns.violinplot(data=df, x="Decade", y="Interpolated", hue="Decade", order=decades, legend=False,
                   palette=palette, ax=ax, linewidth=0.8, inner="quartile")
    ax.set_title("Violin Plot: CO₂ Distribution per Decade", color=TEXT, fontsize=11, pad=10)
    ax.set_xlabel("Decade"); ax.set_ylabel("CO₂ (ppm)")
    _style(fig); fig.tight_layout(); return fig


# BONUS — YoY Change Line Chart
def yoy_chart(df):
    ydf = df.dropna(subset=["YoY_Change"])
    fig, ax = _fig(10, 3)
    ax.bar(ydf["Date"], ydf["YoY_Change"],
           color=[GREEN if v >= 0 else RED for v in ydf["YoY_Change"]], width=20, alpha=0.8)
    ax.axhline(0, color=TEXT, lw=0.5)
    ax.set_title("Year-over-Year CO₂ Change (12-month diff on Trend)", color=TEXT, fontsize=11, pad=10)
    ax.set_xlabel("Year"); ax.set_ylabel("Δ CO₂ (ppm)")
    _style(fig); fig.tight_layout(); return fig

import pandas as pd
import numpy as np


def load_data(filepath="data/co2-mm-mlo.csv"):
    # The CSV has 7 columns but only 6 headers — first col is unnamed date index
    df = pd.read_csv(filepath, index_col=0)
    # Index = date strings like "1958-03", columns are shifted
    # Actual columns: Decimal_Date, Average, Interpolated, Trend, Number_of_Days
    # But header row says: Date, Decimal Date, Average, Interpolated, Trend, Number of Days
    # So "Date" column is actually Decimal_Date, etc.
    df.index.name = None
    df.columns = ["Decimal_Date","Average","Interpolated","Trend","Number_of_Days","Extra"]
    df["Date_Str"] = df.index
    df["Date"] = pd.to_datetime(df["Date_Str"].astype(str), format="%Y-%m")
    df = df.drop(columns=["Date_Str","Extra"])

    df["Year"] = df["Date"].dt.year
    df["Month"] = df["Date"].dt.month
    df["Month_Name"] = df["Date"].dt.strftime("%b")
    df["Decade"] = (df["Year"] // 10) * 10

    for col in ["Decimal_Date","Average","Interpolated","Trend","Number_of_Days"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df.loc[df[col] < 0, col] = np.nan

    season_map = {12:"Winter",1:"Winter",2:"Winter",
                  3:"Spring",4:"Spring",5:"Spring",
                  6:"Summer",7:"Summer",8:"Summer",
                  9:"Autumn",10:"Autumn",11:"Autumn"}
    df["Season"] = df["Month"].map(season_map)
    df = df.sort_values("Date").reset_index(drop=True)
    df["YoY_Change"] = df["Trend"].diff(12)
    return df


def apply_filters(df, year_range, seasons, months, co2_range, search_year):
    f = df.copy()
    f = f[(f["Year"] >= year_range[0]) & (f["Year"] <= year_range[1])]
    if seasons: f = f[f["Season"].isin(seasons)]
    if months:  f = f[f["Month"].isin(months)]
    co2_col = f["Interpolated"].fillna(f["Interpolated"].median())
    f = f[(co2_col >= co2_range[0]) & (co2_col <= co2_range[1])]
    if search_year.strip():
        try: f = f[f["Year"] == int(search_year.strip())]
        except ValueError: pass
    return f


def get_kpis(df):
    if df.empty:
        return dict(total_records=0,latest_co2="—",max_co2="—",min_co2="—",avg_co2="—",avg_trend="—",year_span="—")
    interp = df["Interpolated"].dropna()
    return {
        "total_records": len(df),
        "latest_co2": round(interp.iloc[-1], 2),
        "max_co2": round(interp.max(), 2),
        "min_co2": round(interp.min(), 2),
        "avg_co2": round(interp.mean(), 2),
        "avg_trend": round(df["Trend"].dropna().mean(), 2),
        "year_span": f"{int(df['Year'].min())} – {int(df['Year'].max())}",
    }

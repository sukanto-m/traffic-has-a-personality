"""
Multi-city 2025 “poster” (Altair) — with bolder contrast + a tiny chuckle at hero_abs 😄

What you get:
1) HERO: City × Hour difference heatmap
   diff = city_hour_mean − all_cities_hour_mean   (shared baseline across cities)

2) SEASONALITY: Month × Hour difference heatmaps, faceted by city
   diff = city_month_hour_mean − city_hour_mean   (each city vs its own typical hour baseline)

Contrast upgrades:
- Uses percentile-based symmetric domains with separate scaling per panel (default)
- Adds subtle white strokes so cells read clearly
- Switches diverging palette to "blueorange" (often punchier than redblue)

Requires:
  pip install pandas altair
Optional for PNG export:
  pip install vl-convert-python

Run:
  python india_traffic_multi.py

Outputs:
  traffic_multicity_2025.html
  traffic_multicity_2025.png
"""

import pandas as pd
import altair as alt

# ----------------------------
# Files
# ----------------------------
FILES = [
    ("Kolkata", "kolkata_traffic_extracted.csv"),
    ("Mumbai", "mumbai_traffic_extracted.csv"),
    ("New Delhi", "new-delhi_traffic_extracted.csv"),
]

# ----------------------------
# Metric
# ----------------------------
# Must exist in all files:
#   "TrafficIndexLive"
#   "JamsDelay"
#   "JamsLengthInKms"
#   "TravelTimeLivePer10KmsMins"
METRIC = "TrafficIndexLive"

# ----------------------------
# Output
# ----------------------------
OUT_HTML = "traffic_multicity_2025.html"
OUT_PNG = "traffic_multicity_2025.png"
SCALE_FACTOR = 2

# ----------------------------
# Contrast controls
# ----------------------------
Q_HERO = 0.90        # bolder: 0.90 / calmer: 0.95
Q_SEASONAL = 0.95    # seasonal can stay slightly more faithful
USE_SHARED_DOMAIN = False  # True = same scale everywhere; False = best readability

# Diverging palette for differences
DIFF_SCHEME = "blueorange"  # punchy; alternatives: "redblue", "purplegreen"

# Visual polish
CELL_STROKE = "white"
CELL_STROKE_WIDTH = 0.6
CORNER_RADIUS = 4


def load_city(city: str, path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    if "LocalDateTime" not in df.columns:
        raise ValueError(f"[{city}] Missing column: LocalDateTime")
    if METRIC not in df.columns:
        raise ValueError(f"[{city}] Missing metric '{METRIC}'. Available: {list(df.columns)}")

    df["LocalDateTime"] = pd.to_datetime(df["LocalDateTime"], errors="coerce")
    df[METRIC] = pd.to_numeric(df[METRIC], errors="coerce")
    df = df.dropna(subset=["LocalDateTime", METRIC]).copy()

    # Keep only 2025
    df = df[df["LocalDateTime"].dt.year == 2025].copy()
    if df.empty:
        raise ValueError(f"[{city}] No 2025 rows found after filtering.")

    # Features
    month_order = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    df["city"] = city
    df["hour"] = df["LocalDateTime"].dt.hour
    df["month"] = pd.Categorical(
        df["LocalDateTime"].dt.strftime("%b"),
        categories=month_order,
        ordered=True,
    )
    return df


def robust_abs_domain(series: pd.Series, q: float = 0.95) -> float:
    """Symmetric domain half-width based on abs(series) percentile."""
    val = float(series.abs().quantile(q))
    if val == 0:
        val = float(series.abs().max()) or 1.0
    return val


def main() -> None:
    # ----------------------------
    # Load + combine
    # ----------------------------
    parts = [load_city(city, path) for city, path in FILES]
    all_df = pd.concat(parts, ignore_index=True)

    city_order = [c for c, _ in FILES]
    month_order = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

    # ----------------------------
    # Aggregations
    # ----------------------------
    # City-hour mean
    city_hour = (
        all_df.groupby(["city", "hour"], as_index=False)
        .agg(city_hour_mean=(METRIC, "mean"))
    )

    # All-cities hour baseline
    hour_base_all = (
        all_df.groupby("hour", as_index=False)
        .agg(all_cities_hour_mean=(METRIC, "mean"))
    )

    # HERO diffs
    hero = city_hour.merge(hour_base_all, on="hour", how="left")
    hero["diff"] = hero["city_hour_mean"] - hero["all_cities_hour_mean"]

    # Seasonal diffs (city-month-hour vs city-hour baseline)
    city_month_hour = (
        all_df.groupby(["city", "month", "hour"], as_index=False, observed=True)
        .agg(city_month_hour_mean=(METRIC, "mean"))
    )
    seasonal = city_month_hour.merge(city_hour, on=["city", "hour"], how="left")
    seasonal["diff"] = seasonal["city_month_hour_mean"] - seasonal["city_hour_mean"]

    # ----------------------------
    # Contrast scaling
    # ----------------------------
    hero_abs = robust_abs_domain(hero["diff"], q=Q_HERO)
    seasonal_abs = robust_abs_domain(seasonal["diff"], q=Q_SEASONAL)

    if USE_SHARED_DOMAIN:
        shared = max(hero_abs, seasonal_abs)
        hero_domain = [-shared, shared]
        seasonal_domain = hero_domain
    else:
        hero_domain = [-hero_abs, hero_abs]
        seasonal_domain = [-seasonal_abs, seasonal_abs]

    # Tiny chuckle, as requested:
    print(f"hero_abs = {hero_abs:.3f}  (hero_abs sounds like an action hero: "
          f"'I fight congestion at dawn.' 🦸‍♂️)")

    # ----------------------------
    # Altair charts
    # ----------------------------
    alt.theme.enable("none")

    W = 980
    facet_w = 310
    facet_h = 280

    poster_title = {
        "text": "Traffic has a personality — Kolkata vs Mumbai vs New Delhi (2025)",
        "subtitle": [
            f"Metric: {METRIC}",
            "Top: hour-of-day DNA (difference vs 3-city hourly baseline).",
            "Bottom: seasonality (Month × Hour difference vs each city’s typical hour baseline).",
            f"Scaling: HERO q={Q_HERO}, SEASONAL q={Q_SEASONAL}, shared={USE_SHARED_DOMAIN}",
        ],
        "anchor": "start",
        "fontSize": 20,
        "subtitleFontSize": 12,
    }

    # Panel 1: HERO heatmap
    hero_chart = (
        alt.Chart(hero)
        .mark_rect(
            cornerRadius=CORNER_RADIUS,
            stroke=CELL_STROKE,
            strokeWidth=CELL_STROKE_WIDTH,
        )
        .encode(
            x=alt.X("hour:O", title=None, axis=alt.Axis(values=list(range(0, 24)), labelAngle=0)),
            y=alt.Y("city:N", title=None, sort=city_order),
            color=alt.Color(
                "diff:Q",
                title="Δ vs 3-city hourly baseline",
                scale=alt.Scale(domain=hero_domain, scheme=DIFF_SCHEME),
            ),
            tooltip=[
                alt.Tooltip("city:N", title="City"),
                alt.Tooltip("hour:Q", title="Hour"),
                alt.Tooltip("city_hour_mean:Q", title="City hour mean", format=".2f"),
                alt.Tooltip("all_cities_hour_mean:Q", title="3-city hour mean", format=".2f"),
                alt.Tooltip("diff:Q", title="Δ", format="+.2f"),
            ],
        )
        .properties(width=W, height=220, title="Hour-of-day DNA (City × Hour)")
    )

    # Panel 2: SEASONALITY heatmaps (faceted by city)
    seasonal_chart = (
        alt.Chart(seasonal)
        .mark_rect(
            cornerRadius=3,
            stroke=CELL_STROKE,
            strokeWidth=0.5,
        )
        .encode(
            x=alt.X("hour:O", title=None, axis=alt.Axis(values=list(range(0, 24)), labelAngle=0)),
            y=alt.Y("month:N", title=None, sort=month_order),
            color=alt.Color(
                "diff:Q",
                title="Δ vs city’s typical hour",
                scale=alt.Scale(domain=seasonal_domain, scheme=DIFF_SCHEME),
            ),
            tooltip=[
                alt.Tooltip("city:N", title="City"),
                alt.Tooltip("month:N", title="Month"),
                alt.Tooltip("hour:Q", title="Hour"),
                alt.Tooltip("city_month_hour_mean:Q", title="Month-hour mean", format=".2f"),
                alt.Tooltip("city_hour_mean:Q", title="City hour mean", format=".2f"),
                alt.Tooltip("diff:Q", title="Δ", format="+.2f"),
            ],
        )
        .properties(width=facet_w, height=facet_h)
        .facet(
            facet=alt.Facet("city:N", sort=city_order, title=None),
            columns=3,
        )
        .properties(title="Seasonal shift (Month × Hour) — each city compared to its own hour baseline")
    )

    poster = (
        alt.vconcat(hero_chart, seasonal_chart, spacing=18)
        .properties(title=poster_title)
        .configure_view(stroke=None)
        .configure_axis(grid=False, tickSize=0, domain=False, labelFontSize=11)
        .configure_header(labelFontSize=13, titleFontSize=13)
        .configure_legend(orient="right", titleFontSize=12, labelFontSize=11)
    )

    # ----------------------------
    # Save
    # ----------------------------
    poster.save(OUT_HTML)
    print(f"Saved HTML: {OUT_HTML}")

    try:
        poster.save(OUT_PNG, scale_factor=SCALE_FACTOR)
        print(f"Saved PNG:  {OUT_PNG}")
    except Exception as e:
        print("PNG export skipped (install vl-convert-python for PNG export).")
        print(f"Reason: {e}")

    print(f"Rows loaded (2025): {len(all_df):,}")
    print(f"HERO domain:     {hero_domain}")
    print(f"SEASONAL domain: {seasonal_domain}")


if __name__ == "__main__":
    main()
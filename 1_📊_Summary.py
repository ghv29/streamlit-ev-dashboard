import streamlit as st
from functions import load_charging_points, load_ev_data
from typing import Optional, Union

# Set up the page
st.set_page_config(
    page_title="EV Adoption Tracker",
    layout="centered", # or wide
    page_icon="🚗", # choose your favorite icon
    initial_sidebar_state="expanded" # or expanded
)

#load the ev data
ev_sales, ev_sales_share = load_ev_data()
charging_points = load_charging_points()


def _format_compact_number(x: Union[float, int, None]) -> str:
    try:
        x = float(x)
    except Exception:
        return "—"

    sign = "-" if x < 0 else ""
    x = abs(x)

    if x >= 1_000_000_000:
        return f"{sign}{x/1_000_000_000:.2f}B"
    if x >= 1_000_000:
        return f"{sign}{x/1_000_000:.2f}M"
    if x >= 1_000:
        return f"{sign}{x/1_000:.2f}K"
    if x >= 10:
        return f"{sign}{x:.0f}"
    return f"{sign}{x:.2f}"

#Page title
st.title("📊 EV Adoption Dashboard")

st.subheader("🌍 World EV Sales Summary")

# Expander with info on the datasource
with st.expander("About the data"):
    st.markdown("The data for this dashboard is sourced from the IEA [International Energy Agency](https://www.iea.org.")

#Add three metric cards, side-by-side
col1, col2, col3 = st.columns(3)

# --- Metric 1: World EV sales (current year), delta vs previous year
world_sales = ev_sales[ev_sales["region"] == "World"]
world_sales_yearly = (
    world_sales.groupby("year", as_index=False)["value"].sum().sort_values("year")
)
latest_year = int(world_sales_yearly["year"].max())
prev_year = latest_year - 1

sales_latest = float(
    world_sales_yearly.loc[world_sales_yearly["year"] == latest_year, "value"].iloc[0]
)
sales_prev = (
    float(world_sales_yearly.loc[world_sales_yearly["year"] == prev_year, "value"].iloc[0])
    if (world_sales_yearly["year"] == prev_year).any()
    else None
)
sales_delta = (sales_latest - sales_prev) if sales_prev is not None else None

col1.metric(
    "World EV sales",
    value=f"{_format_compact_number(sales_latest)}",
    delta=f"{_format_compact_number(sales_delta)}" if sales_delta is not None else None,
    border=True,
)

# --- Metric 2: World EV sales growth (YoY %), delta vs previous year's growth
growth_latest = (
    (sales_latest - sales_prev) / sales_prev if sales_prev not in (None, 0) else None
)
prev_prev_year = prev_year - 1
sales_prev_prev = (
    float(
        world_sales_yearly.loc[world_sales_yearly["year"] == prev_prev_year, "value"].iloc[0]
    )
    if (world_sales_yearly["year"] == prev_prev_year).any()
    else None
)
growth_prev = (
    (sales_prev - sales_prev_prev) / sales_prev_prev
    if sales_prev not in (None, 0) and sales_prev_prev not in (None, 0)
    else None
)
growth_delta = (growth_latest - growth_prev) if (growth_latest is not None and growth_prev is not None) else None

col2.metric(
    f"EV sales growth ({latest_year})",
    value=f"{growth_latest:.1%}" if growth_latest is not None else "—",
    delta=f"{growth_delta:.1%}" if growth_delta is not None else None,
    border=True,
)

# --- Metric 3: World charging points (current year), delta vs previous year
world_points = charging_points[charging_points["region"] == "World"]
world_points_yearly = (
    world_points.groupby("year", as_index=False)["points"].sum().sort_values("year")
)
points_latest_year = (
    latest_year
    if (world_points_yearly["year"] == latest_year).any()
    else int(world_points_yearly["year"].max())
)
points_latest = float(
    world_points_yearly.loc[world_points_yearly["year"] == points_latest_year, "points"].iloc[0]
)
points_prev_year = points_latest_year - 1
points_prev = (
    float(world_points_yearly.loc[world_points_yearly["year"] == points_prev_year, "points"].iloc[0])
    if (world_points_yearly["year"] == points_prev_year).any()
    else None
)
points_delta = (points_latest - points_prev) if points_prev is not None else None

col3.metric(
    f"World charging points ({points_latest_year})",
    value=_format_compact_number(points_latest),
    delta=_format_compact_number(points_delta) if points_delta is not None else None,
    border=True,
)

# Add a divider
st.divider()

# Add a chart title
st.subheader("🔍 EV World Sales")

#Add a bar chart of the EV World Sales
world_ev_sales = ev_sales[ev_sales["region"] == "World"].copy()

# Convert units to millions (IEA "EV sales" is usually in units of vehicles; dashboard expects "M")
world_ev_sales["value_m"] = world_ev_sales["value"] / 1_000_000
st.bar_chart(
    world_ev_sales,
    x="year",
    y="value_m",
    color="powertrain",
    x_label="Year",
    y_label="Sales (M)",
)
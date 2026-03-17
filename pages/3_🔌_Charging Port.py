import streamlit as st
import altair as alt
import pandas as pd

from functions import load_charging_points

# Set up the page
st.set_page_config(
    page_title="Charging Points",
    layout="centered",  # or wide
    page_icon="🔌",
    initial_sidebar_state="expanded",  # or expanded
)

st.title("🔌 Charging Points and Infrastructure")

# Load charging data
charging_df = load_charging_points()

# Basic filters and derived values
countries = sorted(charging_df["region"].unique())
years = sorted(charging_df["year"].unique())
charger_types = sorted(charging_df["charger_type"].unique())

st.markdown("### Total Charging Points by Country")

col1, col2 = st.columns([2, 1])
with col2:
    rank_year = st.selectbox("Select year for ranking", years, index=len(years) - 1)

with col1:
    selected_country = st.selectbox("Focus on a country", countries, index=len(countries) -1)

# Filter for ranking year
year_df = charging_df[charging_df["year"] == rank_year]

# Aggregate total points per country
country_totals = (
    year_df.groupby("region", as_index=False)["points"].sum().sort_values(
        "points", ascending=False
    )
)

top10 = country_totals.head(10)
top10_regions = set(top10["region"])

if not country_totals.empty:
    country_totals = country_totals.copy()
    country_totals["highlight"] = "other"
    country_totals.loc[country_totals["region"].isin(top10_regions), "highlight"] = "top10"
    country_totals.loc[country_totals["region"] == selected_country, "highlight"] = "focused"
    # Force a stable descending order in the chart:
    # make region an ordered categorical with the current (points-desc) order.
   
    country_totals = country_totals.sort_values("points", ascending =False)
    #ordered_regions = country_totals["region"].tolist()  # already in descending order

    bars = (
        alt.Chart(country_totals)
        .mark_bar()
        .encode(
            x=alt.X("points:Q", title="Charging points"),
            y=alt.Y("region:N", title="Country",sort=top10),
            color=alt.Color(
                "highlight:N",
                title=None,
                legend=None,
                scale=alt.Scale(
                    domain=["focused", "top10", "other"],
                    range=["#ff7f0e", "#1f77b4", "#d3d3d3"],
                ),
            ),
            tooltip=["region", "points"],
        )
    )

    show_callout = selected_country not in top10_regions
    if show_callout:
        focused_label = (
            alt.Chart(country_totals)
            .transform_filter(alt.datum.region == selected_country)
            .mark_text(align="left", dx=6, fontWeight="bold", color="#ff7f0e")
            .encode(
                x=alt.X("points:Q"),
                y=alt.Y("region:N"),
                text=alt.Text("region:N"),
            )
        )
        ranking_chart = (bars + focused_label).properties(height=500)
    else:
        ranking_chart = bars.properties(height=500)

    st.altair_chart(ranking_chart, use_container_width=True)
    st.caption(
        "All countries are shown (sorted by charging points). "
        "Orange = focused country. Blue = top 10. "
        "Callout label appears when focused country is outside the top 10."
    )
else:
    st.info("No charging point data available for the selected year.")

st.divider()
st.subheader("Charging Infrastructure Growth")

growth_countries = st.multiselect(
    "Select countries to show growth over time",
    options=countries,
    default=countries[:3] if len(countries) >= 3 else countries,
)

growth_df = charging_df[charging_df["region"].isin(growth_countries)]

if not growth_df.empty:
    growth_chart = (
        alt.Chart(growth_df)
        .mark_line(point=True)
        .encode(
            x=alt.X("year:O", title="Year"),
            y=alt.Y("sum(points):Q", title="Total charging points"),
            color=alt.Color("region", title="Country"),
            tooltip=["year", "region", "points"],
        )
        .properties(height=400)
    )
    st.altair_chart(growth_chart, use_container_width=True)
else:
    st.info("No data available for the selected countries.")

st.divider()
st.subheader("Types of Charging Points")

type_country = st.selectbox(
    "Select a country for charger-type breakdown", countries, index=countries.index(selected_country)
    if selected_country in countries
    else 0,
)

type_year = st.selectbox(
    "Select a year for charger-type breakdown",
    years,
    index=len(years) - 1,
)

type_df = charging_df[
    (charging_df["region"] == type_country) & (charging_df["year"] == type_year)
]

if not type_df.empty:
    type_chart = (
        alt.Chart(type_df)
        .mark_bar()
        .encode(
            x=alt.X("charger_type:N", title="Charger type"),
            y=alt.Y("points:Q", title="Charging points"),
            color=alt.Color("charger_type:N", title="Charger type"),
            tooltip=["charger_type", "points"],
        )
        .properties(height=350)
    )
    st.altair_chart(type_chart, use_container_width=True)
else:
    st.info("No charger-type data available for the selected country and year.")

st.divider()
st.subheader("Regional Insights: Charging Point Density")

st.markdown(
    "This view approximates **charging point density** by normalising each country's "
    "charger count against the maximum in that year."
)

density_year = st.selectbox(
    "Select year for density comparison",
    years,
    index=len(years) - 1,
)

density_df = charging_df[charging_df["year"] == density_year].copy()

if not density_df.empty:
    density_totals = density_df.groupby("region", as_index=False)["points"].sum()
    max_points = density_totals["points"].max()
    if max_points > 0:
        density_totals["relative_density"] = density_totals["points"] / max_points

        density_chart = (
            alt.Chart(density_totals)
            .mark_bar()
            .encode(
                x=alt.X("relative_density:Q", title="Relative density (0–1)"),
                y=alt.Y("region:N", sort="-x", title="Country / Region"),
                color=alt.Color(
                    "relative_density:Q",
                    title="Relative density",
                    scale=alt.Scale(scheme="blues"),
                ),
                tooltip=["region", "points", "relative_density"],
            )
            .properties(height=500)
        )

        st.altair_chart(density_chart, use_container_width=True)
    else:
        st.info("Charging point counts are zero for this year.")
else:
    st.info("No charging data available for the selected year.")


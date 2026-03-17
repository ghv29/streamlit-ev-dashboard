import streamlit as st
import altair as alt
from functions import load_ev_data

# Set up the page
st.set_page_config(
    page_title="EV Sales and Adoption",
    layout="centered", # or wide
    page_icon="🚗", # choose your favorite icon
    initial_sidebar_state="expanded" # or expanded
)
st.title("🚗 EV Sales and Adoption")

# Load data
ev_sales, ev_sales_share = load_ev_data()

# Filter out the aggregated "World" region for country-level views
country_sales = ev_sales[ev_sales["region"] != "World"]
country_share = ev_sales_share[ev_sales_share["region"] != "World"]

years = sorted(country_sales["year"].unique())
powertrains = sorted(country_sales["powertrain"].unique())
countries = sorted(country_sales["region"].unique())

st.markdown("### EV Sales and Sales Share")

col_left, col_right = st.columns([2, 1])
with col_right:
    selected_year = st.selectbox("Select year for ranking", years, index=len(years) - 1)
    selected_powertrains = st.multiselect(
        "Filter powertrains",
        options=powertrains,
        default=powertrains,
    )

with col_left:
    selected_country = st.selectbox("Select a country", countries)

st.divider()
st.subheader("Country-Level EV Sales")

# Filter for selected country and powertrains
country_sales_filtered = country_sales[
    (country_sales["region"] == selected_country)
    & (country_sales["powertrain"].isin(selected_powertrains))
]

if not country_sales_filtered.empty:
    country_chart = (
        alt.Chart(country_sales_filtered)
        .mark_bar()
        .encode(
            x=alt.X("year:O", title="Year"),
            y=alt.Y("sum(value):Q", title="EV sales"),
            color=alt.Color("powertrain", title="Powertrain"),
            tooltip=["year", "powertrain", "value"],
        )
        .properties(height=350)
    )
    st.altair_chart(country_chart, use_container_width=True)
else:
    st.info("No sales data available for this combination of country and powertrain.")

st.divider()
st.subheader("EV Adoption Ranking (Top 10 by Sales Share)")

# Ranking based on sales share in selected year
ranking_year = country_share[country_share["year"] == selected_year]

if not ranking_year.empty:
    # Aggregate in case there are multiple powertrains
    ranking_agg = (
        ranking_year.groupby("region", as_index=False)["value"].mean().sort_values(
            "value", ascending=False
        )
    )

    top10 = ranking_agg.head(10)

    ranking_chart = (
        alt.Chart(ranking_agg)
        .mark_bar()
        .encode(
            x=alt.X("value:Q", title="EV sales share"),
            y=alt.Y(
                "region:N",
                sort="-x",
                title="Country",
            ),
            color=alt.condition(
                alt.FieldOneOfPredicate(field="region", oneOf=list(top10["region"])),
                alt.value("#1f77b4"),
                alt.value("#d3d3d3"),
            ),
            tooltip=["region", "value"],
        )
        .properties(height=500)
    )

    st.altair_chart(ranking_chart, use_container_width=True)
    st.caption("Top 10 countries are highlighted in blue.")
else:
    st.info("No EV sales share data available for the selected year.")

st.divider()
st.subheader("Country Comparison")

compare_countries = st.multiselect(
    "Select countries to compare",
    options=countries,
    default=countries[:3] if len(countries) >= 3 else countries,
)

comparison_powertrains = st.multiselect(
    "Select powertrains for comparison",
    options=powertrains,
    default=powertrains,
)

comparison_sales = country_sales[
    (country_sales["region"].isin(compare_countries))
    & (country_sales["powertrain"].isin(comparison_powertrains))
]

if not comparison_sales.empty:
    comparison_chart = (
        alt.Chart(comparison_sales)
        .mark_line(point=True)
        .encode(
            x=alt.X("year:O", title="Year"),
            y=alt.Y("sum(value):Q", title="EV sales"),
            color=alt.Color("region", title="Country"),
            strokeDash=alt.StrokeDash("powertrain", title="Powertrain"),
            tooltip=["year", "region", "powertrain", "value"],
        )
        .properties(height=400)
    )

    st.altair_chart(comparison_chart, use_container_width=True)
else:
    st.info("No data available for the selected comparison filters.")


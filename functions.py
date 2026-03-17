import pandas as pd


def load_ev_data():
    ev_sales_url = "https://api.iea.org/evs?parameters=EV%20sales&category=Historical&mode=Cars&csv=true"
    ev_df = pd.read_csv(ev_sales_url)

    # Split the data into ev_sales and ev_sales_share
    ev_sales = ev_df[ev_df["parameter"] == "EV sales"]
    ev_sales_share = ev_df[ev_df["parameter"] == "EV sales share"]

    # For ev_sales, drop the columns: category, mode, parameter, unit
    ev_sales = ev_sales.drop(columns=["category", "mode", "parameter", "unit"])

    # For ev_sales_share, drop the columns: category, mode, parameter, unit
    # Keep powertrain so we can filter by powertrain when analysing sales share
    ev_sales_share = ev_sales_share.drop(columns=["category", "mode", "parameter", "unit"])

    return ev_sales, ev_sales_share


def load_charging_points():
    """
    Load EV charging point data from the IEA API.
    The dataset includes total installed public chargers by country, year and type.
    """
    # This endpoint provides public charging point counts by country and charger type
    url = "https://api.iea.org/evs?parameters=Public%20charging%20points&category=Historical&mode=Cars&csv=true"
    df = pd.read_csv(url)

    # Keep only relevant columns and standardise naming
    df = df[["region", "year", "powertrain", "value", "unit"]].rename(
        columns={"powertrain": "charger_type", "value": "points"}
    )

    return df
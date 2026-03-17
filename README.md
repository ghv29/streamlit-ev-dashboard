# Streamlit EV Dashboard (IEA data)

An interactive **Streamlit** dashboard to explore **electric vehicle (EV) adoption** and **charging infrastructure** over time.  
Data is loaded live from the **IEA (International Energy Agency) EV Data API**.

## What’s inside

- **Summary (`1_📊_Summary.py`)**
  - World EV sales (latest year) + delta vs previous year
  - World EV sales growth (YoY %) + delta vs previous year’s growth
  - World public charging points (latest year) + delta vs previous year
  - World EV sales chart by year and powertrain

- **EV Sales (`pages/2_🚗_EV Sales.py`)**
  - Country-level EV sales by year and powertrain
  - Top-10 ranking by EV sales share (for a chosen year)
  - Multi-country comparison over time

- **Charging Port / Infrastructure (`pages/3_🔌_Charging Port.py`)**
  - Country ranking by total public charging points (with top-10 highlighting)
  - Growth over time for selected countries
  - Breakdown by charger type
  - “Relative density” view (country totals normalized vs max in that year)

## Data sources

This project pulls from the IEA EV Data API (CSV endpoints):

- **EV sales + sales share**: `EV sales` and `EV sales share` (Historical, Cars)  
- **Charging infrastructure**: `Public charging points` (Historical, Cars)

The loaders live in `functions.py`:

- `load_ev_data()`
- `load_charging_points()`

## Run locally (Windows / PowerShell)

### Prerequisites

- Python **3.10+** recommended

### Install

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Start the app

```bash
streamlit run "1_📊_Summary.py"
```

Streamlit will automatically pick up the multipage app from the `pages/` folder.

## Project structure

```text
streamlit-ev-dashboard/
  1_📊_Summary.py              # Main landing page (Streamlit entrypoint)
  functions.py                 # Data loading helpers (IEA API)
  pages/
    2_🚗_EV Sales.py           # EV sales & adoption views
    3_🔌_Charging Port.py      # Charging infrastructure views
  requirements.txt
  functions-dev.ipynb          # Dev / exploration notebook
```

## Notes

- **Internet required**: the app fetches fresh data from the IEA API at runtime.
- If you see API/network errors, try again later or check your connection/proxy settings.
# Supply Chain Pressure and US Inflation

Analysis of the relationship between the NY Fed Global Supply Chain Pressure Index (GSCPI) and US Consumer Price Index (CPI) inflation, including a Streamlit dashboard and VAR forecast model.

![Dashboard preview](preview.png)

## Overview

The data pipeline ingests monthly GSCPI readings from the NY Fed and CPI sub-indices from FRED, merges the dataset, and runs:

- Augmented Dickey-Fuller stationarity tests
- Granger causality tests (lags 1-12 months)
- Lagged cross-correlation analysis
- VAR(p) forecast 12 months ahead

The Streamlit dashboard has four tabs: historical comparison, lagged correlations, Granger causality, and VAR forecast.

A GitHub Actions workflow updates the datasets on the 16th of each month, after BLS releases the previous month's CPI.

## Data Sources

| Series | Source | Frequency |
|--------|--------|-----------|
| CPI (all items, core, food, energy, vehicles, shelter) | FRED (St. Louis Fed) | Monthly |
| Global Supply Chain Pressure Index | NY Federal Reserve | Monthly |

## Project Structure

```
.
├── data_pipeline.py          # Fetches and merges CPI + GSCPI data
├── statistical_analysis.py   # Stationarity, Granger, lagged correlation, VAR forecast
├── forecast_model.py         # Runs the same VAR forecast on its own
├── app.py                    # Streamlit dashboard
├── generate_chart.py         # Builds preview.png
├── generate_presentation.py  # Builds Supply_Chain_Presentation.pptx
├── tests/                    # Pipeline and forecast checks (pytest)
├── docs/architecture.png
├── requirements.txt
├── Dockerfile
├── .github/workflows/update_data.yml   # Monthly refresh
├── cpi_data.csv              # Raw CPI series
├── gscpi_data.csv            # Raw GSCPI series
├── merged_data_for_bi.csv    # Merged dataset used by the dashboard
└── forecast_data.csv         # 12-month VAR forecast
```

## Getting Started

Clone the repository and install dependencies:

```bash
git clone https://github.com/atharvasathaye/Supply-chain.git
cd Supply-chain
pip install -r requirements.txt
```

Refresh the data (optional, as the repository contains updated data):

```bash
python data_pipeline.py
python statistical_analysis.py
```

Run the dashboard:

```bash
streamlit run app.py
```

Run using Docker:

```bash
docker build -t supply-chain .
docker run -p 8501:8501 supply-chain
```

## Key Findings

From the data through November 2026 (323 months):

- In Granger tests, past GSCPI values help predict CPI inflation at every lag from 1 to 12 months (p < 0.05 at all twelve; p < 0.0001 at lag 1). This shows predictive value, not proof of cause.
- Lagged correlation peaks at r = 0.62 with a 10-month lag.
- The VAR model forecasts year-over-year CPI inflation between about 2.8% and 4.0% from December 2026 to November 2027.

Run `python statistical_analysis.py` to reproduce these numbers.

## Automated Updates

The workflow in `.github/workflows/update_data.yml` runs on the 16th of every month, after the CPI release. It retrieves the latest CPI and GSCPI data, regenerates the merged dataset and forecasts, and commits the updated CSV files back to the repository. Power BI or Tableau can read the raw CSV URLs directly.

## Requirements

- Python 3.10+
- Dependencies listed in `requirements.txt`

## Author

Atharva Sathaye

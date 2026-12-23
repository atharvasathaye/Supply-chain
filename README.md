# Supply Chain Pressure and US Inflation

Does pressure in global supply chains show up later in US consumer prices? This project tests the NY Fed Global Supply Chain Pressure Index (GSCPI) against CPI, forecasts inflation 12 months out, and serves the results in a Streamlit dashboard and a Power BI-ready dataset.

![Dashboard preview](preview.png)

Planners and finance teams want an early signal for price increases. If supply chain stress leads CPI by a predictable number of months, it can feed a pricing or budget forecast.

## Results

Monthly data through November 2026 (323 months):

- **Lead time:** the correlation between GSCPI and year-over-year CPI peaks at r = 0.62 with a 10-month lag.
- **Predictive value:** in Granger tests, past GSCPI values help predict CPI at every lag from 1 to 12 months (p < 0.05 at all twelve; p < 0.0001 at lag 1). That shows predictive value, not cause.
- **Robustness:** both series pass the ADF stationarity test in levels (p = 0.033 for CPI, p = 0.004 for GSCPI), so the Granger tests run on levels. On month-over-month changes, GSCPI helps predict CPI only at lags 10 to 12 (p between 0.02 and 0.03), the same window as the peak correlation.
- **Forecast:** the VAR model puts year-over-year CPI between about 2.8% and 4.0% from December 2026 to November 2027.

Correlation between GSCPI and CPI year-over-year inflation `k` months later (November 2026 data):

```mermaid
xychart-beta
    x-axis "GSCPI lead (months)" [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18]
    y-axis "Pearson r" 0.4 --> 0.65
    bar [0.474, 0.513, 0.542, 0.559, 0.570, 0.579, 0.593, 0.608, 0.617, 0.621, 0.623, 0.610, 0.586, 0.565, 0.542, 0.526, 0.513, 0.497, 0.476]
```

`python statistical_analysis.py` reproduces these numbers.

## Pipeline

```mermaid
flowchart LR
    fred[("FRED<br/>6 CPI series")] --> dp["data_pipeline.py"]
    nyfed[("NY Fed<br/>GSCPI")] --> dp
    dp --> raw["cpi_data.csv<br/>gscpi_data.csv"]
    dp --> merged["merged_data_for_bi.csv<br/>YoY rates, lags, gap flags"]
    merged --> sa["statistical_analysis.py<br/>ADF, Granger, lag correlation, VAR"]
    sa --> fc["forecast_data.csv"]
    merged --> app["app.py<br/>Streamlit"]
    fc --> app
    merged --> bi["Power BI / Tableau"]
    merged --> chart["generate_chart.py"] --> png["preview.png"]
```

A GitHub Actions job reruns the pipeline, the analysis and the tests on the 16th of each month, after the CPI release, and commits the refreshed CSVs.


### Files

| Step | File | Tools |
|---|---|---|
| Pull CPI series from FRED and GSCPI from the NY Fed, merge monthly | `data_pipeline.py` | pandas, requests |
| ADF stationarity, Granger causality, lagged correlation, VAR(p) forecast | `statistical_analysis.py` (`forecast_model.py` only re-exports the forecast) | statsmodels |
| Dashboard with four tabs (history, lags, Granger, forecast) | `app.py` | Streamlit, Plotly |
| BI extract | `merged_data_for_bi.csv` | Power BI or Tableau via raw CSV URL |
| Monthly refresh on the 16th, after the CPI release | `.github/workflows/update_data.yml` | GitHub Actions |
| Tests | `tests/test_pipeline.py` | pytest |

Data sources: CPI all items, core, food, energy, vehicles and shelter from FRED (St. Louis Fed); GSCPI from the Federal Reserve Bank of New York. Both monthly.

## Running it

Requires Python 3.10+.

```bash
git clone https://github.com/atharvasathaye/Supply-chain.git
cd Supply-chain
pip install -r requirements.txt

python data_pipeline.py          # optional: the repo already has current data
python statistical_analysis.py
streamlit run app.py             # http://localhost:8501

pip install pytest && pytest
```

With Docker:

```bash
docker build -t supply-chain .
docker run -p 8501:8501 supply-chain
```

## Author

Atharva Sathaye

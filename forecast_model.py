"""
forecast_model.py

Kept for old links. The forecast now lives in statistical_analysis.py, which
writes forecast_data.csv with the column names the app reads
(cpi_yoy_forecast, gscpi_forecast). An earlier version of this file wrote
different column names to the same file, which blanked the app's forecast.
"""

from statistical_analysis import load_merged, run_var_forecast


def generate_forecast():
    return run_var_forecast(load_merged())


if __name__ == "__main__":
    generate_forecast()

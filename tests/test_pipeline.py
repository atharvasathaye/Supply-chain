import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import data_pipeline  # noqa: E402
import statistical_analysis as sa  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _toy(tmp_path, monkeypatch, gap_month="2021-10-01"):
    monkeypatch.setattr(data_pipeline, "BASE_DIR", str(tmp_path))
    dates = pd.date_range("2019-01-01", "2022-12-01", freq="MS")
    cpi = pd.DataFrame({"date": dates})
    for i, col in enumerate(data_pipeline.CPI_SERIES):
        cpi[col] = 100 + np.arange(len(dates)) * (0.2 + i / 10)
    cpi.loc[cpi["date"] == gap_month, list(data_pipeline.CPI_SERIES)] = np.nan
    g = pd.DataFrame({"date": dates + pd.offsets.MonthEnd(0), "gscpi": np.sin(np.arange(len(dates)) / 4)})
    return data_pipeline.process_data(cpi, g)


def test_single_missing_month_is_interpolated_and_flagged(tmp_path, monkeypatch):
    out = _toy(tmp_path, monkeypatch)
    row = out[out["date"] == "2021-10-01"].iloc[0]
    assert bool(row["cpi_interpolated"]) is True
    assert out["cpi_interpolated"].sum() == 1
    # the month a year later keeps its YoY
    assert out.loc[out["date"] == "2022-10-01", "cpi_all_yoy"].notna().all()


def test_newest_missing_month_is_not_invented(tmp_path, monkeypatch):
    out = _toy(tmp_path, monkeypatch, gap_month="2022-12-01")
    assert out["cpi_all"].isna().iloc[-1]
    assert not out["cpi_interpolated"].iloc[-1]


def test_forecast_starts_after_last_month_used():
    df = sa.load_merged()
    used = df[["gscpi", "cpi_all_yoy"]].dropna()
    last_used = df.loc[used.index[-1], "date"]
    fc = sa.run_var_forecast(df, save=False)
    assert fc["date"].iloc[0] == last_used + pd.offsets.MonthBegin(1)
    assert len(fc) == 12


def test_committed_files_line_up():
    merged = sa.load_merged()
    assert merged["date"].is_monotonic_increasing
    assert merged["date"].is_unique
    fc = pd.read_csv(os.path.join(ROOT, "forecast_data.csv"), parse_dates=["date"])
    assert list(fc.columns) == ["date", "cpi_yoy_forecast", "gscpi_forecast"]
    assert fc["date"].min() > merged.dropna(subset=["cpi_all_yoy"])["date"].max()

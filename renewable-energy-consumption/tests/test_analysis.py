"""Independent decimal arithmetic, data rejection and figure checks."""
from pathlib import Path
import csv
from decimal import Decimal
import hashlib
import json
import sys
import numpy as np
import pandas as pd
import pytest
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import analyze_renewables as analysis

@pytest.fixture
def data():
    return analysis.load_data()

def test_frozen_sources():
    manifest = json.loads((ROOT / "docs/reference_run.json").read_text())["sha256"]
    for p in (ROOT / "data").glob("*.csv"):
        assert hashlib.sha256(p.read_bytes()).hexdigest() == manifest["data/" + p.name]

def test_all_observations_and_decimal_statistics(data):
    cleaned = pd.read_csv(ROOT / "outputs/cleaned_data.csv")
    pd.testing.assert_frame_equal(data, cleaned)
    summary = analysis.make_summary(data).set_index("Country")
    published = pd.read_csv(ROOT / "outputs/country_summary.csv").set_index("Country")
    pd.testing.assert_frame_equal(summary, published, check_exact=False, rtol=1e-14, atol=1e-14)
    assert len(data) == 136
    for p in (ROOT / "data").glob("*.csv"):
        with p.open(encoding="utf-8-sig", newline="") as f:
            rows = sorted(csv.DictReader(f), key=lambda r: int(r["TimePeriod"]))
        country = rows[0]["GeoAreaName"]
        values = [Decimal(r["Value"]) for r in rows]
        years = [int(r["TimePeriod"]) for r in rows]
        assert years == list(range(1990, 2024))
        actual = data[data.GeoAreaName.eq(country)]
        np.testing.assert_array_equal(actual.Value.to_numpy(), np.array([float(v) for v in values]))
        expected = {"Start year": years[0], "End year": years[-1], "Start share (%)": values[0], "End share (%)": values[-1], "Change (percentage points)": values[-1]-values[0], "Relative change (%)": (values[-1]/values[0]-1)*100, "Average share (%)": sum(values)/len(values), "Minimum (%)": min(values), "Maximum (%)": max(values), "Minimum year": years[values.index(min(values))], "Maximum year": years[values.index(max(values))]}
        for col, value in expected.items():
            assert float(summary.loc[country, col]) == pytest.approx(float(value), rel=1e-13, abs=1e-13)

@pytest.mark.parametrize("mode", ["missing", "duplicate", "conflict", "negative", "over100", "infinity", "gap", "wrong_country", "fractional_year"])
def test_invalid_data_rejected(data, mode):
    bad = data.copy()
    if mode == "missing": bad.loc[0, "Value"] = np.nan
    elif mode == "duplicate": bad = pd.concat([bad, bad.iloc[[0]]])
    elif mode == "conflict":
        row = bad.iloc[[0]].copy(); row["Value"] += 1; bad = pd.concat([bad,row])
    elif mode in ("negative", "over100", "infinity"): bad.loc[0,"Value"] = {"negative": -1, "over100": 101, "infinity": np.inf}[mode]
    elif mode == "gap": bad = bad.iloc[1:]
    elif mode == "wrong_country": bad.loc[0,"GeoAreaName"] = "Turkmenistan"
    elif mode == "fractional_year": bad["TimePeriod"] = bad.TimePeriod.astype(float); bad.loc[0,"TimePeriod"] = 1990.5
    with pytest.raises(ValueError): analysis.validate_data(bad)

def test_wrong_indicator_rejected(tmp_path):
    import shutil
    for p in (ROOT / "data").glob("*.csv"): shutil.copy2(p,tmp_path)
    p = tmp_path / "series-EG_FEC_RNEW-398.csv"
    frame = pd.read_csv(p); frame["SeriesCode"] = "ELECTRICITY"; frame.to_csv(p,index=False)
    with pytest.raises(ValueError,match="SeriesCode"): analysis.load_data(tmp_path)

def test_every_plotted_value_and_comparison_style(data):
    from matplotlib.colors import to_hex
    figures = analysis.build_figures(data, analysis.make_summary(data))
    try:
        ax = figures["01_dynamics_1990_2023"].axes[0]
        assert len(ax.lines) == 4
        for line in ax.lines:
            expected = data[data.GeoAreaName.eq(line.get_label())]
            np.testing.assert_array_equal(line.get_xdata(),expected.TimePeriod)
            np.testing.assert_array_equal(line.get_ydata(),expected.Value)
        for name in ["02_comparison_2023_v2_font30", "03_change_1990_2023"]:
            fig = figures[name]; ax = fig.axes[0]
            countries = [t.get_text() for t in ax.texts] if "font30" in name else [t.get_text() for t in ax.get_yticklabels()]
            assert len(ax.patches) == 4
            for country,bar in zip(countries,ax.patches):
                group=data[data.GeoAreaName.eq(country)]
                expected=group.Value.iloc[-1] if "font30" in name else group.Value.iloc[-1]-group.Value.iloc[0]
                assert bar.get_width() == pytest.approx(expected,abs=1e-13)
                assert to_hex(bar.get_facecolor()) == analysis.COLORS[country]
            assert all(s.get_visible() for s in ax.spines.values())
        fig=figures["02_comparison_2023_v2_font30"]; ax=fig.axes[0]
        for t in [ax.xaxis.label,*ax.texts,*ax.get_xticklabels()]:
            assert t.get_fontfamily() == ["Times New Roman"]
            assert t.get_fontweight() == "bold"
            assert t.get_fontsize() == 30
            assert to_hex(t.get_color()) == "#000000"
        assert fig.get_size_inches().tolist() == [12,7]
    finally:
        for fig in figures.values(): plt.close(fig)

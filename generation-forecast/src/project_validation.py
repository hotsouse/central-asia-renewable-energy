"""Separate case study using documented project schedules and archived baselines."""
import argparse
import hashlib
import json
import platform
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
from renewable.data import hours_k, load_data
from renewable.models import cf_estimate, forecast_series

INPUTS = ROOT / "data/inputs"
TABLES = ROOT / "outputs/tables"
FIGURES = ROOT / "outputs/figures"
UNCERTAINTY = INPUTS / "comparison_uncertainty_predictions.csv"
MODEL_FOLDS = INPUTS / "comparison_model_folds.csv"
RAW = ROOT / "data/raw/ELEC-C_20261019-070746.csv"
REGISTER = INPUTS / "project_register.csv"
PROTOCOL = ROOT / "docs/project_validation_protocol.md"
METHODS = ["Naive", "Drift", "Stage 4 MC", "Naive + project"]


def factor(planned, year, first_year=.5):
    if year < planned:
        return 0.
    return first_year if year == planned else 1.


def pilot(register, panels, mc):
    projects = register[register.role.eq("historical_input")]
    assert projects.project_id.is_unique
    rows = []
    for p in projects.itertuples():
        origin = p.evidence_date.year
        schedule = int(p.scheduled_year)
        assert origin < schedule and p.mw > 0
        panel = panels[p.country]
        cf, _, source, neff = cf_estimate(panels, p.country, p.technology, origin)
        targets = np.arange(origin + 1, min(origin + 3, 2024) + 1)
        direct = forecast_series(panel.ren.loc[:origin], "drift", targets)
        for year, drift in zip(targets, direct):
            baseline = mc.loc[(p.country, origin, year), "forecast"]
            tech_col = f"gen_{p.technology}"
            naive, tech_naive = panel.loc[origin, ["ren", tech_col]]
            actual, tech_actual = panel.loc[year, ["ren", tech_col]]
            unit = p.mw * hours_k(year) * cf
            increments = [unit * factor(schedule, year, x) for x in (0, .5, 1)]
            values = dict(zip(METHODS, [naive, drift, baseline, naive + increments[1]]))
            # Both dates are preserved so the information cutoff can be audited.
            for method, pred in values.items():
                rows.append(dict(country=p.country, project=p.project_id, origin=origin,
                                 evidence_date=p.evidence_date.date(), target=year,
                                 horizon=year-origin, scheduled_year=schedule, planned_MW=p.mw,
                                 method=method, actual_GWh=actual, predicted_GWh=pred, error_GWh=pred-actual,
                                 technology=p.technology, tech_actual_GWh=tech_actual,
                                 tech_naive_GWh=tech_naive, tech_project_GWh=tech_naive+increments[1],
                                 cf=cf, cf_source=source, cf_neff=neff,
                                 add_mid_GWh=increments[1], add_late_GWh=increments[0],
                                 add_early_GWh=increments[2]))
    result = pd.DataFrame(rows)
    assert not result.duplicated(["country", "project", "origin", "target", "method"]).any()
    assert (result.evidence_date.map(lambda x: x.year) <= result.origin).all()
    # Compare all methods on the exact same observations.
    missing = result.groupby(["country", "project", "origin", "target"]).predicted_GWh.transform(
        lambda x: x.isna().any())
    return result.assign(common=~missing)


def summarize(rows, group):
    return rows.assign(abs_error=lambda d:d.error_GWh.abs(), squared=lambda d:d.error_GWh**2).groupby(
        group, as_index=False).agg(n=("error_GWh", "size"), MAE_GWh=("abs_error", "mean"),
                                  RMSE_GWh=("squared", lambda x: np.sqrt(x.mean())),
                                  bias_GWh=("error_GWh", "mean"))


def tajikistan():
    bank = pd.read_csv(MODEL_FOLDS)
    direct = bank.query("country == 'Tajikistan' and origin >= 2011 and origin <= 2023 and horizon in [1,3] and model in ['naive','drift']")
    mc = pd.read_csv(UNCERTAINTY).query(
        "country == 'Tajikistan' and component == 'total' and horizon in [1,3]")
    keys = ["origin", "target_year", "horizon"]
    truth = mc.set_index(keys).actual
    common = direct.pivot(index=keys, columns="model", values="forecast").join(
        mc.set_index(keys).forecast.rename("Stage 4 MC")).join(truth.rename("actual")).dropna()
    rows = common.rename(columns={"naive":"Naive", "drift":"Drift"}).reset_index().melt(
        id_vars=keys+["actual"], var_name="method", value_name="predicted_GWh")
    rows["error_GWh"] = rows.predicted_GWh - rows.actual
    return rows, summarize(rows, ["horizon", "method"])


def sensitivity(panels, register):
    rows = []
    targets = [("Uzbekistan 2030 policy target", "Uzbekistan", "solar", 9500,
                "https://gov.uz/ru/minenergy/news/view/165916"),
               ("Uzbekistan 2030 policy target", "Uzbekistan", "wind", 11500,
                "https://gov.uz/ru/minenergy/news/view/165916")]
    for p in register.query("project_id in ['mirny','sarysu_masdar','guzar']").itertuples():
        targets.append((p.project_id, p.country, p.technology, p.mw, p.url))
    for name, country, tech, mw, url in targets:
        cf, _, source, neff = cf_estimate(panels, country, tech, 2024)
        rows.append(dict(case=name, country=country, technology=tech, capacity_MW=mw,
                         CF=cf, CF_source=source, CF_neff=neff, annualised_GWh=mw*cf*8.76,
                         scope=("national target by technology" if "policy target" in name else "one project"),
                         source=url))
    return pd.DataFrame(rows)


def source_reconciliation(panel):
    """Nominal cross-source comparisons, with incompatible scopes kept explicit."""
    mw = "MW"
    gwh = "GWh"
    ministry = "https://gov.uz/oz/minenergy/news/view/39442"
    navoi = "https://documents1.worldbank.org/curated/en/099100424105533434/pdf/BOSIB1bf67304e0ae1b40d15eec36f6d9dd.pdf"
    later = "https://gov.uz/ru/minenergy/news/view/165916"
    return pd.DataFrame([
        (2021, "Nur Navoi commercial capacity vs national solar", mw, 100, panel.loc[2021,"cap_solar"], navoi,
         "project exceeds national extract; coverage or dating discrepancy"),
        (2023, "Zarafshan first phase vs national onshore wind", mw, 100, panel.loc[2023,"cap_wind"], ministry,
         "reported project exceeds extract; phase/grid and coverage must be reconciled"),
        (2024, "reported solar + wind vs extract solar + wind", gwh, 4860.5,
         panel.loc[2024,["gen_solar","gen_wind"]].sum(), ministry, "nominal comparison; scope match unverified"),
        (2025, "reported large solar + wind", gwh, 10500, np.nan, later,
         "2025 generation missing in project extract; official scope is large plants"),
    ], columns=["year","comparison","unit","reported","extract","source","interpretation"])


def make_figure(pilot_rows, tj):
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.7), layout="constrained")
    p = pilot_rows.query("common and add_mid_GWh > 0").copy()
    p["test"] = p.project.map({"nur_navoi":"Nur Navoi", "shokpar":"Shokpar",
                               "zarafshan":"Zarafshan"}) + " " + p.target.astype(str)
    p["absolute error"] = p.error_GWh.abs()
    q = p.pivot(index="test", columns="method", values="absolute error")[METHODS]
    q.plot.bar(ax=ax[0], rot=32, color=["#92979b","#b0885f","#47739c","#277a66"], width=.83)
    ax[0].set(title="Kazakhstan and Uzbekistan: project case studies", xlabel="Project and target year",
              ylabel="Absolute error (GWh)")
    z = tj.pivot(index="horizon", columns="method", values="MAE_GWh")
    z[METHODS[:3]].plot.bar(ax=ax[1], rot=0, color=["#92979b","#b0885f","#47739c"], width=.72)
    ax[1].set(title="Tajikistan: historical benchmark", xlabel="Horizon (years)", ylabel="MAE (GWh)")
    for a in ax:
        a.legend(frameon=False, fontsize=8)
        a.grid(axis="y", color="#e3e6e8")
        a.set_axisbelow(True)
    for ext in ("pdf","png"):
        fig.savefig(FIGURES / f"historical_validation.{ext}", dpi=300)
    plt.close(fig)


def file_hash(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--numerical-only", action="store_true", help="Skip figure export")
    args = parser.parse_args()
    assert file_hash(RAW) == "2bdad46f9a6b7eb07a5b409c1f8e432ecfebcbc35305f9381c1f7995d120174c"
    assert file_hash(PROTOCOL) == "71eac2643f84dc736657a7f81187e280852878ab56963a0ddf6aa0a6e8c937f2"
    _, panels, _ = load_data(RAW)
    register = pd.read_csv(REGISTER, parse_dates=["evidence_date"])
    mc = pd.read_csv(UNCERTAINTY).query("component == 'total'").set_index(
        ["country", "origin", "target_year"], verify_integrity=True)
    rows = pilot(register, panels, mc)
    common = rows[rows.common]
    summary = pd.concat([summarize(common, ["country","method"]).assign(scope="all_targets"),
                         summarize(common[common.add_mid_GWh.gt(0)], ["country","method"]).assign(
                             scope="targets_with_project_increment")])
    tj, tj_summary = tajikistan()
    results = {"PROJECT_TEST_FOLDS": rows, "PROJECT_TEST_SUMMARY": summary, "TAJIKISTAN_FOLDS": tj,
               "TAJIKISTAN_SUMMARY": tj_summary, "CONDITIONAL_GENERATION": sensitivity(panels, register),
               "SOURCE_RECONCILIATION": source_reconciliation(panels["Uzbekistan"])}
    TABLES.mkdir(parents=True, exist_ok=True)
    for name, result in results.items():
        result.to_csv(TABLES / f"{name.lower()}.csv", index=False, float_format="%.10g")
    inputs = (RAW, REGISTER, PROTOCOL, Path(__file__).resolve(), ROOT/"src/renewable/models.py",
              ROOT/"src/renewable/data.py", UNCERTAINTY, MODEL_FOLDS)
    outputs = [TABLES / f"{name.lower()}.csv" for name in results]
    if not args.numerical_only:
        FIGURES.mkdir(parents=True, exist_ok=True)
        make_figure(rows, tj_summary)
        outputs.extend(FIGURES / f"historical_validation.{ext}" for ext in ("png", "pdf"))
    manifest = dict(python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__,
                    matplotlib=matplotlib.__version__, random="no new RNG; archived MC used",
                    inputs={str(p.relative_to(ROOT)): file_hash(p) for p in inputs},
                    outputs={p.relative_to(ROOT).as_posix(): file_hash(p) for p in sorted(outputs)})
    (TABLES/"project_validation_manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")


if __name__ == "__main__":
    main()

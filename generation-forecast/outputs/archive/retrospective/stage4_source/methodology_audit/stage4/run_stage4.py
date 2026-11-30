"""Scientific improvement experiments, input and output verification."""
import hashlib
import json
import logging
from pathlib import Path

from launch_baseline import HERE, ROOT, environment

import numpy as np
import pandas as pd

from experiments import HORIZONS, SEED, direct_bank, interval_validation, model_validation
from renewable.data import hours_k, load_data
from renewable.models import forecast_series
from renewable.uncertainty import make_plan, simulate

RAW = ROOT / "data/raw/ELEC-C_20261019-070746.csv"
BASE = HERE / "baseline_verified"
TAB = BASE / "tables"
MC_SEED = 20261024
MILESTONES = (2030, 2040, 2050)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return pd.read_csv(TAB / f"{name}.csv", float_precision="round_trip")


def write(data, label):
    data.to_csv(HERE / f"STAGE4_{label}.csv", index=False)


def audit_input(raw, panels):
    rows = raw.copy()
    rows["status"] = np.where(rows.value.isna(), "missing_source_value",
                              "numeric_in_verified_export_not_independently_validated")
    write(rows, "SOURCE_OBSERVATIONS")
    raw_pairs = raw.pivot(index=["Country/area", "Technology", "Year"],
                          columns="Data Type", values="value").sort_index()
    checks = []
    for country, panel in panels.items():
        for label, kind in (("Solar photovoltaic", "solar"), ("Onshore wind energy", "wind"),
                            ("solar", "solar"), ("wind", "wind")):
            if label in ("solar", "wind"):
                gen, capacity = panel[f"gen_{kind}"], panel[f"cap_{kind}"]
            else:
                pair = raw_pairs.loc[(country, label)]
                gen, capacity = pair["Electricity Generation (GWh)"], pair["Electrical Installed Capacity (MW)"]
            for year, energy in gen.items():
                c0, c1 = capacity.get(year-1, np.nan), capacity.loc[year]
                midpoint = (c0+c1)/2
                hours = hours_k(year)
                ratio = energy/(midpoint*hours) if midpoint > 0 else np.nan
                if midpoint == 0 and energy > 0:
                    status = "positive_energy_with_zero_endpoint_capacity"
                elif ratio > 1:
                    status = "cf_above_one_under_midpoint"
                elif not np.isfinite([energy, c0, c1]).all():
                    status = "missing_measurement_or_opening_capacity"
                elif midpoint > 0:
                    status = "physically_compatible_under_midpoint"
                else:
                    status = "zero_output_and_capacity_cf_undefined"
                checks.append(dict(country=country, technology=label, year=year,
                                   generation_GWh=energy, opening_MW=c0, closing_MW=c1,
                                   hours=int(hours*1000+0.5), CF_midpoint=ratio,
                                   CF_using_max_endpoint=(energy / (max(c0,c1)*hours)
                                       if np.isfinite([c0,c1]).all() and max(c0,c1) > 0 else np.nan),
                                   required_average_MW_at_CF1=energy/hours, status=status,
                                   commissioning_date="not in export",
                                   endpoint_change=bool(np.isfinite([c0,c1]).all() and c0 != c1),
                                   series_type=("prepared_aggregate" if label in ("solar", "wind")
                                                else "raw_technology")))
    frame = pd.DataFrame(checks)
    key = frame[(frame.country == "Uzbekistan") & (frame.series_type == "raw_technology")
                & (frame.status == "cf_above_one_under_midpoint")]
    assert set(zip(key.technology, key.year)) == {
        ("Solar photovoltaic", 2021), ("Onshore wind energy", 2019),
        ("Onshore wind energy", 2020), ("Onshore wind energy", 2023)}
    write(frame, "CF_AUDIT")


def forecast_comparison(bank, scores, intervals, interval_folds, original):
    direct = bank[bank.origin.eq(2024) & bank.target_year.isin(MILESTONES)]
    final = direct.pivot(index=["country", "model"], columns="target_year", values="forecast")
    base = original[original.year.isin(MILESTONES)].pivot(index="country", columns="year",
                                                         values="central_GWh")
    eligible = bank[bank.origin.between(2011, 2023) & bank.actual.notna()]
    has_prediction = eligible.pivot(index=["country", "origin", "target_year", "horizon"],
                                    columns="model", values="forecast").dropna().reset_index()
    common_intervals = interval_folds.query("method == 'original_mc'").merge(
        has_prediction[["country", "origin", "target_year", "horizon"]],
        on=["country", "origin", "target_year", "horizon"], validate="one_to_one")
    cm = common_intervals.groupby(["country", "horizon"])[["test_covered", "test_score"]].mean()
    rows = []
    for r in scores.itertuples(index=False):
        values = base.loc[r.country] if r.model == "original_mc" else final.loc[r.country, r.model]
        choice = direct[(direct.country == r.country) & (direct.model == r.model)]
        selected = choice.selected_model.dropna().unique().tolist()
        coverage, score = cm.loc[(r.country, r.horizon)] if r.model == "original_mc" else (np.nan, np.nan)
        row = r._asdict()
        row.update(decision=("retained_original" if r.model == "original_mc" else "experimental_not_promoted"),
                   final_selected_model=";".join(selected) or r.model,
                   coverage80=coverage, interval_score80=score,
                   reason=("conditional joint component MC retained; no independently validated replacement"
                           if r.model == "original_mc" else
                           "direct generation benchmark; no independent confirmation and no component output"),
                   **{f"forecast_{y}_GWh": values[y] for y in MILESTONES})
        rows.append(row)
    # Interval-only alternatives reuse the original point and have paired metrics
    # on their available folds rather than the direct models' common grid.
    for r in intervals.query("method != 'original_mc'").itertuples(index=False):
        g = interval_folds.query("country == @r.country and horizon == @r.horizon and method == @r.method")
        e = (g.loc[g.test_score.notna(), "forecast"] - g.loc[g.test_score.notna(), "actual"])
        rows.append(dict(country=r.country, horizon=r.horizon, model=r.method,
                         final_selected_model="original_mc", decision="experimental_not_promoted",
                         n_common=r.n_pairs, MAE=e.abs().mean(), RMSE=np.sqrt(e.pow(2).mean()),
                         bias=e.mean(), coverage80=r.test_covered, interval_score80=r.test_score,
                         matched_original_coverage80=r.base_covered,
                         matched_original_interval_score80=r.base_score,
                         reason="interval-only; same point; score on matched eligible folds; no 2050 calibration",
                         **{f"forecast_{y}_GWh": base.loc[r.country,y] for y in MILESTONES}))
    return pd.DataFrame(rows)


def uzbekistan(panels, original):
    records = read("CANDIDATE_PREDICTIONS")
    plan, _ = make_plan(panels, records, 2024, 2025)
    years = np.arange(2025, 2051)
    # Recreate the bank from original in-memory fits as closely as serialization permits.
    paths, parameters, _ = simulate(panels, records, 2024, years, plan, 2025,
                                    nsim=10000, seed=MC_SEED)
    uz = paths["Uzbekistan"]
    ref = original[original.country.eq("Uzbekistan")].sort_values("year")
    np.testing.assert_allclose(uz["total"].mean(axis=0), ref.central_GWh, atol=.01, rtol=0)
    rows = []
    for i, year in enumerate(years):
        total = uz["total"][:,i]
        for key, arr in uz.items():
            values = arr[:,i]
            lo, mid, hi = np.quantile(values,[.1,.5,.9])
            fraction = (np.cov(values,total,ddof=1)[0,1]/total.var(ddof=1)
                        if key in ("hydro_other", "solar", "wind") and total.var() > 0 else np.nan)
            rows.append(dict(year=year, variable=key, mean=values.mean(), sd=values.std(ddof=1),
                             q10=lo, median=mid, q90=hi,
                             variance_share_including_covariance=fraction,
                             hours=int(hours_k(year)*1000+.5)))
    components = pd.DataFrame(rows)
    shares = components.groupby("year").variance_share_including_covariance.sum()
    np.testing.assert_allclose(shares, 1, atol=1e-12)
    write(components, "UZBEKISTAN_COMPONENTS")
    write(parameters.query("country == 'Uzbekistan'"), "UZBEKISTAN_PARAMETERS")
    # These runs are already produced by the baseline full pipeline using a common seed and N.
    cases = ["base", "capacity_naive", "capacity_drift3", "capacity_damped5_0.9",
             "capacity_damped5_0.98", "commission_at_start", "commission_at_end"]
    cases = read("SENSITIVITY_ANALYSIS").query("country == 'Uzbekistan' and case in @cases")
    case_models = {"base": plan["Uzbekistan"],
                   "commission_at_start": plan["Uzbekistan"], "commission_at_end": plan["Uzbekistan"]}
    for method in ("naive", "drift3", "damped5_0.9", "damped5_0.98"):
        case_models[f"capacity_{method}"] = dict(solar=method, wind=method)
    trajectory = []
    for case, models in case_models.items():
        for tech in ("solar", "wind"):
            series = panels["Uzbekistan"][f"cap_{tech}"].loc[:2025]
            levels = np.r_[series.loc[2025], forecast_series(series, models[tech], years[1:])]
            trajectory.extend(dict(case=case, technology=tech, year=int(year), model=models[tech],
                                   end_year_point_capacity_MW=value)
                              for year, value in zip(years, levels))
    trajectory = pd.DataFrame(trajectory).pivot(index=["case", "year"], columns="technology",
                                                 values="end_year_point_capacity_MW").reset_index()
    trajectory = trajectory.rename(columns={k:f"point_capacity_{k}_MW" for k in ("solar", "wind")})
    write(cases.merge(trajectory, on=["case", "year"], validate="one_to_one"),
          "UZBEKISTAN_SCENARIOS")


def check_baseline():
    """Verify the public checkout's frozen inputs without the private audit tree."""
    hashes = json.loads((HERE / "public_input_sha256.json").read_text())
    for name, expected in hashes.items():
        path = ROOT / name
        if sha(path) != expected:
            raise ValueError(f"Unexpected Stage 4 input digest: {name}")


def main():
    environment()
    check_baseline()
    logging.basicConfig(level=logging.INFO)
    raw, panels, _ = load_data(RAW)
    audit_input(raw, panels)
    issued = read("UNCERTAINTY_PREDICTIONS").query("component == 'total'")
    baseline = issued[issued.horizon.isin(HORIZONS)]
    bank, scores = model_validation(direct_bank(panels), baseline)
    # Signed errors by component show where the summed forecast misses originate.
    component = read("UNCERTAINTY_PREDICTIONS").query("horizon in @HORIZONS")
    decomposition = component.groupby(["country", "component", "horizon"], as_index=False).agg(
        n=("error", "size"), point_bias=("error", "mean"), MAE=("abs_error", "mean"),
        coverage80=("coverage80", "mean"), width80=("width80", "mean"), IS80=("IS80", "mean"))
    write(decomposition, "BIAS_DECOMPOSITION")
    write(bank, "MODEL_FOLDS")
    write(scores, "MODEL_COMPARISON")
    folds, summary = interval_validation(issued)
    write(folds, "INTERVAL_FOLDS")
    write(summary, "INTERVAL_VALIDATION")
    final = read("FORECAST_2025_2050_CORRECTED")
    table = forecast_comparison(bank, scores, summary, folds, final)
    write(table, "FORECAST_COMPARISON")
    uzbekistan(panels, final)
    print("Stage 4 checks PASS: immutable inputs, baseline output contract, common folds, "
          "calibration chronology, anomaly identities, and MC replay.")


if __name__ == "__main__":
    main()

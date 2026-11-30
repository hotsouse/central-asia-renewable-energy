"""Prequential candidates and residual interval experiments fixed in PROTOCOL.md."""
import numpy as np
import pandas as pd

from renewable.models import forecast_series

METHODS = ("naive", "mean", "drift", "linear", "ets_damped", "ar1")
HORIZONS = (1, 3, 5, 10)
KEYS = ["country", "origin", "target_year", "horizon"]
SEED = 20261124
N_RESIDUAL = 8
BOOTSTRAP_PATHS = 4000


def compare_bounds(deltas, origins, horizon):
    """Descriptive paired interval, suppressed for short/gapped samples."""
    block = max(2, horizon)
    if (len(deltas) < 2 * block or not np.all(np.diff(origins) == 1)
            or np.ptp(deltas) < 1e-12):
        return np.nan, np.nan
    rng = np.random.default_rng(SEED)
    n = len(deltas)
    starts = rng.integers(n, size=(2000, (n + block - 1) // block))
    idx = (starts[:, :, None] + np.arange(block)) % n
    return np.quantile(deltas[idx.reshape(2000, -1)[:, :n]].mean(axis=1), [.025, .975])


def direct_bank(panels):
    rows = []
    for country, panel in panels.items():
        s = panel.ren.loc[:2024]
        for origin in range(2007, 2025):
            years = origin + np.array(HORIZONS)
            years = years[years <= 2024] if origin < 2024 else np.arange(2025, 2051)
            for model in METHODS:
                try:
                    values = forecast_series(s.loc[:origin], model, years)
                    error = ""
                except (ValueError, RuntimeError, np.linalg.LinAlgError) as exc:
                    values = np.full(len(years), np.nan)
                    error = str(exc)
                for target, value in zip(years, values):
                    rows.append(dict(country=country, origin=origin, target_year=target,
                                     horizon=target-origin, model=model, forecast=value,
                                     actual=s.get(target, np.nan), failure=error))
    return pd.DataFrame(rows)


def select_direct(country_bank, origin):
    past = country_bank[(country_bank.origin < origin) & (country_bank.target_year <= origin)
                       & (country_bank.target_year > origin - 10)].copy()
    past["loss"] = (past.actual - past.forecast).abs()
    common = past.pivot(index=["origin", "horizon"], columns="model",
                        values="loss").reindex(columns=METHODS).dropna()
    retained = common.groupby(level="horizon").size()
    keep = common.index.get_level_values("horizon").isin(retained[retained >= 3].index)
    common = common.loc[keep]
    if len(common) < 5:
        return "naive", len(common), "insufficient common chronological folds"
    score = common.groupby(level="horizon").mean().mean()
    return score.idxmin(), len(common), "equal horizon weights on common known targets"


def model_validation(bank, baseline):
    nested = []
    for (country, origin), rows in bank.groupby(["country", "origin"]):
        if origin < 2011:
            continue
        winner, n, reason = select_direct(bank[bank.country.eq(country)], origin)
        values = rows[rows.model.eq(winner)].copy()
        fallback = values.forecast.isna()
        if fallback.any():
            candidates = rows[rows.model.eq("naive")].set_index("target_year")
            values.loc[fallback, "forecast"] = values.loc[fallback, "target_year"].map(candidates.forecast)
        values["selected_model"] = np.where(fallback, "naive", winner)
        values["selection_n"] = n
        values["selection_reason"] = reason
        values["model"] = "nested_direct"
        nested.append(values)
    bank = pd.concat([bank, *nested], ignore_index=True)
    m = bank[bank.origin.between(2011, 2023) & bank.actual.notna()]
    actual = baseline[KEYS + ["actual"]]
    m = m.merge(actual, on=KEYS, validate="many_to_one", suffixes=("", "_control"))
    np.testing.assert_allclose(m.actual, m.actual_control)
    all_models = pd.concat([m.drop(columns="actual_control"), baseline.assign(model="original_mc")])
    out = []
    models = ("original_mc", *METHODS, "nested_direct")
    for (country, h), rows in all_models.groupby(["country", "horizon"]):
        p = rows.pivot(index="origin", columns="model", values="forecast").reindex(columns=models)
        common = p.dropna()
        truth = rows.groupby("origin").actual.first().loc[common.index]
        raw = p.sub(rows.groupby("origin").actual.first(), axis=0)
        error = common.sub(truth, axis=0)
        for model in models:
            d = (error[model].abs() - error.original_mc.abs()).to_numpy()
            lo, hi = compare_bounds(d, common.index, h)
            out.append(dict(country=country, horizon=h, model=model,
                            n_expected=len(p), n_available=int(raw[model].count()),
                            n_common=len(common), MAE=error[model].abs().mean(),
                            RMSE=np.sqrt(error[model].pow(2).mean()), bias=error[model].mean(),
                            delta_MAE_vs_MC=d.mean() if len(d) else np.nan,
                            delta_MAE_vs_naive=(error[model].abs()-error.naive.abs()).mean(),
                            descriptive_delta_lo95=lo, descriptive_delta_hi95=hi))
    return bank, pd.DataFrame(out)


def known_errors(issued, origin, horizon):
    return issued[(issued.origin < origin) & (issued.target_year <= origin)
                  & (issued.horizon == horizon)].sort_values("origin")


def residual_bounds(training, origin, horizon, center, method):
    residuals = (training.actual - training.forecast).to_numpy()
    n = len(residuals)
    if n < N_RESIDUAL:
        return np.nan, np.nan, "insufficient known residuals"
    if method == "horizon_residual":
        paths = residuals
    elif method == "iid_residual":
        rng = np.random.default_rng(SEED + origin)
        paths = rng.choice(residuals, size=(BOOTSTRAP_PATHS, horizon)).sum(axis=1)
    elif method == "block2_residual":
        if not np.all(np.diff(training.origin) == 1):
            return np.nan, np.nan, "gapped calibration origins"
        rng = np.random.default_rng(SEED + origin)
        starts = rng.integers(n, size=(BOOTSTRAP_PATHS, (horizon+1)//2))
        indices = (starts[:, :, None] + np.arange(2)) % n
        paths = residuals[indices.reshape(BOOTSTRAP_PATHS, -1)[:, :horizon]].sum(axis=1)
    else:
        raise ValueError(method)
    lo, hi = np.maximum(0, center + np.quantile(paths, [.1, .9]))
    return lo, hi, "available"


def interval_validation(issued):
    rows = []
    methods = ("iid_residual", "block2_residual", "horizon_residual")
    for country, group in issued.groupby("country"):
        for r in group[group.horizon.isin(HORIZONS)].itertuples():
            out = dict(country=country, horizon=r.horizon, origin=r.origin,
                       target_year=r.target_year, actual=r.actual, forecast=r.forecast,
                       base_lo=r.lo80, base_hi=r.hi80)
            rows.append(dict(out, method="original_mc", lo=r.lo80, hi=r.hi80,
                             n_calibration=0, last_known_target=np.nan, status="available"))
            for method in methods:
                train = known_errors(group, r.origin, r.horizon if method == "horizon_residual" else 1)
                lo, hi, status = residual_bounds(train, r.origin, r.horizon, r.forecast, method)
                rows.append(dict(out, method=method, lo=lo, hi=hi, n_calibration=len(train),
                                 last_known_target=train.target_year.max(), status=status))
    folds = pd.DataFrame(rows)
    assert not (folds.last_known_target > folds.origin).any()
    tol = folds.actual.abs().clip(lower=1) * 1e-10
    for name, lo, hi in (("base", folds.base_lo, folds.base_hi), ("test", folds.lo, folds.hi)):
        above, below = folds.actual-hi, lo-folds.actual
        folds[name+"_width"] = hi-lo
        folds[name+"_score"] = hi-lo+10*(above.clip(lower=0)+below.clip(lower=0))
        folds[name+"_miss_above"] = (above > tol).where(hi.notna())
        folds[name+"_miss_below"] = (below > tol).where(hi.notna())
        folds[name+"_covered"] = ((above <= tol) & (below <= tol)).where(hi.notna())
        folds[name+"_bias_midpoint"] = (lo+hi)/2-folds.actual
    summary = []
    for (c, h, method), g in folds.groupby(["country", "horizon", "method"]):
        q = g[g.test_score.notna()].sort_values("origin")
        delta = q.test_score-q.base_score
        lo, hi = compare_bounds(delta.to_numpy(), q.origin.to_numpy(), h)
        vals = [f"{who}_{metric}" for who in ("base", "test")
                for metric in ("width", "score", "miss_above", "miss_below", "covered", "bias_midpoint")]
        summary.append(dict(country=c, horizon=h, method=method, issued=len(g), n_pairs=len(q),
                            baseline_total_hits=int(g.base_covered.sum()),
                            delta_IS=delta.mean(), delta_IS_descriptive_lo95=lo,
                            delta_IS_descriptive_hi95=hi, point_bias=(q.forecast-q.actual).mean(),
                            **{k: q[k].mean() for k in vals}))
    return folds, pd.DataFrame(summary)

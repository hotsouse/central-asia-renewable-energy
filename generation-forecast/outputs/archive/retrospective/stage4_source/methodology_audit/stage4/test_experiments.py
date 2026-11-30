import numpy as np
import pandas as pd

from launch_baseline import environment
from experiments import (METHODS, compare_bounds, interval_validation, known_errors,
                         residual_bounds, select_direct)


def issued_folds():
    origin = np.arange(2000, 2013)
    return pd.DataFrame(dict(country="test", origin=origin, target_year=origin+1,
                             horizon=1, actual=100 + origin % 5, forecast=101,
                             lo80=99, hi80=103))


def test_environment_matches_lock():
    assert environment()["packages"]["numpy"] == np.__version__


def test_known_errors_exclude_unobserved_long_horizon_and_current_origin():
    issued = issued_folds().assign(horizon=3, target_year=lambda d: d.origin+3)
    history = known_errors(issued, 2010, 3)
    assert history.origin.max() == 2007 and history.target_year.max() == 2010


def test_future_actual_cannot_alter_previous_intervals():
    issued = issued_folds()
    original, _ = interval_validation(issued)
    changed = issued.copy()
    changed.loc[changed.target_year > 2010, "actual"] += 100_000
    verified, _ = interval_validation(changed)
    fields = ["lo", "hi", "n_calibration", "last_known_target"]
    mask = original.origin <= 2010
    pd.testing.assert_frame_equal(original.loc[mask, fields], verified.loc[mask, fields])


def test_residual_availability_and_reproducibility():
    short = issued_folds().iloc[:7]
    assert np.isnan(residual_bounds(short, 2010, 5, 100, "iid_residual")[0])
    exact = issued_folds().iloc[:8]
    a = residual_bounds(exact, 2010, 5, 100, "block2_residual")
    assert a == residual_bounds(exact, 2010, 5, 100, "block2_residual")
    assert a[0] <= a[1] and a[2] == "available"
    gapped = issued_folds().iloc[:9].drop(index=3)
    assert residual_bounds(gapped, 2010, 5, 100, "block2_residual")[2] == "gapped calibration origins"


def test_degenerate_or_gapped_pair_bounds_are_unavailable():
    assert np.isnan(compare_bounds(np.arange(4), np.arange(4), 10)).all()
    assert np.isnan(compare_bounds(np.arange(4), [0, 1, 3, 4], 1)).all()
    assert np.isnan(compare_bounds(np.zeros(4), np.arange(4), 1)).all()
    assert np.isfinite(compare_bounds(np.arange(4), np.arange(4), 1)).all()


def test_nested_selection_does_not_use_unseen_targets():
    rows = []
    for origin in range(2000, 2010):
        for model in METHODS:
            rows.append(dict(origin=origin, target_year=origin+1, horizon=1,
                             model=model, actual=10, forecast=11 if model == "drift" else 30))
    bank = pd.DataFrame(rows)
    choice = select_direct(bank, 2007)
    bank.loc[bank.target_year > 2007, "actual"] = 30
    assert choice == select_direct(bank, 2007)
    assert choice[:2] == ("drift", 7)
    assert select_direct(bank, 2003)[0] == "naive"

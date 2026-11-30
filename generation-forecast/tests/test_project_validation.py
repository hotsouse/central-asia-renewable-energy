import numpy as np
import pandas as pd

from project_validation import UNCERTAINTY, RAW, REGISTER, factor, load_data, pilot, tajikistan


def test_commissioning_exposure():
    assert [factor(2024, year) for year in (2023, 2024, 2025)] == [0, .5, 1]
    assert factor(2024, 2024, 0) == 0
    assert factor(2024, 2024, 1) == 1


def test_pilot_excludes_future_observations_and_confirmations():
    _, panels, _ = load_data(RAW)
    register = pd.read_csv(REGISTER, parse_dates=["evidence_date"])
    mc = pd.read_csv(UNCERTAINTY).query("component == 'total'").set_index(
        ["country", "origin", "target_year"], verify_integrity=True)
    origin = 2020
    a = pilot(register, panels, mc)
    assert len(a) == 24 and a.common.all()
    register.loc[register.role.eq("outcome_check"), "actual_year"] = 2099
    panels["Uzbekistan"].loc[2021:, ["ren","gen_solar"]] += 20000
    b = pilot(register, panels, mc)
    mask = a.origin == origin
    np.testing.assert_array_equal(a.loc[mask,"predicted_GWh"], b.loc[mask,"predicted_GWh"])
    assert not a.loc[mask,"actual_GWh"].equals(b.loc[mask,"actual_GWh"])


def test_tajikistan_matched_sample():
    _, summary = tajikistan()
    assert dict(summary.groupby("horizon").n.first()) == {1:13, 3:11}
    p = summary.pivot(index="horizon", columns="method", values="MAE_GWh")
    assert (p.Drift < p.Naive).all() and (p.Drift < p["Stage 4 MC"]).all()

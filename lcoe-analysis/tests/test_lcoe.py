import math
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import lcoe_model as model
from reproduce import validate_inputs


class LcoeTests(unittest.TestCase):
    def setUp(self):
        self.inputs = pd.read_csv(model.INPUTS)

    def test_undiscounted_cost_and_units(self):
        # 1 kW at 50% produces 4.38 MWh in one model year.
        self.assertAlmostEqual(model.calculate_lcoe(100, 20, .5, 0, 1, 0), 120 / 4.38)

    def test_discounted_cost_and_degraded_generation(self):
        expected = (100 + 20 / 1.1 + 20 / 1.1**2) / (4.38 / 1.1 + 4.38 * .9 / 1.1**2)
        self.assertAlmostEqual(model.calculate_lcoe(100, 20, .5, .1, 2, .1), expected)

    def test_seed_and_parameterization(self):
        for row in self.inputs.to_dict("records"):
            seed = int(row["MC_Seed"])
            rng = np.random.default_rng(seed)
            n = 10_000
            z = 1.6448536269514722
            lo, hi = row["CAPEX_P05_USD_kW"], row["CAPEX_P95_USD_kW"]
            center = math.log(math.sqrt(lo * hi))
            width = math.log(hi / lo) / (2 * z)
            np.testing.assert_allclose(np.exp(center + width * np.array([-z, z])), [lo, hi])
            capex = rng.lognormal(center, width, n)
            lo, hi = row["Capacity_Factor_P05"], row["Capacity_Factor_P95"]
            raw_cf = rng.normal((lo + hi) / 2, (hi - lo) / (2 * z), n)
            cf = np.clip(raw_cf, .05, .70)
            self.assertTrue(np.all((cf >= .05) & (cf <= .70)))
            opex = rng.uniform(.75 * row["OPEX_USD_kW_yr"], 1.25 * row["OPEX_USD_kW_yr"], n)
            rates = rng.uniform(.04, .12, n)
            years = np.arange(1, row["Lifetime_yr"] + 1)
            discount = (1 + rates[:, None]) ** -years
            energy = 8.76 * cf[:, None] * (1 - row["Degradation"]) ** (years - 1)
            expected = (capex + opex * discount.sum(axis=1)) / (energy * discount).sum(axis=1)
            observed = model.simulate_lcoe(row)
            pd.testing.assert_frame_equal(observed, model.simulate_lcoe(row))
            np.testing.assert_allclose(observed["LCOE_USD_MWh"], expected, atol=1e-10, rtol=0)

    def test_frozen_summary(self):
        tables = ROOT / "outputs" / "tables"
        summary = pd.read_csv(tables / "lcoe_monte_carlo_summary.csv").set_index("Technology")
        for row in self.inputs.to_dict("records"):
            name = row["Technology"]
            actual = model.simulate_lcoe(row)["LCOE_USD_MWh"]
            computed = [actual.mean(), actual.std(), actual.min(), actual.max(),
                        *actual.quantile([.05, .5, .95])]
            np.testing.assert_allclose(computed, summary.loc[name], atol=1e-10, rtol=0)

    def test_invalid_or_missing_inputs(self):
        validate_inputs(model.INPUTS)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "inputs.csv"
            with self.assertRaises(FileNotFoundError):
                validate_inputs(path)
            for column, value in [("Capacity_Factor", 1.1), ("Lifetime_yr", 1.5),
                                  ("CAPEX_P05_USD_kW", 9999), ("WACC", float("nan"))]:
                with self.subTest(column=column):
                    self.inputs.assign(**{column: value}).to_csv(path, index=False)
                    with self.assertRaises(ValueError):
                        validate_inputs(path)
            self.inputs.drop(columns="Degradation").to_csv(path, index=False)
            with self.assertRaises(ValueError):
                validate_inputs(path)


if __name__ == "__main__":
    unittest.main()

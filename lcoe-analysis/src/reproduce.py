"""Validate the input schema and rebuild the archived model in a new directory."""
import argparse
import math
from pathlib import Path

import pandas as pd

import lcoe_model as model


BOUNDS = {
    "CAPEX_USD_kW": lambda x: x > 0,
    "OPEX_USD_kW_yr": lambda x: x >= 0,
    "Capacity_Factor": lambda x: 0 < x <= 1,
    "WACC": lambda x: 0 <= x < 1,
    "Lifetime_yr": lambda x: x > 0 and x == int(x),
    "Degradation": lambda x: 0 <= x < 1,
    "IRENA_2024_Global_LCOE_USD_MWh": lambda x: x > 0,
    "CAPEX_P05_USD_kW": lambda x: x > 0,
    "CAPEX_P95_USD_kW": lambda x: x > 0,
    "Capacity_Factor_P05": lambda x: 0 < x <= 1,
    "Capacity_Factor_P95": lambda x: 0 < x <= 1,
    "MC_Seed": lambda x: x >= 0 and x == int(x),
}


def validate_inputs(path):
    data = pd.read_csv(path)
    if set(data.columns) != {"Technology", *BOUNDS}:
        raise ValueError("Input columns differ from the reference schema")
    if sorted(data["Technology"].fillna("")) != sorted(model.TECHNOLOGY_ORDER):
        raise ValueError("Input must contain one row for each reference technology")
    for row in data.to_dict("records"):
        for key, valid in BOUNDS.items():
            value = pd.to_numeric(row[key], errors="coerce")
            if not math.isfinite(value) or not valid(value):
                raise ValueError(f"{row['Technology']}: invalid {key}")
        if not row["CAPEX_P05_USD_kW"] < row["CAPEX_P95_USD_kW"]:
            raise ValueError("CAPEX quantile anchors must be increasing")
        if not row["Capacity_Factor_P05"] < row["Capacity_Factor_P95"]:
            raise ValueError("Capacity-factor quantile anchors must be increasing")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("rebuild"),
                        help="new directory for generated tables and figures")
    args = parser.parse_args()
    validate_inputs(model.INPUTS)
    args.output.mkdir(parents=True, exist_ok=False)
    model.PROCESSED = args.output / "tables"
    model.FIGURES = args.output / "figures"
    model.main()


if __name__ == "__main__":
    main()

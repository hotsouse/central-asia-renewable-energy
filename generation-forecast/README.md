# Renewable electricity forecasting replication package

This repository reproduces the December 2026 computational release for five Central Asian countries. It contains the exact source extract, frozen benchmark inputs, code, tests and reference outputs. Start with `outputs/tables/generation_forecast.csv` for annual forecasts, or `outputs/tables/backtest_results.csv` for historical error summaries.

## Research question and scope

The statistical framework estimates what annual domestic renewable electricity generation could look like if historical capacity and utilization patterns continued under the fitted models. Its companion project scenarios evaluate the consequences of specified project delivery and policy conditions using later national evidence. Both include large hydro and share the same IRENASTAT extract. The statistical release is `primary-2026-12-01-macos-arm64`. [Cross-model comparison](../docs/forecast-comparison.md)

## Data and preprocessing

The primary input is the International Renewable Energy Agency (IRENA) IRENASTAT electricity statistics extract `data/raw/ELEC-C_20261019-070746.csv`. Its title is *Electricity statistics by Country/area, Technology, Data Type, Grid connection and Year*. The filename encodes 19 October 2026 at 07:07:46. The export supplies no timezone, download log or cell-level publication vintage, so the filename is a snapshot identifier. The file has 6,760 data records, keyed by country/area, technology, data type, grid connection and calendar year. It includes Kazakhstan, Kyrgyzstan, Tajikistan, Turkmenistan and Uzbekistan, 26 technology labels and grid category `All`. The panel spans 2000–2025, with reported generation (GWh) through 2024 and capacity (MW) through 2025. [IRENASTAT download and query tool](https://www.irena.org/Data/Downloads/IRENASTAT)

`src/renewable/data.py` skips the title and blank line, parses `..` as missing, and checks key uniqueness, country coverage, grid scope, units and nonnegativity. It computes the same-year balance between Total Renewable and the sum of reported renewable categories. A missing component can receive a working zero when the absolute balance residual is at most 0.021 in the relevant units. For capacity, same-year generation above 0.021 prevents the inference. The raw extract retains its original markers. The audit records inferred zeros, unresolved gaps, repeated values and discrepancies. Kazakhstan's 2022 hydro classifications are flagged and retained as reported. Implied capacity factors use the mean of consecutive year-end capacities with calendar-year hours. The code flags inconsistent ratios and excludes them from capacity-factor fitting.

Prepared variables include `ren` and `nonren` (source generation aggregates), `cap_ren` (source renewable capacity), `gen_solar` and `cap_solar` (photovoltaic plus solar thermal), and `gen_wind` and `cap_wind` (onshore plus offshore). `hydro_other` is total renewable generation less solar and wind. `cap_hydro_other` sums the other renewable capacity categories. The `cf_*` fields are implied utilization ratios. [Input and output map](docs/artifacts.md)

## Forecasting workflow

The primary launcher prepares country-year panels, fits and scores candidate models, selects at each historical origin, and simulates generation with explicit capacity and generation cutoffs. Calibration and sensitivity diagnostics run afterward. The [forecasting implementation guide](docs/forecast_methods.md) traces these stages through the code, tables, and figure exports and explains how to reproduce them independently.

### Capacity, simulation and validation

The selector scores rolling-origin generation errors at one-, three-, five- and ten-year horizons. It favours candidates within one paired block standard error of the lowest-error model according to the documented priority order. The simulation models hydro and other renewable generation directly. It projects solar and wind capacity, blends adjacent year-end capacities for commissioning exposure, and multiplies by simulated utilization and calendar-year hours. When eligible local utilization records are insufficient, the code pools observations from the same historical cutoff. The final run uses 10,000 joint paths, models capacity and utilization with physical support, and aggregates energy within each path before calculating quantiles.

Historical validation ends at ten-year horizons. The pointwise 80% and 95% simulation intervals have no established coverage through 2050. Capacity trend, retirement, commissioning and utilization sensitivities diagnose structural dependence. The model does not impose a future demand, transmission, curtailment or investment constraint. The project scenario labels, including High Ambition, impose no bound on the statistical distribution. [Implementation and assumptions](docs/forecast_methods.md) · [Structural sensitivity results](outputs/tables/sensitivity_analysis.csv)

## Publication reference

The publication reference is `primary-2026-12-01-macos-arm64`. The candidate bank contains 37,205 forecasts. The final run uses 10,000 simulation paths and 2,000 per outer origin, with base seed `20261024`. The following one-year outer rolling-origin RMSE values for total renewable generation are rounded to one decimal from the reference CSV. [Run manifest](outputs/tables/run_manifest.json) · [Backtest results](outputs/tables/backtest_results.csv) · [Fit notes](docs/fit_notes.md)

| Country | Selected RMSE (GWh) | Naive RMSE (GWh) |
| --- | ---: | ---: |
| Kazakhstan | 1,586.2 | 1,296.8 |
| Kyrgyzstan | 1,208.2 | 1,135.0 |
| Tajikistan | 587.0 | 606.6 |
| Turkmenistan | 0.1 | 0.1 |
| Uzbekistan | 1,870.4 | 1,773.0 |

The forecast figures use the same saved annual forecast and prepared history. [Annual forecast](outputs/tables/generation_forecast.csv) · [Component figure](outputs/figures/figure_3.pdf) · [Total-generation figure](outputs/figures/figure_s1.pdf)

## Run and verify

Use a separate working copy. The checked reference uses macOS 26.6 build 25G72 on arm64, Python 3.12.14 and Accelerate BLAS/LAPACK. `requirements.txt` pins the Python distributions. The [environment specification](docs/reference_environment.json) records the build, native binary hashes, support package versions and runtime settings. A fresh installation of the same package versions may use different binaries. Check their hashes for an exact rerun. The authors retain the reference runtime separately.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python -B -m pytest -q -p no:cacheprovider tests
```

With the pinned interpreter available as `python`, run the following from the working copy. The command replaces derived tables there. Preserve an untouched copy of the supplied output files for comparison.

```sh
PYTHON="$(command -v python)"
runspace="$(mktemp -d)"
mkdir -p "$runspace/home" "$runspace/mpl"
env -i PATH=/usr/bin:/bin HOME="$runspace/home" TMPDIR=/tmp \
  LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8 TZ=UTC PYTHONHASHSEED=0 \
  PYTHONDONTWRITEBYTECODE=1 MPLCONFIGDIR="$runspace/mpl" MPLBACKEND=Agg \
  VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
  MKL_NUM_THREADS=1 "$PYTHON" -B src/run_all.py --numerical-only
```

To check the numerical results, run `python -B src/verify_outputs.py /path/to/reference/outputs outputs --save verification.json` in the working copy. It compares table contents and bytes. Separately compare `data/processed/prepared_data.csv` to the reference using `shasum -a 256`. The [reference manifest](docs/reference_run.json) records both independent runs. The English-only packaging changes the protocol identity recorded by a fresh Stage 5 manifest. The supplied manifests retain their original provenance.

To render the two forecast figures, use `python -B src/figure_3.py --font-file "$FONT_FILE"` and `python -B src/figure_s1.py --font-file "$FONT_FILE"`. Set `FONT_FILE` to a licensed Times New Roman Bold file. Numeric runs need no proprietary font. Run `python -B src/project_validation.py` for the separate project validation figure. The supplied PNG/PDF pairs are available in `outputs/figures/`.

## Repository map and limits

`src/run_all.py` coordinates preparation, fitting, rolling-origin evaluation, calibration, sensitivity tables and checks. The `src/renewable/` modules implement data loading, candidate fitting, chronological selection, simulation and diagnostics. `src/project_validation.py` reads the dated project register and two frozen comparison files. The four [retrospective Stage 4 result tables](outputs/archive/retrospective/) document the historical comparison. The active forecast and Stage 5 use the frozen inputs in `data/inputs/`. [Historical Stage 4 reproduction instructions](https://github.com/hotsouse/central-asia-renewable-energy/tree/784d893a7752581b50b2d3841176e13edf66172c/generation-forecast/outputs/archive/retrospective/) See the [artifact inventory](docs/artifacts.md), [fit notes](docs/fit_notes.md) and [figure inventory](docs/figures.md).

The available export does not reconstruct historical data-release dates. Optimizer convergence and exact values can vary across numerical builds, and the historical benchmark retains its original convergence handling. Forecast bands are conditional on the fitted simulation and its inputs. Historical checks do not establish calibration to 2050.

**Data attribution and reuse.** Source and copyright holder for the original export is the International Renewable Energy Agency (IRENA), © IRENA. IRENA's terms permit attributed non-commercial sharing of its platform content subject to the applicable exceptions, publication notices and third-party restrictions. The project register cites the source of each factual record. No repository-wide license is assigned. [IRENA terms and conditions](https://www.irena.org/terms-and-conditions)

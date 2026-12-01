# Levelized cost of electricity for solar PV and onshore wind

This analysis compares the plant-level generation costs of illustrative new utility-scale solar PV and onshore wind projects under common modelling conventions. The inputs use global technology summaries from IRENA’s 2024 newly commissioned project cohort and explicit scenario assumptions. The calculations have no country index or country resource adjustment. The results provide economic context for the Central Asian study, while national project costs, national financing conditions and deployment feasibility require additional evidence.

## Reference results

All values are in USD/MWh on an intended constant-2024-USD basis. The wind O&M assumption has an unverified source price year and is treated as 2024 USD in the calculation.

| Technology | Reference at 8% | Simulated mean | Median | P05 | P95 | Simulated min–max | IRENA global weighted mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Utility-scale solar PV | 53.18 | 74.39 | 67.73 | 35.62 | 134.89 | 15.06–414.63 | 43.00 |
| Onshore wind | 45.50 | 49.30 | 44.56 | 24.79 | 89.42 | 14.23–505.70 | 34.00 |

Wind has lower point, mean and median costs under these inputs. The central intervals overlap, and each simulated mean exceeds the corresponding IRENA benchmark by 31.39 and 15.30 USD/MWh, respectively. The benchmark is a capacity-weighted result from a different project mix, cost and performance treatment, and financing assumptions. These gaps measure differences between modelling setups. The comparison covers two generating technologies at plant level and cannot establish competitiveness with other generation options, system value, or investment viability.

[Reference calculation](outputs/tables/lcoe_reference_calculation.csv) · [Simulation summary](outputs/tables/lcoe_monte_carlo_summary.csv) · [Archived boxplot PNG](outputs/figures/Figure_5_modelled_LCOE.png)

## Calculation and inputs

The model divides the present value of upfront investment and annual operating costs by the present value of lifetime electricity output from 1 kW of installed capacity. Year-end operating costs and generation receive the same annual discount factor. The reference case uses 8% for both technologies to standardize financing across the comparison. It is a real-equivalent scenario rate under the constant-price convention, with no independent calibration to observed national WACC. In the simulation, each draw has its own annual rate from 4% to 12%.

The input CSV records published global point values and marginal percentile anchors alongside author assumptions in two rows, using fractions for rates and capacity factors and USD/MWh for benchmark output. The code reads these fields directly. No project database, spatial processing, currency conversion or inflation adjustment runs during reproduction. IRENA is the source and copyright holder for the report-derived statistics. [Frozen inputs](data/inputs/lcoe_model_inputs.csv) · [IRENA (2025), Renewable power generation costs in 2024](https://www.irena.org/-/media/Files/IRENA/Agency/Publication/2025/Jul/IRENA_TEC_RPGC_in_2024_2025.pdf)

| Parameter | Unit | Solar PV | Onshore wind | Source and role |
| --- | --- | ---: | ---: | --- |
| Installed capital cost | 2024 USD/kW | 691 | 1,041 | IRENA Table S1, p. 15. Global weighted point reference, charged at year zero. |
| CAPEX P05 and P95 | 2024 USD/kW | 489, 1,610 | 727, 2,110 | IRENA pp. 92 and 69. Published marginal anchors used to fit each lognormal. |
| Annual fixed O&M | USD/kW-year | 13.1 | 38.0 | PV matches IRENA p. 100 global all-in O&M. Wind is an author input with undocumented source and price year. Flat annual cost in the point case. |
| O&M distribution | USD/kW-year | U(9.825, 16.375) | U(28.5, 47.5) | Author-defined uniform range from 75% to 125% of the point O&M input. |
| Capacity factor | fraction | 0.174 | 0.34 | IRENA Table 3.2, p. 99, and Figure 2.10, p. 75. Global weighted point reference for first-year output. |
| CF P05 and P95 | fraction | 0.115, 0.226 | 0.24, 0.56 | Same IRENA sources as for point CF. Fit a normal distribution to each published marginal pair. |
| Clipping bounds | fraction | 0.05–0.70 | 0.05–0.70 | Author-defined model bounds on sampled CF. |
| Annual discount rate | fraction | 0.08 or U(0.04, 0.12) | 0.08 or U(0.04, 0.12) | Common reference rate and author-defined simulation range. |
| Lifetime | years | 25 | 25 | Fixed author assumption in both calculations. |
| Annual degradation | fraction | 0.005 | 0 | Fixed author assumption applied to generation from year two. |
| Model year | hours | 8,760 | 8,760 | Constant model-year convention. |
| Monte Carlo draws and seed | count, integer | 10,000, 142 | 10,000, 242 | Fixed independently seeded simulation streams. |
| Global LCOE benchmark | 2024 USD/MWh | 43 | 34 | IRENA Table S1, p. 15, converted from USD/kWh. Used only for comparison. |

Variable O&M, fuel, phased construction, explicit replacements, decommissioning, residual value, taxes and subsidies are outside the cash-flow specification. [Governing equations and units](docs/lcoe_methods.md#discounted-cash-flow) · [Input provenance and financial basis](docs/lcoe_methods.md#provenance-and-price-basis)

## Simulation and interpretation

The simulation draws CAPEX, O&M, capacity factor and the rate independently within each technology. The lognormal imposes positive CAPEX and allows a right tail. The capacity-factor normal uses the two published anchors, with outlying draws clipped to the specified bounds. Uniform O&M and financing distributions use scenario ranges without fitting project records. The sensitivity of the results to the joint distribution, especially any CAPEX–capacity factor dependence, limits their empirical interpretation.

The box spans P25–P75. The middle line and diamond show the median and arithmetic mean. Whiskers use the most extreme sampled values inside the P05–P95 thresholds. Dashed markers denote IRENA global benchmarks. The percentiles describe the simulated spread induced by the chosen inputs. They have no demonstrated coverage for a national project population or a true technology cost. [Sampling equations and figure conventions](docs/lcoe_methods.md#simulation-and-reporting) · [Sensitivity and convergence](docs/lcoe_methods.md#sensitivity-and-convergence)

## Reproduce and verify

The two clean verification runs used CPython 3.12.14, macOS arm64, the dependency versions in [requirements.txt](requirements.txt), the Agg backend and locally installed Times New Roman Bold. From the module directory, with Python 3.12 and the font installed for matching figure rendering:

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
MPLBACKEND=Agg MPLCONFIGDIR="$PWD/.venv/mplconfig" python src/reproduce.py --output rebuild
MPLBACKEND=Agg MPLCONFIGDIR="$PWD/.venv/mplconfig" python -m unittest discover -s tests -v
```

Choose a fresh output directory on each run. The complete draw table is generated at `rebuild/tables/lcoe_monte_carlo_samples.csv` using the pinned dependencies and per-technology seeds. The reference manifest records hashes and the verified numerical agreement with the archived draws. The entry point validates the archived input and directs the original model to the new output directory. During verification, all 20,000 draws agreed with the frozen sample within 4 × 10⁻¹³ USD/MWh. The two clean runs produced byte-identical CSV files to each other, and both regenerated primary PNGs matched the archived RGB pixels. File hashes differ from the original CSV and image exports. Font substitution can change the layout on other systems. [Reference environment and artifact checks](docs/reference_run.json)

## Relationship to the forecasting frameworks

The [statistical forecast](../generation-forecast/README.md) projects annual national electricity generation from historical data and fitted capacity and utilization models. The [project scenarios](../project-scenarios/README.md) estimate annual generation under specified asset and policy pathways, using design output or historical yields. Both use IRENASTAT electricity statistics, a different source from the IRENA cost report used here. Neither consumes these LCOE outputs or uses them to select generation, capacity or projects. Technology labels overlap partly, while the cost analysis treats utility-scale PV and onshore wind as standalone new-project archetypes. [Cross-module methods](docs/lcoe_methods.md#relationship-to-generation-models)

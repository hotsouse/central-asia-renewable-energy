# LCOE methods and verification

## Discounted cash flow

The calculation represents one kW of installed generation capacity. Let `I₀` be the installed cost in USD/kW at commissioning, `O` the fixed annual O&M in USD per kW-year, `r` the annual discount rate as a fraction, `T` the number of operating years, `f` the first-year capacity factor and `d` the fractional annual reduction in output. For an operating year `t` from 1 to `T`, the calculation is

```text
E(t) = 8760 × f × (1 − d)^(t − 1)                   [kWh/kW in operating year t]
PV(cost) = I₀ + Σ[t=1…T] O/(1 + r)^t               [USD/kW]
PV(energy) = Σ[t=1…T] E(t)/(1 + r)^t                [kWh/kW]
LCOE = 1000 × PV(cost)/PV(energy)                    [USD/MWh]
```

O&M is one annual payment per operating year on the nameplate basis, so degradation affects the denominator and leaves O&M unchanged. At first operation the model uses the full initial capacity factor. For wind, output is constant over the model life. Multiplying the ratio by 1,000 converts USD/kWh to USD/MWh. The code charges full CAPEX once and adds annual fixed O&M once per year. There is no financing cash-flow line in addition to discounting. The cost structure contains no separate variable cost or allowances for component replacement and terminal flows. It describes generator costs with no separate accounting for transmission, balancing, curtailment, storage, power value by hour or other system costs. It has no explicit AC/DC capacity conversion, so all costs and energy are interpreted on the same assumed nameplate basis.

## Provenance and price basis

The [parameter table](../README.md#calculation-and-inputs) identifies all material values. The study uses IRENA (2025), *Renewable power generation costs in 2024*, International Renewable Energy Agency, Abu Dhabi. Table S1 gives global weighted costs and benchmark LCOE. The technology chapters give the marginal endpoints and the more precise PV point capacity factor. The reproducible CSV transcribes these figures and the modelling assumptions. The underlying IRENA project records were not used. The report’s Annex III, p. 215, lists the five Central Asian countries in its Asia grouping. That grouping does not identify where any particular project contributing to the global statistics was built. The global aggregates and the report's regional categories cannot be read as observations for the five countries. Chapter 1 and Annex I document IRENA's own financing treatment, including use of its country- and technology-sensitive WACC benchmark tool. [Source report, including copyright notice on p. 2](https://www.irena.org/-/media/Files/IRENA/Agency/Publication/2025/Jul/IRENA_TEC_RPGC_in_2024_2025.pdf)

The solar O&M input matches the IRENA global all-in O&M statistic. Its p. 100 footnote 34 separately describes the OECD and non-OECD O&M assumptions IRENA used for its benchmark calculation. The wind fixed O&M input of 38.0 USD/kW-year is an author assumption. Its original source, derivation and price year are undocumented. The calculation treats it as 2024 USD/kW-year for consistency with the other inputs. The model performs no currency conversion or inflation indexing. Treating O&M and CAPEX as level real costs provides the basis for interpreting the scenario discount rate as real-equivalent. There is no nominal cash-flow calculation. A common 8% point rate makes the two inputs comparable under standardized financing without reflecting the profitability or capital costs of individual investments.

## Simulation and reporting

The fixed CSV inputs are read in solar-then-wind order. Each technology uses NumPy `default_rng` (PCG64), initialized with its own seed. A draw batch samples CAPEX, then capacity factor, then fixed O&M and then the discount rate, in separate vector calls. Lifetime and annual degradation remain at the point values. The model assumes independence among the four varied parameters. It uses no simulated project pairs, fitted covariance, or common macroeconomic financing shock.

For the standard-normal quantiles `z₀.₀₅ = −1.64485362695` and `z₀.₉₅ = 1.64485362695`, define `Δz = z₀.₉₅ − z₀.₀₅`. Given positive CAPEX anchors `a` and `b`, the lognormal has log-location `(ln(a) + ln(b))/2` and log-scale `(ln(b) − ln(a))/Δz`. Given capacity-factor anchors `l` and `h`, the unbounded normal has mean `(l + h)/2` and standard deviation `(h − l)/Δz`. Clipping to [0.05, 0.70] moves probability mass to the bounds. The positive CAPEX distribution has no upper cap. The fitted wind capacity-factor midpoint is 0.40 while its IRENA weighted point value is 0.34. The simulated CAPEX medians are about 887 and 1,239 USD/kW for PV and wind, above both deterministic capital costs. The point reference therefore answers a different question from the simulation mean or median. Matching two marginal quantiles cannot validate the fitted tails or the joint distribution.

The rebuild generates a scratch CSV with each technology's LCOE in draw order. The published reference artifacts include the frozen summary and the manifest's record of the draw-level comparison. The summary reports the arithmetic mean, sample standard deviation (divisor `n − 1`), realized extrema and linear sample quantiles. A quantile at probability `p` interpolates between the ordered draws at the adjacent indices around `p(n − 1)` with zero-based indexing. The boxplot shows the middle 50% by those quartiles. With the Matplotlib percentile-whisker option, whiskers terminate at sampled values inside the nominal P05–P95 limits. The greatest gap from the exact interpolated threshold is 0.00561 USD/MWh. The figure suppresses outlier symbols, while the numerical summary includes all draws. The point calculation and IRENA markers are distinct. The dashed markers are 43 USD/MWh for PV and 34 USD/MWh for wind. All statistics are conditional on the chosen parameterization.

## Sensitivity and convergence

The following audit changes one deterministic input at a time, starting from the frozen point calculation. Values are USD/MWh and entries follow each input’s listed order.

| Change | PV | Wind |
| --- | --- | --- |
| Discount rates of 4%, 8%, 12% | 39.52, 53.18, 68.66 | 35.13, 45.50, 57.32 |
| CAPEX at 80% and 120% of point | 44.34, 62.03 | 38.95, 52.05 |
| O&M at 75% and 125% of point | 50.95, 55.42 | 42.31, 48.69 |
| CF at 90% and 110% of point | 59.09, 48.35 | 50.56, 41.36 |
| Lifetime of 20 and 30 years | 56.71, 51.13 | 48.36, 43.81 |
| Annual degradation of 0% and 1% | 51.06, 55.34 | 45.50, 49.31 |

In the reference draw sets, clipping affected 2 PV and 8 wind draws. Holding the annual discount rate at 8% on those same draws gives means of 74.02 and 49.05 USD/MWh, with P95 decreasing to 127.31 and 86.25 USD/MWh. Holding CF at the respective deterministic values changes the means to 69.86 and 54.02 USD/MWh. As a dependence stress test, pairing the existing CAPEX and capacity-factor draws by equal ranks yields P95s of 95.68 and 58.42 USD/MWh. Pairing them by reverse ranks yields 173.36 and 116.14 USD/MWh. These are extreme constructed dependence cases. There is no empirical estimate of a CAPEX–CF relationship in the files.

At 10,000 draws the mean Monte Carlo standard errors are 0.33 and 0.22 USD/MWh for PV and wind, calculated as the sample standard deviation divided by the square root of the draw count. Two independent 100,000-draw runs per technology return means of 74.74–74.84 (PV) and 49.41–49.43 (wind), with P95 of 136.94–137.22 and 89.17–89.68 USD/MWh. The PV tail shifts by about 2 USD/MWh relative to the frozen P95. These runs measure sampling variability conditional on the specified distributions. Two-decimal precision identifies the frozen outputs and should not be interpreted as scientific or population precision.

## Relationship to generation models

The statistical module’s solar grouping includes solar PV and solar thermal, and its wind grouping includes onshore and offshore wind. It infers utilization from observed generation and capacity, simulates it at country-technology level, then accounts for commissioning exposure and calendar-year hours. The scenario module uses national fleet service, design generation, and empirical or transferred yields. For example, its observed Kazakhstan yields of 1.639 GWh/MW for solar and 2.944 GWh/MW for wind give equivalent capacity factors of 18.71% and 33.61% at 8,760 hours. Uzbekistan's design yields of 2.4 and 2.5 GWh/MW imply 27.40% and 28.54%. Neither procedure shares the LCOE CF inputs or reproduces the same technology or operating-fleet boundary. Nothing in the generation pipelines reads the economic results. [Statistical methods](../../generation-forecast/docs/forecast_methods.md) · [Scenario methods](../../project-scenarios/docs/scenario_methods.md) · [Scenario yields](../../project-scenarios/data/processed/yields.csv)

## Verification scope

Two fresh working copies ran the preserved calculation with pinned verification dependencies. An independent vectorized evaluation checked the seeded output at draw level using discounted costs and energy in MWh. The executable regression tests cover unit conversion, capital and operating costs, discounting, degradation, distribution parameterization and clipping, seeded reproducibility, frozen-summary agreement, and validation errors. The archived source figures and tables remain the reference for presentation. The runtime in [the manifest](reference_run.json) is the verified rebuild environment. The complete original computing environment could not be established from the version ranges and output metadata.

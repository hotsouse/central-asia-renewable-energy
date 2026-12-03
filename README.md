# Central Asian renewable electricity research

Two modules in this repository analyse annual renewable electricity generation, including large hydropower, in Kazakhstan, Kyrgyzstan, Tajikistan, Turkmenistan and Uzbekistan. The frameworks are independent and complementary. One extrapolates historical patterns under fitted models. The other estimates generation under specified project and policy conditions. Neither uses the other’s outputs, and their estimates need not converge.

| Aspect | Statistical generation forecast | Project scenarios |
| --- | --- | --- |
| Research question | How might generation evolve if historical capacity and utilization patterns continue under the selected models? | How would generation respond to delivery of selected projects and specified policy pathways? |
| Shared historical data | Frozen IRENASTAT electricity extract for the five countries. The export filename identifies the 19 October 2026 snapshot. | The same extract, supplemented by national reporting and project evidence. |
| Information cutoffs | Generation observations through 2024 and installed capacity through 2025. | Scenario numerical evidence through 9 November 2026, with status and accounting reviewed through 1 December 2026. |
| Horizon | 2025–2050, including a capacity-informed 2025 nowcast. | 2026–2050, including a partial-year-based 2026 estimate for Uzbekistan. |
| Method | Model selection on historical forecast errors and conditional Monte Carlo simulation. | Deterministic accounting for reference fleet service, project delivery and scenario-specific additions. |
| Projects and policies | Fitted capacity and generation patterns do not incorporate named project or policy schedules. | Named projects, overlap deductions and policy assumptions define BAU, Accelerated and High Ambition. |
| Uncertainty | Pointwise 80% and 95% conditional simulation intervals. Historical evaluation reaches ten-year horizons and does not establish coverage through 2050. | Sensitivity cases show the effects of specified changes in assumptions. The cases carry no probabilities. |
| Principal limitations | Long-run extrapolation depends on historical capacity and utilization behaviour. Grid, demand and investment feasibility are untested. | Results depend on project delivery, commissioning and maintained fleet assumptions. Grid, demand and investment feasibility are untested. |

Start with the module READMEs for data provenance, methods and reproduction instructions. The consolidated comparison reports all five countries at the 2030, 2040 and 2050 milestones. [Generation forecast README](generation-forecast/README.md) · [Project scenarios README](project-scenarios/README.md) · [Forecast comparison](docs/forecast-comparison.md)

The manifests identify the reference environments and record artifact hashes. IRENASTAT attribution and applicable redistribution terms are documented in the module READMEs. [Statistical reference manifest](generation-forecast/docs/reference_run.json) · [Scenario reference manifest](project-scenarios/docs/reference_run.json)

## Levelized cost of electricity

The LCOE module compares utility-scale solar PV and onshore wind in Kazakhstan, Kyrgyzstan, Tajikistan, Turkmenistan and Uzbekistan using 2025 cost inputs and country-specific resource parameters. CAPEX-only Monte Carlo with MT19937 and seed `20261024` yields equal-country-weighted means of **51.78 USD 2025/MWh** for solar PV and **77.44 USD 2025/MWh** for onshore wind. The generation forecast and project scenarios run independently of LCOE. [LCOE methods and reproduction](lcoe-analysis/README.md) · [Regional results](lcoe-analysis/outputs/regional_summary.csv) · [LCOE figure](lcoe-analysis/outputs/FIGURE_3_LCOE.png)


## Historical renewable capacity composition

The capacity composition module documents reported on-grid hydropower, solar photovoltaic and onshore wind capacity in four Central Asian countries in 2025. It uses a separate IRENASTAT export from 8 September 2026. [Capacity composition module](capacity-structure-2025/README.md)

## Renewable share of total final energy consumption

The independent [renewable energy consumption module](renewable-energy-consumption/README.md) preserves the original SDG 7.2.1 analysis for Kazakhstan, Kyrgyzstan, Tajikistan and Uzbekistan over 1990-2023. It includes verified UNSD indicator extracts sourced to IEA (2025), reproducible figures and automated integrity checks. This indicator covers total final energy consumption rather than electricity generation.

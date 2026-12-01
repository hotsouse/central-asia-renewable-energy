# Central Asian renewable electricity research

This repository provides two analyses of annual renewable electricity generation, including large hydropower, in Kazakhstan, Kyrgyzstan, Tajikistan, Turkmenistan and Uzbekistan. The frameworks are independent and complementary. One extrapolates historical patterns under fitted models. The other estimates generation under specified project and policy conditions. Neither uses the other’s outputs, and their estimates need not converge.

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

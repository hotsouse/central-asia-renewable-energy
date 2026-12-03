# Project-based renewable electricity scenarios to 2050

This module asks how selected project delivery and policy assumptions change annual renewable electricity generation relative to maintained fleet service. It calculates annual renewable electricity generation under three conditional development pathways for Kazakhstan, Kyrgyzstan, Tajikistan, Turkmenistan and Uzbekistan. It combines a country reference level, scheduled net contributions from individual projects, and scenario-specific additions. It covers 2026–2050 and includes large hydropower. Use the [annual results](outputs/tables/annual_scenarios.csv) or the [2030, 2040 and 2050 summary](outputs/tables/summary_2030_2040_2050.csv).

| Pathway | What the calculation includes |
| --- | --- |
| BAU | Maintained reference fleet service plus conditional delivery of the selected project portfolio, including entries with uncertain commissioning or delivery. |
| Accelerated | The portfolio plus the country-specific programmes and projects in [scenario_assumptions.json](data/inputs/scenario_assumptions.json). |
| High Ambition | Earlier delivery, further additions or the capacity implied by attaining a policy target, depending on the country. |

The BAU pathway is a conditional project-portfolio baseline rather than a conventional current-policies forecast or a no-new-policy counterfactual. The three pathways use deterministic accounting. The sensitivity bounds describe specified perturbations and carry no assigned probability. The sibling [generation forecast](../generation-forecast/) estimates statistical trajectories from historical series. The two analyses share the same primary IRENASTAT extract by SHA-256. They use different information cutoffs and future-generation assumptions and exchange no forecast outputs. High Ambition specifies a deployment pathway and places no upper bound on the statistical forecast. [Cross-model comparison](../docs/forecast-comparison.md)

## Data and provenance

- [ELEC-C_20261019-070746.csv](../generation-forecast/data/raw/ELEC-C_20261019-070746.csv) is the shared, frozen IRENASTAT country electricity extract. The filename identifies the export snapshot as 19 October 2026 at 07:07:46, with no timezone recorded. The [source register](data/evidence/sources.csv) records 6 November 2026 as the later access date for S1. The source grid category is `All`. The 2000–2025 panel reports total renewable generation through 2024 and installed capacity through 2025. Generation is in GWh per calendar year and capacity is in MW.
- [IRENA_RE_share_2000_2025_2026upload.csv](data/raw/IRENA_RE_share_2000_2025_2026upload.csv) is the separate 2026 IRENASTAT percentage extract supplied with the study. Its exact export timestamp and access date are unrecorded. Both exports can be queried for the five countries and 2000–2025. Use the electricity table listed under S1 for both generation and capacity across all technologies, with grid connection `All`. For shares, select both indicators. A current query may return revised observations. Verify frozen files against the reference hashes. [IRENASTAT shares query](https://pxweb.irena.org/pxweb/en/IRENASTAT/IRENASTAT__Power%20Capacity%20and%20Generation/RE-SHARE_2026_H2_PX.px/)
- [project_inputs.csv](data/inputs/project_inputs.csv) identifies project phases and aliases, source IDs, published or modelled timing, estimated or published energy, and amounts already represented in the reference fleet. [baselines.csv](data/inputs/baselines.csv), [uzbekistan_reference_inputs.csv](data/inputs/uzbekistan_reference_inputs.csv), and [design_yield_inputs.csv](data/inputs/design_yield_inputs.csv) record the national and design inputs. Access dates, publisher URLs and uses are in the source register. The numerical scenario cutoff is 9 November 2026. Release `project-scenarios-v4.2-2026-12-01` records a separate status and accounting review through 1 December 2026. An empty publication-date field indicates that an exact date was not recorded.
- [previous_annual_scenarios.csv](data/evidence/previous_annual_scenarios.csv) is a frozen earlier calculation used to reproduce the revision comparison. Its portfolio series feeds the comparison columns. The package retains the full snapshot for provenance.

The workflow keeps IRENA's `..` entries missing and checks uniqueness by country, technology, data type, grid connection and year. The historical series uses the published Total Renewable category directly. The percentage export is checked against ratios of the absolute series and has no effect on the projections. Historical build rates use available endpoint observations subject to minimum coverage. An unestimable solar or wind rate leaves that country's corresponding historical-build benchmark missing.

IRENA owns the original statistics, © IRENA. Its site terms allow attributed non-commercial sharing subject to applicable exceptions and third-party rights. Other cited materials retain their publishers' reuse conditions. [IRENA terms and conditions](https://www.irena.org/terms-and-conditions)

## Capacity and energy accounting

Named project output uses documented design energy where available. Capacity-only entries multiply installed MW by a fixed yield in GWh per MW-year. Solar and wind yields use accepted capacity-factor observations, local design evidence, or an explicitly transferred yield. The step and linear profiles control first-year service and the ramp to full output. Project-level source status and model service years are recorded separately. Nominal scenarios use maintained reference fleet service, with no explicit retirement, dispatch, grid or feasibility model. The project sensitivity bounds summarize tested assumptions.

Version 4.2 distinguishes Rogun’s design capacity, existing operating capability and incremental capacity. It represents Asht and Jayhun as separate phases, credits their 500 MW once against the 1,500 MW Tajikistan scenario ceiling, and retains conditional output timing. Uzbekistan retains a 500 GWh small-solar Q4 proxy while recording the October ministry figure separately. [Governing equations](docs/scenario_methods.md#governing-equations) · [Project status and Asht–Jayhun timing](docs/scenario_methods.md#project-ledger-and-overlap)

## Reproduce and verify

Run from `project-scenarios/` in a disposable copy of the repository. For a standalone module copy, place the same verified IRENASTAT extract at `data/raw/ELEC-C_20261019-070746.csv`. The launcher overwrites derived CSVs, figures and check JSON in that copy. The supplied environment record specifies Python 3.12.14 and the package versions in [requirements.txt](requirements.txt). Two clean runs on macOS arm64 with the specified Python and package versions and the same licensed font setup produced byte-identical outputs. Byte identity is not guaranteed across operating systems, numerical library builds or rendering environments.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python -B src/reproduce.py
```

To use the publication typeface, set `TNR_FONT_DIR` to a directory containing licensed Times New Roman fonts before running. Matplotlib can use substitute fonts. Rendering may also differ across native library builds. The distributed PNG and PDF pairs were regenerated from the approved candidate’s tables.

The workflow produces 375 scenario rows, 3,000 scenario sensitivity rows and 925 project-year rows. It checks coverage, source IDs and reconciliation, then runs 28 unit tests. These are computational verification checks. Historical capacity hindcasts compare simple benchmarks on observed years. Neither the tests nor the hindcasts empirically validate future project delivery or the scenarios through 2050. See the [implementation guide](docs/scenario_methods.md) for table lineage, limitations and verification results. [Reference manifest](docs/reference_run.json)

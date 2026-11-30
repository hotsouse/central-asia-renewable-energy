# Replication artifacts

| Location | Role |
| --- | --- |
| `data/raw/ELEC-C_20261019-070746.csv` | Original IRENASTAT extract, SHA-256 `2bdad46f9a6b7eb07a5b409c1f8e432ecfebcbc35305f9381c1f7995d120174c` |
| `data/processed/prepared_data.csv` | 130 country-year records. Generation and capacity remain separate columns with derived components and implied utilization ratios |
| `data/inputs/baseline_forecast.csv` | Frozen comparison path used in the milestone comparison |
| `data/inputs/comparison_model_folds.csv`, `comparison_uncertainty_predictions.csv` | Fixed earlier fold-level results read by Stage 5 |
| `data/inputs/project_register.csv` | Project dates, capacity, historical or outcome evidence role and source links |
| `outputs/tables/generation_forecast.csv` | Country-year simulation mean and median, simulation error of the mean, component means, capacity and utilization draws summarized at the mean, quantiles and information boundaries |
| `candidate_predictions.csv`, `model_comparison.csv`, `model_selection.csv`, `ranking_uncertainty.csv` | Candidate fold predictions and errors, grouped metrics, assessed model choices and descriptive candidate rank variability |
| `backtest_predictions.csv`, `backtest_results.csv`, `nowcast_backtest.csv`, `outer_ranking_uncertainty.csv` | Outer historical folds and aggregate metrics, separate known-capacity nowcast folds and descriptive ranking uncertainty |
| `baseline_backtest_predictions.csv`, `baseline_unavailable.csv`, `baseline_forecast_comparison.csv`, `paired_improvements.csv` | Legacy folds, unavailable legacy cases, frozen milestone comparisons and paired historical MAE changes |
| `uncertainty_predictions.csv`, `uncertainty_validation.csv`, `calibration_diagnostics.csv`, `calibration_validation.csv` | Interval folds and scores and the separate prequential calibration diagnostics |
| `data_quality_audit.csv`, `diagnostics.csv`, `innovation_correlation.csv`, `model_parameters.csv` | Data checks, time-series diagnostics, joint innovation correlations and fitted model summary quantities |
| `sensitivity_analysis.csv`, `boundary_sensitivity.csv`, `management_forecast.csv`, `physical_plausibility.csv` | Assumption perturbations, boundary cases, an unweighted envelope and physical plausibility checks |
| `project_test_folds.csv`, `project_test_summary.csv`, `tajikistan_folds.csv`, `tajikistan_summary.csv`, `conditional_generation.csv`, `source_reconciliation.csv` | Stage 5 project and Tajikistan comparisons, conditional generation and source scope checks |
| `release_checklist.csv`, `run_manifest.json`, `project_validation_manifest.json` | Release constraints and archived run metadata |
| `outputs/archive/retrospective/retrospective_*.csv` | Frozen Stage 4 model comparison, bias decomposition and interval diagnostics |
| `outputs/figures/` | Reference artwork, [figure inventory](figures.md) |

Bare filenames in the table refer to `outputs/tables/`. The primary manifest and original two-run evidence are retained byte-for-byte. They describe the source release, including private protocol fingerprints and the original Stage 5 launcher digest. The public launcher verifies the English Stage 5 protocol; fresh Stage 5 runs record that protocol and public launcher instead. Numerical CSVs are verified against the reference using SHA-256 in [the public verification record](public_verification.json). The environment specification omits temporary compiler-build paths and otherwise preserves the reference settings.

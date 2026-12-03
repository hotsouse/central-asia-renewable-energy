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
| `run_manifest.json`, `project_validation_manifest.json` | Run metadata |
| `outputs/archive/retrospective/retrospective_*.csv` | Frozen Stage 4 model comparison, bias decomposition and interval diagnostics |
| `outputs/figures/` | Reference artwork, [figure inventory](figures.md) |

Bare filenames in the table refer to `outputs/tables/`. The [reference manifest](reference_run.json) records the checked environment and SHA-256 values for the publication inputs and outputs. A fresh Stage 5 run records the English protocol and launcher. The four frozen Stage 4 tables summarize the historical comparison.

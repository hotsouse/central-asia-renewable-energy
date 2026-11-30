# Optimizer convergence in the reference run

Both clean runs produced identical fit logs. Five primary hydro and other renewables candidates using AR(1) with a trend reached the existing 50-iteration limit and reported nonconvergence (optimizer warning flag 1). The unchanged primary candidate workflow excludes each failed fit and its forecast rows.

| Country | Training origin | Outcome |
| --- | --- | --- |
| Kazakhstan | 2011, 2017 | Both excluded |
| Kyrgyzstan | 2009, 2011 | Both excluded |
| Tajikistan | 2019 | Excluded |

The archived candidate table already lacks the Kazakhstan 2011 and Kyrgyzstan 2011 fits. The other three failures account for the 27 additional missing forecast rows. The resulting availability and changes in fitted candidate errors affect the common-fold selection and outer validation. The final model identifiers for all 15 country-component pairs agree with the archived run. The primary selected forecasts and final sensitivity procedure completed without reported nonconvergence. Warnings about initial AR parameters are distinct from failed convergence. Missing 2023 Turkmenistan solar capacity and the ETS gap rule also make some candidates unavailable independently of optimization.

The legacy benchmark retains its historical convergence handling. Seven cached AR(1)-with-trend fits reached 50 iterations with warning flag 1 during its internal cross-validation. The legacy code uses the returned estimates in scoring. A diagnostic replay recorded optimizer state without changing any predictions or scoring, and its output matched the reference legacy backtest byte-for-byte. None of the seven failed fitted states was used directly as the issued legacy forecast. They can still affect the legacy candidate scores. This limitation applies when interpreting historical improvement relative to the legacy benchmark.

| Country | First outer origin using the cached fit | Training ends |
| --- | --- | --- |
| Kyrgyzstan | 2011 | 2009 |
| Kazakhstan | 2012 | 2011 |
| Kyrgyzstan | 2012 | 2011 |
| Kazakhstan | 2018 | 2017 |
| Tajikistan | 2020 | 2019 |
| Tajikistan | 2022 | 2021 |
| Tajikistan | 2023 | 2020 |

No optimizer settings, formulas, tolerances, model selection rules or benchmark behavior were changed.

# Figure inventory

The identifiers below are repository filenames. Manuscript Figure 4 corresponds to the stacked forecast (`figure_3`); its legend identifies the 80% interval. The [forecast table](../outputs/tables/generation_forecast.csv) contains both the 80% and 95% quantiles. The supplement assigns Figure S1 to the [project portfolio comparison](../../project-scenarios/outputs/figures/Figure_S1_RE_2050_portfolio.png).

| Identifier | Contents | PDF page size | PNG dimensions |
| --- | --- | --- | --- |
| `figure_3` | Four-country forecast with hydro and other renewables, solar and wind components, mean total and conditional 80% interval | 1,800 × 1,152 pt | 7,500 × 4,800 px |
| `figure_s1` | Four-country total generation forecast with conditional 80% intervals | 1,728 × 1,152 pt | 7,200 × 4,800 px |
| `historical_validation` | Historical project case studies and Tajikistan historical benchmark | 792 × 338.4 pt | 3,300 × 1,410 px |

Each forecast export script renders the PNG and PDF from the same reference tables. The historical validation figure uses the frozen project validation inputs. Each PDF contains one page and the paired PNG dimensions correspond to 300 dpi.

All four forecast panels start at zero. Kazakhstan, Kyrgyzstan and Tajikistan share a 0–60,000 GWh/year scale. Uzbekistan uses 0–450,000 GWh/year. The totals-only layout uses 10,000 GWh major steps on the shared scale and the stacked layout uses 15,000 GWh steps. Read the conditional annual quantiles as model output. Historical evaluation reaches ten years and does not establish interval coverage through 2050.

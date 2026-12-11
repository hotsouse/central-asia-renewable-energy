# Central Asia levelized cost of electricity

## Research scope

This module reproduces the country-resource-adjusted LCOE calculation described in the Supplementary Materials of *Renewable Energy Prospects and Challenges in Central Asia*. It compares utility-scale solar photovoltaics and onshore wind in Kazakhstan, Kyrgyzstan, Tajikistan, Turkmenistan and Uzbekistan. Costs are expressed in constant 2025 US dollars per megawatt-hour (USD 2025/MWh).

The regional statistics pool five country-level distributions with equal weights. This economic comparison is independent of the statistical generation forecast and project scenarios. Neither uses LCOE as an input.

## Quick navigation

[Figure 3 (PNG)](outputs/FIGURE_3_LCOE.png) · [Figure 3 (PDF)](outputs/FIGURE_3_LCOE.pdf) · [Country results](outputs/country_summary.csv) · [Regional results](outputs/regional_summary.csv) · [Input manifest](data/input_manifest.csv) · [Reproduction script](code/reproduce.py) · [Numerical tests](code/test_numeric.py) · [Figure tests](code/test_figure.py)

## Repository structure

```text
lcoe-analysis/
├── README.md
├── requirements.txt
├── .gitignore
├── code/
├── data/
│   ├── input_manifest.csv
│   ├── raw/
│   └── processed/
└── outputs/
```

- `requirements.txt` pins the Python dependencies. `.gitignore` keeps downloaded TIFFs, caches and generated simulation draws local.
- `data/raw/` contains geographic masks, resource metadata and numerical inputs; verified GeoTIFFs are downloaded for full spatial reproduction. `data/input_manifest.csv` records the input checksums, official sources and the scripts that use each file.
- `data/processed/` contains verified country resource statistics, frozen model parameters and observed-fleet diagnostic weights.
- `code/reproduce.py` rebuilds the calculation, validation tables and Figure 3. `code/test_*.py` checks the outputs.
- `outputs/` contains the country and regional summaries, Figure 3 as PNG and PDF, and the convergence and sensitivity tables. Both run modes generate the full simulation tables locally as `outputs/country_mc_samples.csv` and `outputs/regional_mc_samples.csv`.

## Data sources and provenance

| Source | Observations and locators | Files and transformations |
|---|---|---|
| IRENA, *Renewable Power Generation Costs in 2025* (2026) [1] | Projects commissioned in 2025. Wind TIC and global P05/P95 on p. 45, Fig. 2.3. Kazakhstan and Uzbekistan wind TIC on p. 47, Fig. 2.4. PV TIC and global P05/P95 on p. 61, Fig. 3.1. Uzbekistan PV TIC on p. 63, Fig. 3.2. Non-OECD PV O&M on p. 69, §3.5. | `economic_inputs.csv`. All observed TIC values are in 2025 USD. PV O&M of 11.23 USD/kW DC-year is treated as a fixed annual cost. |
| IRENA, *Renewable Power Generation Costs in 2024* (2025) [2] | Annex I, p. 202, Table A1 gives a 25-year economic horizon. Table A3, p. 209, gives wind O&M of 38 USD 2024/kW-year for Other non-OECD. This value also appears in the 2025 report annex, p. 12. | `economic_inputs.csv`. Wind O&M is converted to USD 2025 with MUV. |
| World Bank, *Commodity Price Data (Pink Sheet)*, 2 September 2026 snapshot [3] | `Annual Indices (Real)!A74:A75` for 2024–2025 and `R74:R75` for MUV 115.1 and 116.1. | `muv_2024_2025.csv`. Wind fixed O&M is 38 × 116.1 / 115.1 ≈ 38.33015 USD 2025/kW-year in the model. |
| World Bank / ESMAP / Solargis, *Global Photovoltaic Power Potential by Country* (2020) and Global Solar Atlas [4] | Printed pp. 10–16 and Fig. 2.7 document the reference PV system and area-aware Level 1 zonal statistics. The June 2020 workbook uses `Country indicators!A/H/L` and `Summary statistics!A/P`, rows 96, 98, 186, 187 and 199. The five country-raster XML files document 1999–2018. | `solargis_pvout_level1_extract.xlsx` preserves the required values at their original cell addresses. Daily PVOUT is multiplied by 365.25 and divided by 8760 to obtain the model CF. Country `*_PVOUT.tif` files cross-check yield and geographic coverage. Their XML files record provenance. The country product is from the 2019 release. [GSA terms](https://globalsolaratlas.info/support/terms-of-use). |
| DTU / World Bank / ESMAP, Global Wind Atlas 4 [5] | Five original download URLs and matching archive checksums establish the GWA4 country distribution. Its published climate method uses ERA5, 2008–2017. | `*_capacity-factor_IEC2.tif`. Mask mapped inland water and non-country pixels, then compute the area-weighted gross CF on native cells. |
| Natural Earth [6] | 1:10m Admin 0 Countries v5.1.1 and Lakes and Reservoirs v5.0.0. | The two `ne_10m_*.zip` sources supply the country and water polygons used in spatial aggregation. |
| IRENASTAT [7] | Archived 2024 observations for capacity and generation, all grid connections, in the five countries and two technologies. | `IRENASTAT_2024_extract.csv`. Used only for regional weighting sensitivity. Missing records are flagged and excluded before normalizing the available weights. The live table can differ from the archived extract. |

All inputs for the default LCOE calculation are bundled. The full spatial run also requires the ten GeoTIFFs listed in the manifest. The manifest also records URLs and exact SHA-256 values for the original cost reports and workbooks used for source verification. To inspect one of these references, follow its manifest link and verify the downloaded file against its listed hash. A revised upstream snapshot may have a different hash. The IRENA PDFs and complete Pink Sheet are linked. The solar workbook is an attributed five-country extract. Solar data are supplied under CC BY 4.0 and the World Bank dataset terms. The original wind rasters are attributed to the Global Wind Atlas, developed and operated by DTU with the World Bank, ESMAP and Vortex. Natural Earth layers are public domain. The IRENASTAT extract is attributed to IRENA and subject to its terms. [World Bank dataset terms](https://www.worldbank.org/ext/en/legal/terms-conditions/datasets), [GWA terms](https://globalwindatlas.info/about/TermsOfUse), [IRENA terms](https://www.irena.org/terms-and-conditions).

## Methodological details

The model discounts capital and operating costs over a common economic horizon. With constant annual output and fixed annual operating cost, the present-value annuity factor converts the upfront investment to an equivalent annual cost. Dividing annual cost by annual energy gives the following expression. The baseline omits residual asset value.

```text
CRF = r / [1 − (1 + r)^(−n)]
LCOE = (CAPEX × CRF + FOM) / (8.76 × CF) + VOM
```

Here r is the real discount rate, n is the economic lifetime in years, and CF is a fraction. The denominator converts 8760 hours per year into MWh per kW-year. CAPEX is in USD 2025/kW, FOM is in USD 2025/(kW·year), and VOM is in USD 2025/MWh. The baseline CRF is approximately 0.0936788.

**CAPEX calibration.** The global 2025 TIC and P05/P95 are 667 and 383/1211 USD/kW DC for PV, and 976 and 632/2208 USD/kW for wind. The lognormal location is the mean of the two log-quantiles. Its scale is their log difference divided by twice the standard-normal 95th percentile. The country multiplier is its anchor TIC divided by global TIC. The source TIC weights projects by installed capacity. The fitted distribution's expectation follows from its two quantiles and assumed form. The source does not establish the weighting of the published percentiles. The lognormal form is an author-defined assumption that constrains costs to positive values and permits a right tail. Two quantiles determine the two lognormal parameters but cannot establish the distribution family or tail behavior. Scaling by the TIC ratio shifts the distribution in proportion to the country anchor while preserving log-scale dispersion and the coefficient of variation. This transfers global relative variation in the absence of local quantiles. Country TIC can differ from the resulting simulated mean, and local cost dispersion is unverified. Global TIC proxies apply to PV in Kazakhstan, Kyrgyzstan, Tajikistan and Turkmenistan and to wind in Kyrgyzstan, Tajikistan and Turkmenistan. Uzbekistan PV uses 640 USD/kW DC; Kazakhstan and Uzbekistan wind use 1353 and 1382 USD/kW.

**Financial assumptions.** A uniform real 8% rate places countries under a common financing scenario and is consistent with constant 2025-dollar costs. The 25-year economic horizon follows IRENA's modeling convention [2]. The 8% rate is an author-defined setting and lacks country-specific financing calibration. The source-based annual FOM proxies are applied as constant costs per kW. Separate variable O&M is set to zero to represent operation and maintenance through the fixed term, so costs that vary with annual output are absent from the baseline.

**Resources.** Solar CF expresses AC energy per unit of DC nameplate capacity. Level 1 incorporates the publisher's technical and physical land screen. Wind uses valid country raster cells outside mapped water bodies and weights each cell by its latitude-dependent spherical area. This estimates an average per unit of represented land because equal angular cells cover different physical areas. Both resource means characterize the selected spatial domains, with no weighting for project siting or future deployment. The wind baseline uses gross turbine yield prior to plant-level losses, across all represented land. The baseline assumes constant annual PV production with zero annual degradation. The different land selection rules and treatment of losses affect technology comparisons.

**Monte Carlo and regional aggregation.** Python `random.Random` uses MT19937 with seed **20261024**. It generates the full solar stream first and then the wind stream. For every retained Gaussian variate, one additional Gaussian call preserves the historical sequence. The same 10,000 base CAPEX draws per technology are scaled for KAZ, KGZ, TJK, TKM and UZB. Other model inputs stay fixed. A shared draw gives each country the same percentile of its technology-specific CAPEX distribution in a given iteration, limiting sampling differences when comparing country anchors. This induces perfect within-technology rank dependence and supplies no evidence about observed cost correlations. The five 10,000-value series form an equal-weight mixture, representing countries equally regardless of installed capacity or output. This author-defined regional estimand has 50,000 pooled values per technology and 10,000 independently generated base draws. Quantiles use linear interpolation directly on the pool. The resulting equal-country-weighted modelled LCOE is a comparison of scenario distributions. It differs from a regional fleet measure weighted by generation or capacity.

**Uncertainty.** Whiskers P05–P95 cover the central 90% of modeled costs and boxes P25–P75 the central 50%. These are ranges of model outcomes, distinct from confidence intervals for the mean. The simulation captures CAPEX variation conditional on the chosen assumptions and differences between countries. Full project risk requires additional inputs.

## Numerical validation

Tests verify CRF and direct discounted cash-flow calculations, unit conversions, resource inputs, CAPEX calibration, simulation order, source integrity, archived country and regional benchmarks, figure outputs and the pooled sample statistics. The convergence check uses the analytic lognormal mean and obtains quantiles by inverting the country or equal-weight mixture CDF. Because fixed-input LCOE is affine in CAPEX, these references isolate simulation error from model assumptions. The author-defined tolerance, max(1 USD/MWh, 2% of the reference), combines an absolute floor with a scale-dependent bound. At 10,000 draws, all 360 comparisons passed across seeds 7301–7305 and 12 country or regional distributions. Lower sample sizes are reported in `outputs/validation_summary.csv`.

Sensitivity comparisons reuse the baseline CAPEX draws so that changes can be attributed to the tested settings without fresh sampling noise. One-at-a-time changes describe conditional responses. Their levels are diagnostic settings and the resulting differences do not measure joint project risk. `outputs/sensitivity_analysis.csv` covers real rates of 4–12%, horizons of 20–30 years, and relative CF and FOM shifts of up to ±20%, along with additional diagnostic scenarios. The regional wind mean decreases from 77.44 to **63.56** USD 2025/MWh when anchoring mean CAPEX to TIC. PV decreases from 51.78 to 48.29. A 0.5% annual degradation scenario increases PV to 53.93, while the 16% and 18% illustrative wind plant losses raise wind to 92.19 and 94.43 USD 2025/MWh [8, 9].

## Reproduction instructions

Use Python **3.12** and install the pinned dependencies.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

**From verified parameters, without downloading rasters.** Run `python code/reproduce.py`. It verifies `data/processed/parameters.csv` against the manifest and recomputes the simulation, summaries, diagnostics and Figure 3. Add `--numeric-only` to skip rendering.

**From the archived versions of the primary data.** Download the inputs and recompute the spatial statistics and parameters before running the same simulation.

```sh
python -B code/download_rasters.py
python code/reproduce.py --from-raw
```

The complete download transferred approximately 800 MB when verified, including the country ZIP containers. Each solar link serves a country ZIP. The downloader verifies the extracted `PVOUT.tif`, not the ZIP container. Each wind link serves a GeoTIFF directly. The script follows official redirects, checks SHA-256 before installing the file and preserves verified local copies. The source links returned all ten exact raster payloads on 3 December 2026. The source endpoints are provider-managed. If a source becomes unavailable or its digest changes, obtain the matching snapshot from the authors and place it under the exact name in `data/input_manifest.csv`. The authors retain a complete local copy. The raw run recalculates its input parameters in a temporary directory, leaving the pinned snapshots intact. Downloaded TIFFs are ignored by Git. This repository requires no Git LFS.

| Country | GWA4 IEC II gross capacity factor | Global Solar Atlas v2 annual PVOUT archive |
|---|---|---|
| Kazakhstan | [GeoTIFF](https://gwa.cdn.nazkamapps.com/country_tifs_v4/KAZ_capacity-factor_IEC2.tif) | [ZIP](https://api.globalsolaratlas.info/download/Kazakhstan/Kazakhstan_GISdata_LTAym_YearlyMonthlyTotals_GlobalSolarAtlas-v2_GEOTIFF.zip) |
| Kyrgyzstan | [GeoTIFF](https://gwa.cdn.nazkamapps.com/country_tifs_v4/KGZ_capacity-factor_IEC2.tif) | [ZIP](https://api.globalsolaratlas.info/download/Kyrgyz%20Republic/Kyrgyz-Republic_GISdata_LTAym_YearlyMonthlyTotals_GlobalSolarAtlas-v2_GEOTIFF.zip) |
| Tajikistan | [GeoTIFF](https://gwa.cdn.nazkamapps.com/country_tifs_v4/TJK_capacity-factor_IEC2.tif) | [ZIP](https://api.globalsolaratlas.info/download/Tajikistan/Tajikistan_GISdata_LTAym_YearlyMonthlyTotals_GlobalSolarAtlas-v2_GEOTIFF.zip) |
| Turkmenistan | [GeoTIFF](https://gwa.cdn.nazkamapps.com/country_tifs_v4/TKM_capacity-factor_IEC2.tif) | [ZIP](https://api.globalsolaratlas.info/download/Turkmenistan/Turkmenistan_GISdata_LTAym_YearlyMonthlyTotals_GlobalSolarAtlas-v2_GEOTIFF.zip) |
| Uzbekistan | [GeoTIFF](https://gwa.cdn.nazkamapps.com/country_tifs_v4/UZB_capacity-factor_IEC2.tif) | [ZIP](https://api.globalsolaratlas.info/download/Uzbekistan/Uzbekistan_GISdata_LTAym_YearlyMonthlyTotals_GlobalSolarAtlas-v2_GEOTIFF.zip) |

Run the build and tests in the module directory. The generation commands write figures, country and regional tables, sensitivity and convergence tables, and local Monte Carlo samples to `outputs/`.

```sh
python -B code/reproduce.py
python -B -m unittest discover -s code -v
```

After either numerical-only mode, use `python -B -m unittest discover -s code -p test_numeric.py -v`. Use installed, licensed Times New Roman Bold for the published figure typography. The renderer warns when it uses a fallback. PNG is 600 dpi and PDF is vector. Cross-platform comparisons should use numerical tolerances because library serialization and font rendering may produce different bytes.

## Results

Equal-country-weighted modelled LCOE (USD 2025/MWh). The table is generated from and tested against `outputs/regional_summary.csv`.

<!-- results:start -->
| Statistic | Solar PV | Onshore wind |
|---|---:|---:|
| Mean | 51.78 | 77.44 |
| Median | 49.17 | 71.38 |
| P05 | 30.81 | 37.45 |
| P25 | 40.34 | 52.79 |
| P75 | 60.31 | 95.25 |
| P95 | 81.56 | 139.12 |
<!-- results:end -->

## Limitations

Cost proxies and a common real rate limit inference about national project finance. The lognormal fit uses global quantiles and shared draws impose simulated dependence among countries within each technology. The estimates pool spatial resource averages, use fixed operating assumptions and characterize conditional CAPEX uncertainty. Solar and wind use different land screens. Wind CF is gross, solar degradation is excluded from the baseline, and the individual GWA4 layer build is unavailable. Equal weights describe the five modeled country scenarios without estimating the realized costs of the operating regional fleet. Project-specific financing, grid connection, storage, curtailment and other site-level risks are outside the baseline. The results estimate conditional model costs. National tariffs and investment offers are outside the scope of this calculation.

## References

1. IRENA (2026). [Renewable Power Generation Costs in 2025](https://www.irena.org/Publications/2026/Jul/Renewable-Power-Generation-Costs-in-2025), chs. 2–3 and [Annex I](https://testing.irena.org/-/media/Files/IRENA/Agency/Publication/2026/Jul/IRENA_TEC_RPGC_in_2025_Annex_2026.pdf).
2. IRENA (2025). [Renewable Power Generation Costs in 2024](https://www.irena.org/-/media/Files/IRENA/Agency/Publication/2025/Jul/IRENA_TEC_RPGC_in_2024_2025.pdf), Annex I, Tables A1 and A3.
3. World Bank (2026). [Pink Sheet annual workbook](https://thedocs.worldbank.org/en/doc/226371486076391711-0050022017/CMO-Historical-Data-Annual), September snapshot.
4. World Bank / ESMAP / Solargis (2020). [Global Photovoltaic Power Potential by Country and ranking workbook](https://datacatalog.worldbank.org/search/dataset/0038379/global-photovoltaic-power-potential-by-country), with [Global Solar Atlas PVOUT GIS data](https://datacatalog.worldbank.org/search/dataset/0038641/world-photovoltaic-power-potential-pvout-gis-data-global-solar-atlas).
5. DTU / World Bank (2025). [Global Wind Atlas 4 methodology](https://globalwindatlas.info/about/method). Davis et al. (2023). [The Global Wind Atlas](https://doi.org/10.1175/BAMS-D-21-0075.1), *BAMS* 104, E1507–E1525.
6. Natural Earth. [Admin 0 Countries](https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-admin-0-countries/) and [Lakes and Reservoirs](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-lakes/).
7. IRENA. [IRENASTAT electricity statistics](https://pxweb.irena.org/pxweb/en/IRENASTAT/IRENASTAT__Power%20Capacity%20and%20Generation/Country_ELECSTAT_2026_H2_PX.px/), archived observations for 2024.
8. Jordan and Kurtz (2013). [Photovoltaic Degradation Rates—An Analytical Review](https://doi.org/10.1002/pip.1182), *Progress in Photovoltaics* 21, 12–29.
9. NREL (2024). [Annual Technology Baseline 2024b, Land-Based Wind](https://atb.nrel.gov/electricity/2024b/land-based_wind), conservative scenario, net capacity factor.

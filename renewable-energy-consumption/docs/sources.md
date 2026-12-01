# Sources, provenance and redistribution

Reviewed on **1 December 2026**.

## Frozen files and attribution

Every raw row identifies **IEA (2025), World Energy Balances** as its source. The actual indicator distribution platform is the **UNSD Global SDG Indicators Database / UN SDG Data Portal**, not an IEA World Energy Balances export. The CSV naming, series code, SDG fields and attributes agree with the UNSD export format; all 136 archived values, country-years and source strings were independently matched against the official UNSD API. The original browser download URL and download date are absent from the archive and cannot be proved. The platform identification is based on the matching schema and verified official records, not a fabricated download log.

Suggested attribution: **IEA (2025), World Energy Balances, as distributed in the UNSD Global SDG Indicators Database (EG_FEC_RNEW, SDG 7.2.1), reference UNdata. Frozen extracts supplied with the original analysis; all observations verified against the UNSD API on 1 December 2026. Processing and figures by this repository's renewable-energy-consumption module.** No institutional endorsement is implied.

The original input is `Total Final Energy Consumption-20261201T043021Z-1-001.zip` and its extracted `Total Final Energy Consumption` folder. The archive name carries a 1 December 2026 packaging timestamp. This is not evidence of when the indicator CSVs were downloaded. The original extraction date is recorded as unknown.

## Official resources and retrieval

- [UN SDG Data Portal](https://unstats.un.org/sdgs/dataportal): choose indicator 7.2.1 / EG_FEC_RNEW, the four countries and years 1990-2023, then export CSV.
- [UNSD API documentation](https://unstats.un.org/SDGAPI/swagger/).
- [Official indicator metadata](https://unstats.un.org/sdgs/metadata/files/Metadata-07-02-01.pdf): definition, computation, data compilers and limitations.
- [IEA SDG7 data overview](https://www.iea.org/reports/sdg7-data-and-projections): IEA energy balances contribute official SDG renewables data with UNSD coverage support.

API pattern: `https://unstats.un.org/SDGAPI/v1/sdg/Series/Data?seriesCode=EG_FEC_RNEW&areaCode=398&pageSize=100`. Substitute 417, 762 or 860 for the other included countries. Turkmenistan uses 795. `docs/source_verification.json` records exact verification URLs, response hashes and record counts. Current downloads may be revised: compare country-year values and source attribution with the frozen files before claiming reproduction. The reproduction command does not download current data.

## Rights assessment

[UNdata conditions of use](https://data.un.org/Host.aspx?Content=UNdataUse) permit copying, duplication and further distribution of their data and metadata with attribution to UNdata. The official [UN-Water SDG 6 data provider terms](https://www.sdg6data.org/en/about/terms-of-use) explicitly describe this policy as covering UNSD, including all SDG data, and link to those UNdata conditions. This is the documented basis for publishing the four verified UNSD SDG extracts, cleaned panel, summary and analytical figures with source attribution. It is not a claim that the underlying IEA balance database has a Creative Commons licence.

[IEA general terms](https://www.iea.org/terms) distinguish open publications from standalone datasets; the latter are excluded from blanket CC BY coverage unless specifically licensed. [IEA non-CC terms](https://www.iea.org/terms/terms-of-use-for-non-cc-material) restrict redistribution of non-CC datasets. The [IEA SDG7 Database](https://www.iea.org/data-and-statistics/data-product/sdg7-database) has a product-specific CC BY 4.0 notice, but its scope/vintage is not assumed to establish rights to these World Energy Balances extracts. No paid World Energy Balances file, proprietary font file or unrelated IEA database is included. Reusers should retain attribution and reassess terms for newly retrieved datasets or different products.

## Duplicate and omitted files

`series-EG_FEC_RNEW-860 (1).csv` and `series-EG_FEC_RNEW-860.csv` have the same SHA-256: `e441f501f0a0c73491e5f4318e58bb066c85288a52659f3af12b05fe35e6dd89`. Keep the latter once. The original folder remains untouched.

Exclude `__pycache__/analyze_renewables.cpython-313.pyc` as interpreter cache. Exclude the older `02_comparison_2023.png` and 25 pt `02_comparison_2023_v2.png` as superseded comparisons. Replace the 25 pt `02_comparison_2023_v2.pdf` with a matching 30 pt PDF. Retain the preferred `png_versions/02_comparison_2023_v2_font30.png` as the sole final comparison PNG in `outputs/figures/`. The dynamics and change charts remain part of the analysis, regenerated with the explicitly requested font, bold black text and border. No copy PNG or temporary file was present beyond the inventoried files. Original script and README are adapted into English reproducibility code/documentation; they are not published as redundant legacy copies.

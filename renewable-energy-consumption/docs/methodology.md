# Methodology

## Indicator and scope

EG_FEC_RNEW is SDG 7.2.1: renewable energy share in total final energy consumption, measured in percent. The numerator includes direct renewable consumption plus electricity and heat consumption attributed to renewable sources. The denominator covers final energy consumption across transport, industry and other sectors and excludes non-energy uses. It is not electricity generation share, installed capacity or a measure of renewable sustainability. [Official UNSD metadata](https://unstats.un.org/sdgs/metadata/files/Metadata-07-02-01.pdf), metadata update 28 March 2024.

The indicator is 100 * renewable final energy consumption / total final energy consumption. This module uses the published percentage; it does not recalculate energy balances. A value of 10 means 10%, so no multiplication by 100 is applied to observations.

The frozen panel comprises M49 countries 398 Kazakhstan, 417 Kyrgyzstan, 762 Tajikistan and 860 Uzbekistan for every integer year 1990-2023. The source identifies all observations as estimated (`Nature=E`) and global reporting (`Reporting Type=G`), in `PERCENT` units. No uncertainty bounds are supplied. Empty optional metadata fields are preserved in raw extracts and are not missing indicator values.

## Processing

1. Read the four named UTF-8 CSV files. Verify indicator, source, unit, nature and reporting metadata.
2. Require numeric country codes, integer annual coverage, numeric finite percentages within [0,100], correct code/name correspondence and no missing panel fields.
3. Reject all duplicate country-year records, whether identical or conflicting. An identical duplicate Uzbekistan export was excluded during publication after byte-level SHA-256 equality was established.
4. Require exactly 136 unique country-year keys. Sort alphabetically by country, then ascending year. No interpolation, imputation, smoothing, weighting, revision or added country occurs.
5. Export the original cleaned-data and country-summary schemas without rounding their numeric results. Plot the same validated panel.

## Summary formulas

For each country's chronologically ordered values x(1990), ..., x(2023):

- Start and end shares are x(1990) and x(2023).
- Change in percentage points = x(2023) - x(1990).
- Relative change (%) = 100 * [x(2023) / x(1990) - 1]. All baseline values are positive.
- Average share = sum of the 34 annual percentages / 34. This is an unweighted time mean, not a regional or energy-weighted mean.
- Minimum and maximum use all 34 observations. If tied, the first chronological occurrence supplies the reported year, matching the original code.

The summary is ordered by descending 2023 share. Changes shown on the change chart are rounded to two decimals only for labels. Independent tests use Python Decimal arithmetic from source CSV strings for every summary cell and compare floating results with tolerance 1e-13.

## Figures

Country colors are Kazakhstan #176b87, Kyrgyzstan #f28e2b, Tajikistan #5b8e7d and Uzbekistan #c94c4c. All text is English. Comparison: original 12 x 7 inch canvas, 30 pt bold Times New Roman text, 300 dpi PNG, white background, horizontal bars of height 0.68 and original margins/grid/border. The PDF is saved from the same figure at the same point in the run. No font files are distributed; normal PDF glyph subsets may be embedded by Matplotlib.

Dynamics: four unaltered annual series, original 12 x 6.5 inch canvas, line width 2.2 and 180 dpi. Change: original horizontal-bar chart, 10 x 5.5 inches and 180 dpi, with labels in percentage points. These two charts receive the requested bold black Times New Roman and darker rectangular border. The change axis is given sufficient space to contain the longest annotation. These explicit presentation changes do not change values or calculations. No alternative comparison versions are generated.

## Limitations

The archive contains no download log, release identifier or explanation for the four-country selection. The timestamp in the archive filename identifies the archive packaging/export name, not a verified source-data extraction time. Source vintage 2025 and final observation year 2023 are known from the data. API comparisons on 1 December 2026 verify the observations at that date; they do not establish the original download date.

Turkmenistan data exist in the live UNSD API for 1990-2023. No Turkmenistan extract is present in the supplied archive. The historical reason for excluding it cannot be established, so the module preserves the original country scope without inventing a reason or describing it as complete Central Asian coverage.

Published percentages are rounded source observations, not underlying balance quantities. Estimated observations, incomplete off-grid statistics, biofuel measurement and electricity/heat allocation limitations apply; consult the official metadata. No causal explanation of the country differences is established by this analysis. Font and rendering library differences can prevent identical pixels across systems. Numerical and figure-coordinate tests remain independent of that rasterization limitation.

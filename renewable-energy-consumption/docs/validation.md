# Publication validation

Validation date: 1 December 2026. Baseline remote main: `bc388b57ef026bc9a3182bb8de9f69f048460252`.

## Scientific checks

- Original archive: 170 rows across five exports; the duplicate Uzbekistan file contributes 34 identical repeated observations. The two Uzbekistan files are byte-identical (SHA-256 recorded in sources.md).
- Publication panel: 136 unique country-years; four countries, 34 years each, complete integer annual coverage 1990-2023.
- No missing indicator values, duplicate country-year keys, conflicting values, nonfinite shares or percentages outside [0,100] remain in the panel. Optional empty metadata fields are preserved rather than treated as missing observations.
- All rows identify EG_FEC_RNEW, indicator 7.2.1, percentage units, estimated data and global reporting. The full panel is renewable final energy consumption share, not electricity generation share.
- All 136 archived year/value/source triples match the official live UNSD API. Verification URLs, response hashes and counts are in source_verification.json. No newer observations were introduced.
- Independent Decimal calculations confirm every start/end value, percentage-point change, relative change, mean, minimum/maximum and associated year. Source percentages and original floating calculation precision are retained.
- Turkmenistan has 34 live observations for 1990-2023 but no file in the original archive. Its historical exclusion rationale is unknown; unavailable data is not asserted as the reason.

## Original-output and figure comparisons

The regenerated cleaned_data.csv and country_summary.csv are **byte-identical** to the original archive. The regenerated 3600 x 2100 preferred comparison PNG is **byte-identical** to `analysis_output/png_versions/02_comparison_2023_v2_font30.png` (zero differing pixels). Thus the approved 30 pt comparison is retained exactly, with no redesign.

The old comparison PDF used 25 pt styling. The retained replacement PDF is generated from the same figure object as the 30 pt PNG, with identical data, colors, geometry and typography. PDFium 5.15.2 successfully rendered its single 864 x 504 point page (12 x 7 inches); visual inspection confirmed country labels, tick labels, bars, colors and border with no clipping. The PDF render was checked locally and is not a redundant published figure.

Dynamics and change chart values are unchanged. Tests inspect every annual x/y coordinate, every 2023 bar and every change bar against the source panel. The historical and change figures were visually checked after the requested Times New Roman, bold black text and rectangular-border adjustments. The change axis now contains its longest label. These documented styling changes account for their differences from the original PNGs.

## Reproduction and tests

A new virtual environment was created from CPython 3.13.1 and all versions in requirements.txt were installed successfully. `pip check` reported no broken requirements. The module ran from outside its directory. It was then run in a new empty temporary working directory with a new output directory: **all six output files were byte-identical**, including the PDF.

- New module: `python -B -m pytest -p no:cacheprovider renewable-energy-consumption/tests -q`: **13 passed** (final run 1.97 seconds). Includes nine invalid-data cases, frozen-file hashes, all-cell independent Decimal checks, wrong-indicator rejection and plot-value/style checks.
- Existing active repository suites: `python -B -m pytest -p no:cacheprovider generation-forecast/tests project-scenarios/tests lcoe-analysis/tests -q`: **62 passed** in 40.34 seconds. These ran with the existing Anaconda Python environment (versions recorded in reference_run.json), not the consumption module's dependency set. Archived snapshot tests and exploratory experiments under generation-forecast/outputs/archive were not rerun; they are historical artifacts. capacity-structure-2025 has no automated test suite.
- Original ZIP contents and all extracted-file SHA-256 values agree. The entire original folder, including its cached bytecode, remains unchanged.
- Only the new module and an appended root README entry are included in the publication commit; previous module files remain unchanged.

## Exclusions and limitations

The publication excludes the identical Uzbekistan copy, __pycache__ and bytecode, the two superseded comparison PNGs and the mismatched 25 pt PDF. No original files were deleted. The historical and change figures are retained as their final styled versions. No temporary files, virtual environments or font files are included.

The original source download date and country-selection rationale cannot be recovered. Source observations are estimates rounded by the provider. The module cannot independently audit the underlying energy balances or quantify their uncertainty. Exact pixels outside the tested font/OS/rendering environment are not guaranteed. See methodology.md and sources.md for interpretation and redistribution limits.

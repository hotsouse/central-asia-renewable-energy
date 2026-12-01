# Renewable energy in total final energy consumption

A frozen, reproducible analysis of SDG indicator **7.2.1 / EG_FEC_RNEW** for Kazakhstan, Kyrgyzstan, Tajikistan and Uzbekistan, 1990-2023. There are 136 observations, with 34 years per country. This measures the renewable share of **all final energy consumption**, not renewable electricity generation share. Source: **IEA (2025), World Energy Balances**, distributed through the **UNSD Global SDG Indicators Database / UN SDG Data Portal**. Reference: **UNdata**.

The original observations and calculations are preserved. No data were updated, interpolated or imputed. All 136 observations and their source attribution matched the live UNSD API on 1 December 2026. The original download date and the reason for selecting only four countries are unknown. Turkmenistan is absent from the supplied archive but has observations in the live database; its omission must not be interpreted as data unavailability.

| Country | 1990 (%) | 2023 (%) | Change (percentage points) |
|---|---:|---:|---:|
| Tajikistan | 29.63 | 36.54 | +6.91 |
| Kyrgyzstan | 7.93 | 29.32 | +21.39 |
| Kazakhstan | 1.41 | 2.13 | +0.72 |
| Uzbekistan | 1.30 | 1.44 | +0.14 |

## Reproduction

Tested with **CPython 3.13.1 on Windows**. From this module directory:

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python src/analyze_renewables.py
.venv/Scripts/python -m pytest tests -q
```

On Linux/macOS use `.venv/bin/python`. Install a legitimately licensed **Times New Roman** font locally before rendering. The program stops if Times New Roman Bold is missing; no proprietary font files are included. Font versions, FreeType and operating systems can affect raster pixels. Numerical reproduction does not require matching font rasterization.

Paths are resolved relative to the script, so reproduction works from another working directory:

```powershell
python /path/to/renewable-energy-consumption/src/analyze_renewables.py --output-dir /path/to/new-results
```

No network access is used during reproduction. Explicitly select a different input directory with `--data-dir`; do not silently replace the frozen extracts with a newer release.

## Files

- `data/`: four original, byte-preserved, verified UNSD CSV extracts.
- `src/analyze_renewables.py`: strict validation, original summary formulas and figure generation.
- `outputs/cleaned_data.csv`: sorted country-year panel, original English column names.
- `outputs/country_summary.csv`: original summary schema and precision.
- `outputs/figures/`: one final PNG per chart plus a matching 30 pt comparison PDF.
- `tests/`: independent decimal calculations, malformed-data rejection and checks of every plotted coordinate/bar.
- `docs/methodology.md`: formulas, styling and scientific limitations.
- `docs/sources.md`: provenance, retrieval and redistribution terms.
- `docs/validation.md`: publication checks, original comparisons and repository test results.
- `docs/original_artifacts.json`: SHA-256 inventory of the untouched original folder.
- `docs/source_verification.json`: dated live API comparisons, including the Turkmenistan availability check.
- `docs/reference_run.json`: environment and final artifact hashes.
- `docs/file_inventory.txt`: final module file list.

The preferred comparison preserves the approved **30 pt bold Times New Roman** geometry, country colors and rectangular border. Its PNG and PDF are produced from the same figure object. Historical dynamics and change charts retain their data, chart types and country colors; their typography is adjusted to the requested bold black Times New Roman style. See the exact comparisons and limitations in [validation](docs/validation.md).

## Reuse

These are SDG indicator extracts, not the underlying World Energy Balances database. Redistribution follows the [UNdata attribution terms](https://data.un.org/Host.aspx?Content=UNdataUse), linked for UNSD including SDG data by the [UN-Water terms](https://www.sdg6data.org/en/about/terms-of-use). Retain attribution to IEA (2025), World Energy Balances; UNSD Global SDG Indicators Database; and UNdata. This module does not grant rights to other IEA datasets. [Full source and rights assessment](docs/sources.md).

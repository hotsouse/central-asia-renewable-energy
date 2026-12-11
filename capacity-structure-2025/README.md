# Renewable electricity capacity composition in 2025

This module presents the composition of reported on-grid installed capacity in Kazakhstan, Kyrgyzstan, Tajikistan and Uzbekistan for renewable hydropower, solar photovoltaic and onshore wind. The [capacity composition figure](outputs/04_capacity_structure_2025_font30.png) plots the corresponding shares. The [derived table](outputs/capacity_composition.csv) records the source capacities in MW and the calculated percentages.

For each country, the script sums reported on-grid MW by technology and divides each technology by the sum for the three selected technologies. This author-defined scope compares the installed mix of hydro, solar PV and onshore wind on a common basis. The resulting percentages describe reported capacity shares. They cannot establish electricity generation shares or the mix of all renewable technologies. Kazakhstan's denominator is 6,081.92 MW. Its 1.77 MW of bioenergy is outside the selected denominator. The source marks onshore wind in Kyrgyzstan and Tajikistan with hyphens. Their values and percentages are blank in the table. The corresponding segments have zero width in the historical rendering. Its axis describes renewable capacity share, which here refers to the selected technologies with reported values.

## Source and terms

Source: International Renewable Energy Agency (IRENA), IRENASTAT, Electricity capacity statistics by country/area, technology, grid connection and year (C-ELECCAP), exported 8 September 2026. The data-derived outputs are provided for attributed non-commercial research under the applicable IRENA terms. IRENA does not endorse this analysis. [IRENASTAT data portal](https://www.irena.org/Data/Downloads/IRENASTAT) · [IRENA terms and conditions](https://www.irena.org/terms-and-conditions)

## Reproduction

Both modes use Python 3.12, the pinned dependencies and an installed Times New Roman Bold face. The original CSV is absent from the repository. The public catalogue serves later tables and no public retrieval path for the exact snapshot was verified. Readers with authorized access can place the file at `data/C-ELECCAP_20260908-055900.csv` and check its SHA-256:

```text
64df8396a4258e64673439b6bb9d10c6aa286bd5f4eb22cedc0c0bee65d3c40a
```

From this module directory, run:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -B reproduce.py --from-derived-table
```

This command plots the percentages in the derived table, with blank shares rendered as zero-width segments. It writes the figure to `build/`. Set `TNR_FONT_DIR` to the directory containing the font if needed. For primary-data reproduction, verify the original export against the digest above and run `.venv/bin/python -B reproduce.py` to recompute the percentages before plotting.

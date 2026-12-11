"""Render the 2025 capacity composition from either documented input."""
import argparse
import csv
from pathlib import Path
import os
import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager
import matplotlib.pyplot as plt
import numpy as np

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "build"

COUNTRIES = ["Kazakhstan", "Kyrgyzstan", "Tajikistan", "Uzbekistan"]
PLOT_TECHNOLOGIES = ["Hydropower", "Solar PV", "Wind"]
TECH_MAP = {
    "Renewable hydropower": "Hydropower",
    "Solar photovoltaic": "Solar PV",
    "Onshore wind energy": "Wind",
    "Bioenergy": "Bioenergy",
}

font_dir = Path(os.environ.get("TNR_FONT_DIR", "/System/Library/Fonts/Supplemental"))
for font in sorted(font_dir.glob("Times New Roman*.ttf")):
    font_manager.fontManager.addfont(font)
font_manager.findfont(font_manager.FontProperties(family="Times New Roman", weight="bold"),
                      fallback_to_default=False)

plt.rcParams.update({
    "font.family": "Times New Roman",
    "font.size": 25,
    "font.weight": "bold",
    "axes.titlesize": 25,
    "axes.labelsize": 25,
    "xtick.labelsize": 25,
    "ytick.labelsize": 25,
    "legend.fontsize": 25,
    "figure.dpi": 120,
    "savefig.dpi": 300,
})


def save(fig, filename):
    OUTPUT_DIR.mkdir(exist_ok=True)
    fig.savefig(OUTPUT_DIR / filename, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def primary_shares():
    import pandas as pd

    data = pd.read_csv(DATA_DIR / "C-ELECCAP_20260908-055900.csv", skiprows=[0])
    value_col = "Electricity capacity statistics"
    data[value_col] = pd.to_numeric(data[value_col], errors="coerce")
    data = data[(data["Year"] == 2025) & data["Country/area"].isin(COUNTRIES)]

    data = data[data["Technology"].isin(TECH_MAP)].copy()
    structure = data.pivot_table(index="Country/area", columns="Technology", values=value_col, aggfunc="sum").fillna(0)
    structure = structure.reindex(COUNTRIES).fillna(0)
    structure = structure.rename(columns=TECH_MAP)
    for col in PLOT_TECHNOLOGIES:
        if col not in structure.columns:
            structure[col] = 0.0
    structure = structure[PLOT_TECHNOLOGIES]
    totals = structure.sum(axis=1)
    shares = structure.div(totals.replace(0, np.nan), axis=0) * 100
    return {label: shares[label].fillna(0).to_numpy() for label in PLOT_TECHNOLOGIES}



def derived_shares():
    with (BASE_DIR / "outputs" / "capacity_composition.csv").open(newline="") as table:
        shares = {
            (row["country"], TECH_MAP[row["technology"]]):
            float(row["share_of_reported_selected_capacity_percent"] or 0)
            for row in csv.DictReader(table)
        }
    return {
        label: [shares[country, label] for country in COUNTRIES]
        for label in PLOT_TECHNOLOGIES
    }


def plot_capacity_structure(
    shares,
    font_size=25,
    label_pad=165,
    filename="04_capacity_structure_2025.png",
    legend_y=1.16,
):
    fig, ax = plt.subplots(figsize=(12, 6.8))
    left = np.zeros(len(COUNTRIES))
    for label in PLOT_TECHNOLOGIES:
        vals = shares[label]
        ax.barh(COUNTRIES, vals, left=left, label=label, edgecolor="white", linewidth=0.8)
        left += vals

    ax.set_xlim(0, 100)
    ax.invert_yaxis()
    ax.set_xlabel("Share of renewable capacity (%)", fontweight="bold", fontsize=font_size)
    ax.set_ylabel("")
    ax.tick_params(axis="y", pad=label_pad, labelsize=font_size)
    ax.tick_params(axis="x", labelsize=font_size)
    for tick in ax.get_yticklabels():
        tick.set_horizontalalignment("left")
    for tick in ax.get_xticklabels() + ax.get_yticklabels():
        tick.set_fontweight("bold")
    ax.set_title("")
    ax.grid(axis="x", alpha=0.22)
    ax.spines["top"].set_visible(True)
    ax.spines["right"].set_visible(True)
    ax.legend(frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, legend_y), fontsize=font_size)

    ax.set_xlim(0, 100)

    fig.tight_layout(rect=[0, 0.04, 1, 0.95])
    save(fig, filename)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-derived-table", action="store_true",
                        help="Render from the archived shares instead of the IRENASTAT extract.")
    args = parser.parse_args()
    if args.from_derived_table:
        shares = derived_shares()
    else:
        shares = primary_shares()
    plot_capacity_structure(
        shares,
        font_size=30,
        label_pad=165,
        filename="04_capacity_structure_2025_font30.png",
        legend_y=1.32,
    )

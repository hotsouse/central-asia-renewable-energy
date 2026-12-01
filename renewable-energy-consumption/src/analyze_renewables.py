"""Reproduce the frozen SDG 7.2.1 analysis without downloading revised data."""
from pathlib import Path
import argparse
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
COUNTRIES = {398: "Kazakhstan", 417: "Kyrgyzstan", 762: "Tajikistan", 860: "Uzbekistan"}
COLORS = {"Kazakhstan": "#176b87", "Kyrgyzstan": "#f28e2b", "Tajikistan": "#5b8e7d", "Uzbekistan": "#c94c4c"}

def validate_data(data):
    """Reject invalid, conflicting or incomplete country-year panels."""
    keys = ["GeoAreaCode", "TimePeriod"]
    if data.isna().any().any():
        raise ValueError("Missing country, year or value")
    if data.duplicated(keys).any():
        raise ValueError("Duplicate or conflicting country-year records")
    if not data["Value"].between(0, 100).all():
        raise ValueError("Share outside percentage bounds [0, 100]")
    expected = {(c, y) for c in COUNTRIES for y in range(1990, 2024)}
    if set(map(tuple, data[keys].to_numpy())) != expected:
        raise ValueError("Expected four countries and complete annual coverage 1990-2023")
    if not all(COUNTRIES[c] == n for c, n in zip(data.GeoAreaCode, data.GeoAreaName)):
        raise ValueError("Country code/name mismatch")
    return data.sort_values(["GeoAreaName", "TimePeriod"]).reset_index(drop=True)

def load_data(data_dir=ROOT / "data"):
    frames = []
    for code in COUNTRIES:
        frame = pd.read_csv(Path(data_dir) / f"series-EG_FEC_RNEW-{code}.csv")
        for col, expected in {"SeriesCode": "EG_FEC_RNEW", "Indicator": "7.2.1", "[Units]": "PERCENT", "Source": "IEA (2025), World Energy Balances", "[Nature]": "E", "[Reporting Type]": "G"}.items():
            if not frame[col].eq(expected).all():
                raise ValueError(f"Unexpected source metadata: {col}")
        frames.append(frame[["GeoAreaCode", "GeoAreaName", "TimePeriod", "Value"]])
    data = pd.concat(frames, ignore_index=True)
    for col in ["GeoAreaCode", "TimePeriod", "Value"]:
        data[col] = pd.to_numeric(data[col], errors="raise")
    return validate_data(data)

def make_summary(data: pd.DataFrame) -> pd.DataFrame:
    records = []
    for country, group in data.groupby("GeoAreaName", sort=True):
        first = group.iloc[0]
        last = group.iloc[-1]
        maximum = group.loc[group["Value"].idxmax()]
        minimum = group.loc[group["Value"].idxmin()]
        records.append(
            {
                "Country": country,
                "Start year": int(first["TimePeriod"]),
                "Start share (%)": first["Value"],
                "End year": int(last["TimePeriod"]),
                "End share (%)": last["Value"],
                "Change (percentage points)": last["Value"] - first["Value"],
                "Relative change (%)": (last["Value"] / first["Value"] - 1) * 100,
                "Average share (%)": group["Value"].mean(),
                "Minimum (%)": minimum["Value"],
                "Minimum year": int(minimum["TimePeriod"]),
                "Maximum (%)": maximum["Value"],
                "Maximum year": int(maximum["TimePeriod"]),
            }
        )
    return pd.DataFrame(records).sort_values("End share (%)", ascending=False)


def comparison_figure(
    latest: pd.DataFrame,
    colors: dict[str, str],
    font_size: int = 30,
):
    left_margin = 0.19 if font_size <= 25 else 0.22
    right_margin = 0.98
    country_label_x = (0.015 - left_margin) / (1 - left_margin - 0.02)
    bottom_margin = 0.14 if font_size <= 25 else 0.18
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.barh(
        latest["Country"],
        latest["End share (%)"],
        color=[colors[c] for c in latest["Country"]],
        height=0.68,
    )
    ax.tick_params(axis="y", labelleft=False)
    ax.set_xlabel(
        "Share (%)",
        fontname="Times New Roman",
        fontsize=font_size,
        fontweight="bold",
        labelpad=12,
    )
    ax.set_xlim(0, max(latest["End share (%)"]) * 1.12)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#E5E7EB", linewidth=0.9)
    ax.grid(axis="y", visible=False)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color("#333333")
        spine.set_linewidth(1)
    ax.tick_params(
        axis="both",
        labelsize=font_size,
        length=5,
        width=1,
        color="#333333",
        pad=10,
    )
    for label in ax.get_xticklabels():
        label.set_fontname("Times New Roman")
        label.set_fontweight("bold")
    for position, country in enumerate(latest["Country"]):
        ax.text(
            country_label_x,
            position,
            country,
            transform=ax.get_yaxis_transform(),
            ha="left",
            va="center",
            fontname="Times New Roman",
            fontsize=font_size,
            fontweight="bold",
            clip_on=False,
        )
    fig.subplots_adjust(
        left=left_margin,
        right=right_margin,
        bottom=bottom_margin,
        top=0.97,
    )
    from matplotlib.text import Text
    for text in fig.findobj(Text):
        text.set_color("black")
    return fig



def format_text(fig):
    from matplotlib.text import Text
    for text in fig.findobj(Text):
        text.set_fontfamily("Times New Roman")
        text.set_fontweight("bold")
        text.set_color("black")
    for ax in fig.axes:
        ax.set_facecolor("white")
        for spine in ax.spines.values():
            spine.set_visible(True)
            spine.set_color("#333333")
            spine.set_linewidth(1)
    fig.set_facecolor("white")

def build_figures(data, summary):
    font_manager.findfont(font_manager.FontProperties(family="Times New Roman", weight="bold"), fallback_to_default=False)
    plt.style.use("seaborn-v0_8-whitegrid")
    figures = {}
    fig, ax = plt.subplots(figsize=(12, 6.5))
    for country, group in data.groupby("GeoAreaName"):
        ax.plot(group.TimePeriod, group.Value, linewidth=2.2, label=country, color=COLORS[country])
    ax.set_title("Renewable energy share in total final energy consumption")
    ax.set_xlabel("Year")
    ax.set_ylabel("Share (%)")
    ax.legend(ncol=4, frameon=False, loc="upper left")
    format_text(fig)
    fig.tight_layout()
    figures["01_dynamics_1990_2023"] = fig
    figures["02_comparison_2023_v2_font30"] = comparison_figure(summary.sort_values("End share (%)"), COLORS)
    fig, ax = plt.subplots(figsize=(10, 5.5))
    change = summary.sort_values("Change (percentage points)")
    bars = ax.barh(change.Country, change["Change (percentage points)"], color=[COLORS[c] for c in change.Country])
    ax.bar_label(bars, fmt="%+.2f pp", padding=4)
    ax.axvline(0, color="#333333", linewidth=0.8)
    ax.set_title("Change between 1990 and 2023")
    ax.set_xlabel("Percentage points")
    # Keep the longest annotation inside the border.
    ax.set_xlim(0, change["Change (percentage points)"].max() * 1.14)
    format_text(fig)
    fig.tight_layout()
    figures["03_change_1990_2023"] = fig
    return figures

def run(data_dir=ROOT / "data", output_dir=ROOT / "outputs"):
    output_dir = Path(output_dir)
    figures_dir = output_dir / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)
    data = load_data(data_dir)
    summary = make_summary(data)
    data.to_csv(output_dir / "cleaned_data.csv", index=False)
    summary.to_csv(output_dir / "country_summary.csv", index=False)
    for name, fig in build_figures(data, summary).items():
        fig.savefig(figures_dir / (name + ".png"), dpi=300 if "font30" in name else 180)
        if "font30" in name:
            fig.savefig(figures_dir / (name + ".pdf"), metadata={"CreationDate": None, "ModDate": None})
        plt.close(fig)
    return data, summary

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "outputs")
    args = parser.parse_args()
    data, summary = run(args.data_dir, args.output_dir)
    print(summary.to_string(index=False))

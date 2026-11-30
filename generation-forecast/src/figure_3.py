"""Redraw Figure 3 from the published tables. No models are fitted."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager, ft2font
from matplotlib.colors import to_rgb
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.text import Text
from matplotlib.ticker import StrMethodFormatter
import numpy as np
import pandas as pd

from figure_s1 import COLORS, COUNTRIES, ROOT

HISTORY_COMPONENTS = ["hydro_other", "gen_solar", "gen_wind"]
FORECAST_COMPONENTS = ["hydro_other_GWh", "solar_GWh", "wind_GWh"]
COMPONENT_LABELS = ["Hydropower and other renewables", "Solar", "Wind"]
SHADES = (0, 0.29, 0.55)
INTERVAL_COLOR = "#283844"
INTERVAL_ALPHA = 0.24


def layer_colors(color):
    rgb = np.array(to_rgb(color))
    return [rgb + (1 - rgb) * shade for shade in SHADES]


def plot_country(ax, country, color, history, forecast):
    h = history.loc[
        (history.country == country) & (history.year <= 2024) & history.ren.notna()
    ].sort_values("year")
    q = forecast.loc[forecast.country == country].sort_values("year")
    np.testing.assert_array_equal(h.year, np.arange(2000, 2025))
    np.testing.assert_array_equal(q.year, np.arange(2025, 2051))

    components = np.vstack([h[HISTORY_COMPONENTS], q[FORECAST_COMPONENTS]])
    years = np.r_[h.year, q.year]
    totals = np.r_[h.ren, q.central_GWh]
    if not np.isfinite(components).all() or (components < 0).any():
        raise ValueError(f"{country}: invalid generation components")
    np.testing.assert_allclose(components.sum(axis=1), totals, rtol=0, atol=1e-9)
    low, high = q.lo80_GWh.to_numpy(), q.hi80_GWh.to_numpy()
    if not (np.isfinite(low) & np.isfinite(high) & (low <= high)).all():
        raise ValueError(f"{country}: invalid 80% interval")

    # Join consecutive annual values with straight segments. The original
    # transition marker falls halfway along the 2024–2025 segment.
    ax.stackplot(years, components.T, colors=layer_colors(color), linewidth=0)
    ax.fill_between(q.year, low, high, color=INTERVAL_COLOR, alpha=INTERVAL_ALPHA,
                    linewidth=0, zorder=3)
    outline = np.array(to_rgb(color)) * 0.56
    ax.plot(h.year, h.ren, color=outline, linewidth=2.3, zorder=4)
    ax.plot(q.year, q.central_GWh, color=outline, linewidth=2.6,
            linestyle=(0, (5, 2.5)), zorder=4)
    ax.axvline(2024.5, color="#535b61", linewidth=1.5, linestyle=":", zorder=5)
    for year, label in [(2012, "Historical observations"), (2037, "Forecast")]:
        ax.text(year, 0.92, label, transform=ax.get_xaxis_transform(),
                ha="center", va="top")

    ax.set_title(country, loc="left", pad=13, fontsize=36)
    ax.set(xlim=(1999, 2051), xticks=[2000, 2010, 2020, 2030, 2040, 2050])
    if country == "Uzbekistan":
        ax.set(ylim=(0, 450000), yticks=np.arange(0, 400001, 100000))
    else:
        ax.set(ylim=(0, 60000), yticks=np.arange(0, 60001, 15000))
    if max(totals.max(), high.max()) >= ax.get_ylim()[1]:
        raise ValueError(f"{country}: generation extends beyond the plotting range")
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.tick_params(length=6, width=1, pad=12)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#dce1e4", linewidth=0.8)
    for spine in ax.spines.values():
        spine.set(color="#343a40", linewidth=1)


def build_figure(history, forecast, font_file):
    font_manager.fontManager.addfont(str(font_file))
    font = ft2font.FT2Font(str(font_file))
    if (font.family_name, font.style_name) != ("Times New Roman", "Bold"):
        raise ValueError("Supply the Times New Roman Bold font file.")

    with matplotlib.rc_context({
        "font.family": "Times New Roman", "font.weight": "bold", "font.size": 30,
        "text.color": "black", "axes.labelcolor": "black", "xtick.color": "black",
        "ytick.color": "black", "figure.facecolor": "white", "axes.facecolor": "white",
    }):
        fig, axes = plt.subplots(2, 2, figsize=(25, 16))
        fig.subplots_adjust(left=0.128, right=0.974, top=0.929, bottom=0.155,
                            wspace=0.20, hspace=0.29)
        for ax, country, color in zip(axes.flat, COUNTRIES, COLORS):
            plot_country(ax, country, color, history, forecast)
        fig.supxlabel("Year", x=0.551, y=0.077, fontsize=32)
        fig.supylabel("Renewable generation (GWh/year)", x=0.031, y=0.542, fontsize=32)
        handles = [
            Patch(facecolor=color, label=label)
            for color, label in zip(layer_colors("#39424a"), COMPONENT_LABELS)
        ]
        handles += [
            Line2D([], [], color="#343a40", linewidth=2.6, linestyle=(0, (5, 2.5)),
                   label="Central forecast (mean)"),
            Patch(facecolor=INTERVAL_COLOR, alpha=INTERVAL_ALPHA,
                  label="Conditional model-based 80% interval"),
        ]
        fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.022),
                   ncol=len(handles), frameon=False, borderaxespad=0,
                   handlelength=1.1, handletextpad=0.5, columnspacing=0.8)

        fig.canvas.draw()
        for label in fig.findobj(Text):
            if label.get_visible() and label.get_text():
                props = label.get_fontproperties().copy()
                props.set_file(str(font_file))
                label.set_fontproperties(props)
                label.set_color("black")
        fig.canvas.draw()
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font-file", type=Path, required=True,
                        help="Path to the Times New Roman Bold font file")
    args = parser.parse_args()

    tables = ROOT / "outputs/tables"
    history = pd.read_csv(ROOT / "data/processed/prepared_data.csv")
    forecast = pd.read_csv(tables / "generation_forecast.csv")
    fig = build_figure(history, forecast, args.font_file)
    stem = ROOT / "outputs/figures/figure_3"
    stem.parent.mkdir(parents=True, exist_ok=True)
    with matplotlib.rc_context({"pdf.fonttype": 42}):
        for extension in (".pdf", ".png"):
            fig.savefig(stem.with_suffix(extension), dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    main()

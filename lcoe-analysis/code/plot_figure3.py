from datetime import datetime, timezone
import math
import os
import warnings

from common import RESULTS, WIND, PV

NAME = 'FIGURE_3_LCOE'


def draw(summary, directory=RESULTS, formats=('png', 'pdf')):
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import font_manager, pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch, Rectangle
    from matplotlib.ticker import MultipleLocator

    requested = os.getenv('LCOE_TNR_BOLD')
    if requested:
        font_manager.fontManager.addfont(requested)
    try:
        font_path = font_manager.findfont(
            font_manager.FontProperties(family='Times New Roman', weight='bold'),
            fallback_to_default=False)
        family = font_manager.FontProperties(fname=font_path).get_name()
    except ValueError:
        warnings.warn('Times New Roman Bold unavailable. Rendering with Liberation Serif or DejaVu Serif.')
        font_path = font_manager.findfont(
            font_manager.FontProperties(family=['Liberation Serif', 'DejaVu Serif'], weight='bold'))
        family = font_manager.FontProperties(fname=font_path).get_name()
    font = font_manager.FontProperties(family=family, fname=font_path, size=30, weight='bold')
    with matplotlib.rc_context({'font.family': family, 'font.weight': 'bold', 'font.size': 30,
                                'axes.labelweight': 'bold', 'text.color': 'black',
                                'axes.labelcolor': 'black', 'xtick.color': 'black',
                                'ytick.color': 'black', 'pdf.fonttype': 42,
                                'svg.fonttype': 'none', 'svg.hashsalt': NAME}):
        fig, ax = plt.subplots(figsize=(18, 10), facecolor='white')
        fig.subplots_adjust(left=.23, right=.98, bottom=.16, top=.85)
        coords = []
        for tech, y, color in ((WIND, 2, '#ff7900'), (PV, 1, '#009bdf')):
            mean, median, p05, p25, p75, p95 = summary[tech]
            box = Rectangle((p25, y - .2), p75 - p25, .4,
                            facecolor=color, edgecolor=color, alpha=.82, linewidth=1.5, zorder=3)
            box.set_gid(f'{tech.lower().replace(" ", "-")}-iqr')
            ax.add_patch(box)
            ax.hlines([y, y], [p05, p75], [p25, p95], color=color, linewidth=1.8)
            ax.vlines([p05, p95], y - .105, y + .105, color=color, linewidth=1.8)
            ax.vlines(median, y - .2, y + .2, color='black', linewidth=2, zorder=4)
            ax.plot(mean, y, 'D', markerfacecolor='white', markeredgecolor='black',
                    markersize=8, markeredgewidth=1.7, zorder=5)
            coords.append((tech, y, p05, p25, median, p75, p95, mean))

        low, high = min(r[2] for r in coords), max(r[6] for r in coords)
        ax.set_xlim(min(10, 20 * math.floor((low - 4) / 20)),
                    150 if high + 4 <= 150 else 20 * math.ceil((high + 4) / 20))
        ax.set_ylim(.5, 2.5)
        ax.set_yticks([1, 2], [PV, WIND], fontproperties=font)
        ax.set_xlabel('LCOE (USD 2025/MWh)', fontproperties=font, labelpad=14)
        ax.xaxis.set_major_locator(MultipleLocator(20))
        for label in ax.get_xticklabels():
            label.set_fontproperties(font)
        ax.tick_params(axis='y', length=0, pad=10)
        ax.xaxis.grid(True, color='#e6e6e6', linewidth=.8, alpha=.6)
        ax.set_axisbelow(True)
        for spine in ax.spines.values():
            spine.set(color='#777777', linewidth=.9)
        handles = [
            Patch(facecolor='#b9b9b9', edgecolor='#777777', label='Box: P25–P75'),
            Line2D([], [], color='#555555', marker='|', markersize=15,
                   linewidth=1.8, label='Whiskers: P05–P95'),
            Line2D([], [], color='black', marker='D', markersize=8, markerfacecolor='white',
                   linestyle='None', label='Mean'),
        ]
        fig.legend(handles=handles, loc='upper center', bbox_to_anchor=(.56, .99), ncol=3,
                   frameon=False, columnspacing=1.0, handlelength=1.4, prop=font)
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        for item in [ax.xaxis.label, *ax.get_xticklabels(), *ax.get_yticklabels(), *fig.legends]:
            if not item.get_visible() or (hasattr(item, 'get_text') and not item.get_text()):
                continue
            bbox = item.get_window_extent(renderer)
            if item in ax.get_xticklabels() and not ax.get_xlim()[0] <= item.get_position()[0] <= ax.get_xlim()[1]:
                continue
            if not (bbox.x0 >= 0 and bbox.y0 >= 0 and bbox.x1 <= fig.bbox.width and bbox.y1 <= fig.bbox.height):
                raise ValueError('Figure text extends beyond the canvas')
        stamp = datetime(2025, 1, 1, tzinfo=timezone.utc)
        metadata = {'png': {'Software': 'FIGURE_3_CENTRAL_ASIA_LCOE'},
                    'pdf': {'CreationDate': stamp}, 'svg': {'Date': '2025-01-01'}}
        for ext in formats:
            fig.savefig(directory / f'{NAME}.{ext}', dpi=600, metadata=metadata[ext])
        plt.close(fig)
    return coords, family

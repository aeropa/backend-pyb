"""Illustrate how to use matplotlib to render a timeline as an SVG file.

The script draws ten consecutive time periods on a horizontal axis.  Each
period is shown as a coloured bar with its label alternating above and below
the axis so the chart stays readable.  The result is written as a vector SVG
using ``Figure.savefig(..., format="svg")``.
"""

import argparse
from datetime import date

import matplotlib

matplotlib.use("Agg")

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

PERIODS = [
    ("Discovery", date(2024, 1, 1), date(2024, 4, 30), "#4c72b0"),
    ("Research", date(2024, 5, 1), date(2024, 8, 31), "#dd8452"),
    ("Prototype", date(2024, 9, 1), date(2024, 12, 31), "#55a868"),
    ("Design", date(2025, 1, 1), date(2025, 4, 30), "#c44e52"),
    ("Build", date(2025, 5, 1), date(2025, 8, 31), "#8172b3"),
    ("Integration", date(2025, 9, 1), date(2025, 12, 31), "#937860"),
    ("Testing", date(2026, 1, 1), date(2026, 4, 30), "#da8bc3"),
    ("Pilot", date(2026, 5, 1), date(2026, 8, 31), "#8c8c8c"),
    ("Launch", date(2026, 9, 1), date(2026, 12, 31), "#ccb974"),
    ("Support", date(2027, 1, 1), date(2027, 4, 30), "#64b5cd"),
]


def build_timeline(periods, output):
    fig, ax = plt.subplots(figsize=(14, 5.5))

    y_axis = 0
    bar_height = 0.34

    for index, (label, start, end, color) in enumerate(periods):
        left = mdates.date2num(start)
        right = mdates.date2num(end)
        width = right - left

        bar = Rectangle(
            (left, y_axis - bar_height / 2),
            width,
            bar_height,
            linewidth=0,
            facecolor=color,
            alpha=0.9,
            zorder=3,
        )
        ax.add_patch(bar)

        above = index % 2 == 0
        offset = 0.55 if above else -0.55
        va = "bottom" if above else "top"
        ax.annotate(
            label,
            xy=((left + right) / 2, y_axis + (bar_height / 2 if above else -bar_height / 2)),
            xytext=((left + right) / 2, y_axis + offset),
            ha="center",
            va=va,
            fontsize=11,
            fontweight="bold",
            color="#222222",
            arrowprops=dict(arrowstyle="-", color=color, linewidth=1.2),
        )
        ax.text(
            (left + right) / 2,
            y_axis + (offset + 0.18 if above else offset - 0.18),
            start.strftime("%b %Y") + " - " + end.strftime("%b %Y"),
            ha="center",
            va=va,
            fontsize=8.5,
            color="#555555",
        )

    ax.axhline(y_axis, color="#333333", linewidth=1.5, zorder=2)
    ax.set_ylim(-1.4, 1.4)
    ax.set_xlim(mdates.date2num(periods[0][1]), mdates.date2num(periods[-1][2]))

    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%Y"))
    ax.tick_params(axis="x", labelsize=9, colors="#444444", length=4)

    ax.set_yticks([])
    for spine in ("left", "right", "top"):
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_color("#bbbbbb")

    ax.set_title("Ten Time Periods", fontsize=18, fontweight="bold", pad=18)
    fig.text(
        0.5,
        0.02,
        "Example of exporting a matplotlib figure to SVG",
        ha="center",
        fontsize=9,
        color="#777777",
    )
    fig.tight_layout(rect=(0, 0.04, 1, 1))

    fig.savefig(output, format="svg", bbox_inches="tight")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(
        description="Render a timeline of ten time periods to an SVG file."
    )
    parser.add_argument(
        "-o",
        "--output",
        default="timeline.svg",
        help="output SVG file (default: timeline.svg)",
    )
    args = parser.parse_args()

    build_timeline(PERIODS, args.output)
    print(f"Wrote timeline to {args.output}")


if __name__ == "__main__":
    main()

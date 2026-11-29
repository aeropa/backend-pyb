"""Animate the compound interest data as a timeline SVG.

Reads ``compound_interest.csv`` and writes a self-contained SVG whose
interest curves are drawn left-to-right over the year axis.  Data points
pop in as the animation passes them and a dot travels along each curve.

The animation uses SMIL (``<animate>`` / ``<animateMotion>``) so the SVG
works on its own without JavaScript or external libraries.
"""

import argparse
import csv
import math
from xml.sax.saxutils import escape

COLORS = (
    "#1f77b4",
    "#ff7f0e",
    "#2ca02c",
    "#d62728",
    "#9467bd",
    "#8c564b",
    "#e377c2",
    "#7f7f7f",
)


def read_series(path):
    """Return ``(years, labels, series)`` read from a wide CSV file."""
    with open(path, newline="") as handle:
        reader = csv.reader(handle)
        try:
            header = next(reader)
        except StopIteration:
            raise SystemExit(f"{path} is empty")

        if len(header) < 2:
            raise SystemExit(f"{path} needs a year column and at least one rate column")

        labels = []
        for name in header[1:]:
            text = name.strip()
            if text.startswith("rate_"):
                text = text[len("rate_"):]
            if text.endswith("pct"):
                text = text[:-3] + "%"
            labels.append(text.replace("_", " "))

        years = []
        series = [[] for _ in labels]
        for line_no, row in enumerate(reader, start=2):
            if not row or all(not cell.strip() for cell in row):
                continue
            try:
                year = int(float(row[0]))
                values = [float(cell) for cell in row[1:]]
            except ValueError as exc:
                raise SystemExit(f"{path}:{line_no}: {exc}") from exc
            if len(values) != len(series):
                raise SystemExit(
                    f"{path}:{line_no}: expected {len(series)} values, got {len(values)}"
                )
            years.append(year)
            for index, value in enumerate(values):
                series[index].append(value)

    if not years:
        raise SystemExit(f"{path} has no data rows")
    return years, labels, series


def _nice_step(value):
    if value <= 0:
        return 1.0
    exponent = math.floor(math.log10(value))
    fraction = value / (10 ** exponent)
    if fraction <= 1:
        nice = 1
    elif fraction <= 2:
        nice = 2
    elif fraction <= 2.5:
        nice = 2.5
    elif fraction <= 5:
        nice = 5
    else:
        nice = 10
    return nice * (10 ** exponent)


def _fmt_tick(value):
    if abs(value) >= 1000:
        return f"{value / 1000:g}k"
    return f"{value:g}"


def _fmt_money(value):
    return f"${value:,.0f}"


def _path_length(points):
    total = 0.0
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        total += math.hypot(x2 - x1, y2 - y1)
    return total or 1.0


def build_svg(years, labels, series, output, duration=12.0):
    width, height = 960, 600
    left, right, top, bottom = 105, 225, 90, 75
    plot_w = width - left - right
    plot_h = height - top - bottom
    right_edge = left + plot_w

    min_year, max_year = min(years), max(years)
    year_span = max(max_year - min_year, 1)
    max_value = max(max(values) for values in series)
    step = _nice_step(max_value / 5)
    y_max = step * 5
    while y_max < max_value:
        y_max += step

    def sx(year):
        return left + (year - min_year) / year_span * plot_w

    def sy(value):
        return top + plot_h - value / y_max * plot_h

    draw_until = 0.8

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="Helvetica, Arial, sans-serif" '
        f'role="img">',
        "<title>Compound interest timeline animation</title>",
        f"<desc>Animated SVG showing compound interest growth over "
        f"{year_span} years.</desc>",
        "<defs>",
        '<linearGradient id="background" x1="0" y1="0" x2="0" y2="1">',
        '<stop offset="0%" stop-color="#f8fbff"/>',
        '<stop offset="100%" stop-color="#eef3f9"/>',
        "</linearGradient>",
        "</defs>",
        f'<rect width="{width}" height="{height}" fill="url(#background)"/>',
        f'<text x="{width / 2}" y="38" text-anchor="middle" font-size="24" '
        f'font-weight="bold" fill="#0f172a">Compound Interest Timeline</text>',
        f'<text x="{width / 2}" y="62" text-anchor="middle" font-size="13" '
        f'fill="#64748b">Balance growth from year {min_year} to {max_year}</text>',
    ]

    tick = 0
    while tick <= y_max + step / 2:
        y = sy(tick)
        parts.append(
            f'<line x1="{left}" y1="{y:.2f}" x2="{right_edge}" y2="{y:.2f}" '
            f'stroke="#dbe4ee" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{left - 12}" y="{y + 4:.2f}" text-anchor="end" '
            f'font-size="12" fill="#64748b">{_fmt_tick(tick)}</text>'
        )
        tick += step

    x_step = 5 if year_span <= 60 else 10
    x_ticks = list(range(min_year, max_year + 1, x_step))
    if x_ticks[-1] != max_year:
        x_ticks.append(max_year)
    for year in x_ticks:
        x = sx(year)
        parts.append(
            f'<line x1="{x:.2f}" y1="{top}" x2="{x:.2f}" y2="{top + plot_h}" '
            f'stroke="#e8eef5" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{x:.2f}" y="{top + plot_h + 22}" text-anchor="middle" '
            f'font-size="12" fill="#64748b">{year}</text>'
        )

    parts.append(
        f'<line x1="{left}" y1="{top + plot_h}" x2="{right_edge}" '
        f'y2="{top + plot_h}" stroke="#94a3b8" stroke-width="1.5"/>'
    )
    parts.append(
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" '
        f'stroke="#94a3b8" stroke-width="1.5"/>'
    )
    parts.append(
        f'<text x="{left + plot_w / 2}" y="{height - 24}" text-anchor="middle" '
        f'font-size="14" fill="#334155">Year</text>'
    )
    parts.append(
        f'<text x="26" y="{top + plot_h / 2}" text-anchor="middle" font-size="14" '
        f'fill="#334155" transform="rotate(-90 26 {top + plot_h / 2})">Balance</text>'
    )

    parts.append(
        f'<line y1="{top}" y2="{top + plot_h}" stroke="#9aa7b8" stroke-width="1" '
        f'stroke-dasharray="3 5" opacity="0.55">'
        f'<animate attributeName="x1" values="{left};{right_edge};{right_edge}" '
        f'keyTimes="0;{draw_until};1" dur="{duration}s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" values="{left};{right_edge};{right_edge}" '
        f'keyTimes="0;{draw_until};1" dur="{duration}s" repeatCount="indefinite"/>'
        f"</line>"
    )

    for index, (label, values) in enumerate(zip(labels, series)):
        color = COLORS[index % len(COLORS)]
        points = [(sx(year), sy(value)) for year, value in zip(years, values)]
        path = "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in points)
        length = _path_length(points)

        parts.append(
            f'<path d="{path}" fill="none" stroke="{color}" stroke-width="3" '
            f'stroke-linecap="round" stroke-linejoin="round" '
            f'stroke-dasharray="{length:.2f}" stroke-dashoffset="{length:.2f}">'
            f'<animate attributeName="stroke-dashoffset" '
            f'values="{length:.2f};0;0" keyTimes="0;{draw_until};1" '
            f'dur="{duration}s" repeatCount="indefinite"/>'
            f"</path>"
        )

        for year, value in zip(years, values):
            fraction = (year - min_year) / year_span * draw_until
            fraction = min(max(fraction, 0.0), draw_until)
            x, y = sx(year), sy(value)
            if fraction <= 0:
                key_times = "0;0.004;1"
                opacity_values = "0;0.9;0.9"
            else:
                end = min(fraction + 0.004, 1.0)
                key_times = f"0;{fraction:.4f};{end:.4f};1"
                opacity_values = "0;0;0.9;0.9"
            parts.append(
                f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.4" fill="{color}" '
                f'opacity="0">'
                f'<animate attributeName="opacity" values="{opacity_values}" '
                f'keyTimes="{key_times}" dur="{duration}s" '
                f'repeatCount="indefinite"/></circle>'
            )

        parts.append(
            f'<circle r="6" fill="{color}" stroke="#ffffff" stroke-width="2">'
            f'<animateMotion path="{path}" dur="{duration}s" '
            f'repeatCount="indefinite" calcMode="linear" '
            f'keyPoints="0;1;1" keyTimes="0;{draw_until};1"/>'
            f'<animate attributeName="r" values="5;7;5" dur="1.2s" '
            f'repeatCount="indefinite"/></circle>'
        )

    legend_x = right_edge + 26
    legend_top = top + 4
    parts.append(
        f'<rect x="{legend_x - 12}" y="{legend_top}" width="{width - legend_x - 8}" '
        f'height="{46 + len(labels) * 46}" rx="10" fill="#f8fafc" '
        f'stroke="#e2e8f0" stroke-width="1"/>'
    )
    parts.append(
        f'<text x="{legend_x}" y="{legend_top + 24}" font-size="13" '
        f'font-weight="bold" fill="#334155">Final balance</text>'
    )
    for index, (label, values) in enumerate(zip(labels, series)):
        color = COLORS[index % len(COLORS)]
        y = legend_top + 52 + index * 46
        parts.append(
            f'<line x1="{legend_x}" y1="{y}" x2="{legend_x + 22}" y2="{y}" '
            f'stroke="{color}" stroke-width="3" stroke-linecap="round"/>'
        )
        parts.append(
            f'<text x="{legend_x + 30}" y="{y + 4}" font-size="13" '
            f'fill="#334155">{escape(label)} annual</text>'
        )
        parts.append(
            f'<text x="{legend_x + 30}" y="{y + 20}" font-size="11" '
            f'fill="#64748b">{_fmt_money(values[-1])}</text>'
        )

    parts.append(
        f'<text x="{left}" y="{height - 8}" font-size="10" fill="#94a3b8">'
        f"Animated compound interest data \u00b7 SMIL</text>"
    )
    parts.append("</svg>")

    with open(output, "w") as handle:
        handle.write("\n".join(parts) + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="Animate compound interest data as an SVG timeline."
    )
    parser.add_argument(
        "-i",
        "--input",
        default="compound_interest.csv",
        help="input CSV file (default: compound_interest.csv)",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="compound_interest_animation.svg",
        help="output animated SVG (default: compound_interest_animation.svg)",
    )
    parser.add_argument(
        "-d",
        "--duration",
        type=float,
        default=12.0,
        help="animation duration in seconds (default: 12)",
    )
    args = parser.parse_args()

    if args.duration <= 0:
        parser.error("--duration must be positive")

    years, labels, series = read_series(args.input)
    build_svg(years, labels, series, args.output, args.duration)
    print(f"Wrote {args.output} from {len(years)} rows in {args.input}")


if __name__ == "__main__":
    main()

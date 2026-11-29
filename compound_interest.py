import argparse
import csv

RATES = (0.03, 0.07, 0.10)
COLORS = ("#1f77b4", "#ff7f0e", "#2ca02c")


def simulate(principal, years, rates=RATES):
    rows = []
    for year in range(1, years + 1):
        rows.append([year] + [round(principal * (1 + rate) ** year, 2) for rate in rates])
    return rows


def _nice_step(value):
    if value <= 0:
        return 1.0
    exponent = 0
    while value >= 10:
        value /= 10
        exponent += 1
    while value < 1:
        value *= 10
        exponent -= 1
    if value <= 1:
        nice = 1
    elif value <= 2:
        nice = 2
    elif value <= 2.5:
        nice = 2.5
    elif value <= 5:
        nice = 5
    else:
        nice = 10
    return nice * (10 ** exponent)


def _fmt(value):
    if abs(value) >= 1000:
        return f"{value / 1000:g}k"
    return f"{value:g}"


def write_svg(rows, path, rates=RATES, colors=COLORS):
    width, height = 900, 520
    left, right, top, bottom = 90, 170, 40, 60
    plot_w = width - left - right
    plot_h = height - top - bottom

    years = [row[0] for row in rows]
    max_year = years[-1] if years else 1
    max_value = max(max(row[1:]) for row in rows) if rows else 1.0
    step = _nice_step(max_value / 5)
    y_max = step * 5
    while y_max < max_value:
        y_max += step

    def sx(year):
        return left + (year - 1) / max(max_year - 1, 1) * plot_w

    def sy(value):
        return top + plot_h - value / y_max * plot_h

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="Helvetica, Arial, sans-serif">',
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        f'<text x="{width / 2}" y="24" text-anchor="middle" font-size="18" '
        f'font-weight="bold">Compound Interest Over {max_year} Years</text>',
    ]

    tick = 0
    while tick <= y_max + step / 2:
        y = sy(tick)
        parts.append(
            f'<line x1="{left}" y1="{y:.2f}" x2="{left + plot_w}" y2="{y:.2f}" '
            f'stroke="#e5e5e5" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{left - 10}" y="{y + 4:.2f}" text-anchor="end" '
            f'font-size="12" fill="#555555">{_fmt(tick)}</text>'
        )
        tick += step

    x_step = 5 if max_year <= 50 else max(1, max_year // 10)
    year = 1
    while year <= max_year:
        x = sx(year)
        parts.append(
            f'<line x1="{x:.2f}" y1="{top}" x2="{x:.2f}" y2="{top + plot_h}" '
            f'stroke="#f0f0f0" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{x:.2f}" y="{top + plot_h + 20}" text-anchor="middle" '
            f'font-size="12" fill="#555555">{year}</text>'
        )
        year += x_step

    parts.append(
        f'<line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" '
        f'stroke="#333333" stroke-width="1.5"/>'
    )
    parts.append(
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" '
        f'stroke="#333333" stroke-width="1.5"/>'
    )
    parts.append(
        f'<text x="{left + plot_w / 2}" y="{height - 15}" text-anchor="middle" '
        f'font-size="14" fill="#333333">Year</text>'
    )
    parts.append(
        f'<text x="20" y="{top + plot_h / 2}" text-anchor="middle" font-size="14" '
        f'fill="#333333" transform="rotate(-90 20 {top + plot_h / 2})">Balance</text>'
    )

    for index, (rate, color) in enumerate(zip(rates, colors)):
        points = " ".join(
            f"{sx(row[0]):.2f},{sy(row[index + 1]):.2f}" for row in rows
        )
        label = f"{int(round(rate * 100))}%"
        parts.append(
            f'<polyline points="{points}" fill="none" stroke="{color}" '
            f'stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>'
        )
        legend_y = top + 10 + index * 24
        legend_x = left + plot_w + 25
        parts.append(
            f'<line x1="{legend_x}" y1="{legend_y}" x2="{legend_x + 24}" y2="{legend_y}" '
            f'stroke="{color}" stroke-width="3"/>'
        )
        parts.append(
            f'<text x="{legend_x + 32}" y="{legend_y + 5}" font-size="13" '
            f'fill="#333333">{label} annual</text>'
        )

    parts.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(parts) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Simulate compound interest.")
    parser.add_argument("-p", "--principal", type=float, default=1000.0,
                        help="starting principal (default: 1000)")
    parser.add_argument("-y", "--years", type=int, default=50,
                        help="number of years to simulate (default: 50)")
    parser.add_argument("-o", "--output", default="compound_interest.csv",
                        help="output CSV file (default: compound_interest.csv)")
    parser.add_argument("-s", "--svg", default="compound_interest.svg",
                        help="output SVG chart (default: compound_interest.svg)")
    args = parser.parse_args()

    rows = simulate(args.principal, args.years)
    header = ["year"] + [f"rate_{int(rate * 100)}pct" for rate in RATES]

    with open(args.output, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)

    write_svg(rows, args.svg)

    print(f"Wrote {len(rows)} rows to {args.output}")
    print(f"Wrote chart to {args.svg}")


if __name__ == "__main__":
    main()

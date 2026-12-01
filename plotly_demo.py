"""Illustrate how to use Plotly to build interactive and static charts.

The script reuses the compound-interest data from ``compound_interest.py`` and
builds the chart with ``plotly.graph_objects``, which needs nothing beyond
Plotly itself.  Each annual rate becomes a separate scatter trace so the traces
can be styled and added to the figure independently.

The interactive result is written as a standalone HTML file.  When ``kaleido``
is installed an SVG copy is produced as well, so the chart can be embedded in
documents just like the other examples in this repository.
"""

import argparse
import csv

import plotly.graph_objects as go

RATES = (0.03, 0.07, 0.10)
COLORS = ("#1f77b4", "#ff7f0e", "#2ca02c")


def simulate(principal, years, rates=RATES):
    rows = []
    for year in range(1, years + 1):
        rows.append([year] + [round(principal * (1 + rate) ** year, 2) for rate in rates])
    return rows


def build_figure(rows, rates=RATES, colors=COLORS):
    """Build a Plotly figure from the simulated rows."""
    years = [row[0] for row in rows]
    fig = go.Figure()

    for index, (rate, color) in enumerate(zip(rates, colors)):
        label = f"{int(round(rate * 100))}% annual"
        fig.add_trace(
            go.Scatter(
                x=years,
                y=[row[index + 1] for row in rows],
                name=label,
                mode="lines+markers",
                line=dict(color=color, width=2.5),
                marker=dict(color=color, size=5),
                hovertemplate="Year %{x}<br>Balance $%{y:,.2f}<extra>" + label + "</extra>",
            )
        )

    if years:
        fig.add_vline(
            x=years[-1],
            line_dash="dot",
            line_color="#999999",
            annotation_text=f"Year {years[-1]}",
            annotation_position="top",
        )

    fig.update_layout(
        title=f"Compound Interest Over {years[-1] if years else 0} Years",
        template="plotly_white",
        hovermode="x unified",
        xaxis_title="Year",
        yaxis_title="Balance",
        legend=dict(title="Annual rate", x=1.02, y=1, xanchor="left"),
        margin=dict(l=70, r=20, t=70, b=60),
    )
    return fig


def write_outputs(rows, html_path, svg_path=None, rates=RATES, colors=COLORS):
    fig = build_figure(rows, rates=rates, colors=colors)
    fig.write_html(html_path, include_plotlyjs="cdn")
    print(f"Wrote interactive chart to {html_path}")

    if svg_path:
        try:
            fig.write_image(svg_path, format="svg")
            print(f"Wrote static chart to {svg_path}")
        except (ValueError, ImportError) as exc:
            print(f"Skipped static export (install kaleido to enable it): {exc}")


def write_csv(rows, path, rates=RATES):
    header = ["year"] + [f"rate_{int(rate * 100)}pct" for rate in rates]
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description="Render a compound-interest chart with Plotly.")
    parser.add_argument("-p", "--principal", type=float, default=1000.0,
                        help="starting principal (default: 1000)")
    parser.add_argument("-y", "--years", type=int, default=50,
                        help="number of years to simulate (default: 50)")
    parser.add_argument("-c", "--csv", default="plotly_demo.csv",
                        help="output CSV file (default: plotly_demo.csv)")
    parser.add_argument("-o", "--html", default="plotly_demo.html",
                        help="output interactive HTML file (default: plotly_demo.html)")
    parser.add_argument("-s", "--svg", default="plotly_demo.svg",
                        help="output static SVG file (default: plotly_demo.svg)")
    parser.add_argument("--no-svg", action="store_true",
                        help="skip the static SVG export")
    args = parser.parse_args()

    rows = simulate(args.principal, args.years)
    write_csv(rows, args.csv)
    print(f"Wrote {len(rows)} rows to {args.csv}")

    write_outputs(rows, args.html, None if args.no_svg else args.svg)


if __name__ == "__main__":
    main()

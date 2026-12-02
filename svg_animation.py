"""Generate the same vector animation as two SVG files.

One file animates with SMIL (``<animate>``/``<animateMotion>``) and the other
uses CSS ``@keyframes``.  Both are plain SVG written without third-party
libraries so the two approaches can be compared side by side.
"""

import argparse
import math

WIDTH, HEIGHT = 800, 620
CX, CY = 400, 240
TRAVEL_PATH = "M 70 470 C 190 380, 300 520, 400 450 S 610 360, 730 460"

COLORS = (
    "#1f77b4",
    "#ff7f0e",
    "#2ca02c",
    "#d62728",
    "#9467bd",
    "#8c564b",
    "#e377c2",
    "#7f7f7f",
    "#bcbd22",
    "#17becf",
)

ORBITS = (
    (80, 8, "#1f77b4", 8.0),
    (125, 11, "#ff7f0e", 12.0),
    (170, 14, "#2ca02c", 16.0),
)

BAR_COUNT = 14
BAR_WIDTH = 24
BAR_GAP = 18
BAR_BASE = 590
BAR_STAGGER = 0.11
BAR_HEIGHTS = [
    round(30 + 32 * abs(math.sin(index * 0.85)), 1) for index in range(BAR_COUNT)
]


def _fmt(value, precision=1):
    return f"{value:.{precision}f}".rstrip("0").rstrip(".")


def _header(mode):
    label = "SMIL" if mode == "smil" else "CSS"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" font-family="Helvetica, Arial, sans-serif">',
        f"<title>SVG Animation - {label}</title>",
        f"<desc>An animated sun, orbiting planets, a travelling dot and equalizer "
        f"bars rendered with {label}.</desc>",
        "<defs>",
        '<radialGradient id="bg" cx="50%" cy="42%" r="75%">',
        '<stop offset="0%" stop-color="#0b1b33"/>',
        '<stop offset="100%" stop-color="#04070f"/>',
        "</radialGradient>",
        '<radialGradient id="sun" cx="50%" cy="50%" r="50%">',
        '<stop offset="0%" stop-color="#fff3b0"/>',
        '<stop offset="100%" stop-color="#ff9f1c"/>',
        "</radialGradient>",
    ]
    if mode == "css":
        parts.append("<style><![CDATA[" + _css() + "]]></style>")
    parts.append("</defs>")
    parts.append(f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#bg)"/>')
    parts.append(
        f'<text x="{_fmt(WIDTH / 2)}" y="40" text-anchor="middle" font-size="24" '
        f'font-weight="bold" fill="#e8f1ff">SVG Animation - {label}</text>'
    )
    return parts


def _css():
    orbit_rules = "\n".join(
        f".orbit-{index} {{ animation-duration: {_fmt(duration)}s; }}"
        for index, (_, _, _, duration) in enumerate(ORBITS)
    )
    return f"""
.sun-glow {{
  transform-box: fill-box;
  transform-origin: center;
  animation: glow 2.4s ease-in-out infinite;
}}
.sun-core {{
  transform-box: fill-box;
  transform-origin: center;
  animation: sun-pulse 2.4s ease-in-out infinite;
}}
.orbit {{
  transform-box: view-box;
  transform-origin: {CX}px {CY}px;
  animation: spin 12s linear infinite;
}}
{orbit_rules}
.planet {{
  transform-box: fill-box;
  transform-origin: center;
  animation: twinkle 1.6s ease-in-out infinite alternate;
}}
.traveler {{
  transform-box: fill-box;
  transform-origin: center;
  offset-path: path("{TRAVEL_PATH}");
  offset-rotate: 0deg;
  animation: travel 6s linear infinite,
             breathe 1.4s ease-in-out infinite;
}}
.bar {{
  transform-box: fill-box;
  transform-origin: bottom;
  animation: equalize 1.6s ease-in-out infinite alternate;
}}
@keyframes glow {{
  0%, 100% {{ transform: scale(1); opacity: 0.35; }}
  50% {{ transform: scale(1.35); opacity: 0.7; }}
}}
@keyframes sun-pulse {{
  0%, 100% {{ transform: scale(1); }}
  50% {{ transform: scale(1.16); }}
}}
@keyframes spin {{
  from {{ transform: rotate(0deg); }}
  to {{ transform: rotate(360deg); }}
}}
@keyframes twinkle {{
  from {{ transform: scale(0.8); }}
  to {{ transform: scale(1.2); }}
}}
@keyframes travel {{
  from {{ offset-distance: 0%; }}
  to {{ offset-distance: 100%; }}
}}
@keyframes breathe {{
  0%, 100% {{ r: 7; }}
  50% {{ r: 11; }}
}}
@keyframes equalize {{
  from {{ transform: scaleY(0.25); }}
  to {{ transform: scaleY(1); }}
}}
"""


def _sun(mode):
    parts = []
    if mode == "smil":
        parts.append(
            f'<circle cx="{CX}" cy="{CY}" r="70" fill="#ff9f1c">'
            '<animate attributeName="r" values="62;82;62" dur="2.4s" '
            'repeatCount="indefinite"/>'
            '<animate attributeName="opacity" values="0.25;0.6;0.25" dur="2.4s" '
            'repeatCount="indefinite"/></circle>'
        )
        parts.append(
            f'<circle cx="{CX}" cy="{CY}" r="46" fill="url(#sun)">'
            '<animate attributeName="r" values="46;53;46" dur="2.4s" '
            'repeatCount="indefinite"/></circle>'
        )
    else:
        parts.append(
            f'<circle class="sun-glow" cx="{CX}" cy="{CY}" r="70" '
            'fill="#ff9f1c" opacity="0.35"/>'
        )
        parts.append(
            f'<circle class="sun-core" cx="{CX}" cy="{CY}" r="46" '
            'fill="url(#sun)"/>'
        )
    return parts


def _orbits(mode):
    parts = []
    for index, (radius, dot, color, duration) in enumerate(ORBITS):
        parts.append(
            f'<circle cx="{CX}" cy="{CY}" r="{radius}" fill="none" '
            f'stroke="#3b587c" stroke-width="1" stroke-dasharray="4 7" '
            f'opacity="0.6"/>'
        )
        if mode == "smil":
            parts.append(
                f'<g><animateTransform attributeName="transform" type="rotate" '
                f'from="0 {CX} {CY}" to="360 {CX} {CY}" dur="{duration}s" '
                f'repeatCount="indefinite"/>'
                f'<circle cx="{CX + radius}" cy="{CY}" r="{dot}" fill="{color}">'
                f'<animate attributeName="r" values="{dot};{dot + 4};{dot}" '
                'dur="1.6s" repeatCount="indefinite"/></circle></g>'
            )
        else:
            parts.append(
                f'<g class="orbit orbit-{index}">'
                f'<circle class="planet" cx="{CX + radius}" cy="{CY}" r="{dot}" '
                f'fill="{color}"/></g>'
            )
    return parts


def _traveler(mode):
    if mode == "smil":
        return [
            '<circle cx="0" cy="0" r="9" fill="#ffffff" stroke="#111827" '
            'stroke-width="2">'
            f'<animateMotion path="{TRAVEL_PATH}" dur="6s" '
            'repeatCount="indefinite"/>'
            '<animate attributeName="r" values="7;11;7" dur="1.4s" '
            'repeatCount="indefinite"/></circle>'
        ]
    return [
        '<circle class="traveler" cx="0" cy="0" r="9" fill="#ffffff" '
        'stroke="#111827" stroke-width="2"/>'
    ]


def _bars(mode):
    total = BAR_COUNT * BAR_WIDTH + (BAR_COUNT - 1) * BAR_GAP
    start_x = (WIDTH - total) / 2
    parts = []
    for index, height in enumerate(BAR_HEIGHTS):
        x = start_x + index * (BAR_WIDTH + BAR_GAP)
        color = COLORS[index % len(COLORS)]
        if mode == "smil":
            low = round(height * 0.25, 1)
            begin = _fmt(index * BAR_STAGGER, precision=2)
            parts.append(
                f'<rect x="{_fmt(x)}" y="{_fmt(BAR_BASE - height)}" '
                f'width="{BAR_WIDTH}" height="{_fmt(height)}" rx="4" '
                f'fill="{color}">'
                f'<animate attributeName="height" values="{_fmt(low)};{_fmt(height)};'
                f'{_fmt(low)}" dur="1.6s" begin="-{begin}s" '
                'repeatCount="indefinite"/>'
                f'<animate attributeName="y" '
                f'values="{_fmt(BAR_BASE - low)};{_fmt(BAR_BASE - height)};'
                f'{_fmt(BAR_BASE - low)}" dur="1.6s" begin="-{begin}s" '
                'repeatCount="indefinite"/></rect>'
            )
        else:
            delay = _fmt(index * BAR_STAGGER, precision=2)
            parts.append(
                f'<rect class="bar" x="{_fmt(x)}" y="{_fmt(BAR_BASE - height)}" '
                f'width="{BAR_WIDTH}" height="{_fmt(height)}" rx="4" '
                f'fill="{color}" style="animation-delay:-{delay}s"/>'
            )
    return parts


def build_svg(mode, path):
    if mode not in ("smil", "css"):
        raise ValueError(f"unknown animation mode: {mode!r}")
    parts = _header(mode)
    parts.extend(_sun(mode))
    parts.extend(_orbits(mode))
    parts.extend(_traveler(mode))
    parts.extend(_bars(mode))
    parts.append("</svg>")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(parts) + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="Write one SMIL-animated and one CSS-animated SVG."
    )
    parser.add_argument(
        "--smil",
        default="animation_smil.svg",
        help="output SVG using SMIL (default: animation_smil.svg)",
    )
    parser.add_argument(
        "--css",
        default="animation_css.svg",
        help="output SVG using CSS (default: animation_css.svg)",
    )
    args = parser.parse_args()

    build_svg("smil", args.smil)
    build_svg("css", args.css)

    print(f"Wrote SMIL animation to {args.smil}")
    print(f"Wrote CSS animation to {args.css}")


if __name__ == "__main__":
    main()

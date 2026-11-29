"""Build a small Lottie animation and save it as JSON.

The scene shows a pulsing sun, orbiting planets, a looping comet, twinkling
stars and an animated equalizer.  It is written with ``python-lottie`` so the
same objects could also be exported to other formats.

Install the dependency once with::

    pip install lottie
"""

import argparse
import math

try:
    from lottie.exporters.core import export_lottie
    from lottie.objects import Animation, NVector, color_from_hex
    from lottie.objects.easing import Linear, Sigmoid
    from lottie.objects.layers import ShapeLayer
    from lottie.objects.properties import PositionValue, Value
    from lottie.objects.shapes import Ellipse, Fill, Group, Rect, Star, Stroke
except ImportError as exc:  # pragma: no cover - depends on the environment
    raise SystemExit("This demo needs python-lottie: pip install lottie") from exc

WIDTH, HEIGHT = 800, 600
FRAMES = 90
FPS = 30
CX, CY = 400, 260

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


def _color(value):
    return color_from_hex(value)


def _layer(name):
    layer = ShapeLayer()
    layer.name = name
    layer.in_point = 0
    layer.out_point = FRAMES
    return layer


def _ellipse_group(position, size, color, opacity=100):
    group = Group()
    group.add_shape(Ellipse(position=NVector(*position), size=NVector(*size)))
    fill = Fill(_color(color))
    fill.opacity = Value(opacity)
    group.add_shape(fill)
    return group


def _ring_group(position, size, color, width, opacity=100):
    group = Group()
    group.add_shape(Ellipse(position=NVector(*position), size=NVector(*size)))
    stroke = Stroke(_color(color), width)
    stroke.opacity = Value(opacity)
    group.add_shape(stroke)
    return group


def _add_background(animation):
    layer = _layer("Background")
    group = Group()
    group.add_shape(Rect(pos=NVector(WIDTH / 2, HEIGHT / 2), size=NVector(WIDTH, HEIGHT)))
    group.add_shape(Fill(_color("#04070f")))
    layer.add_shape(group)
    animation.add_layer(layer)


def _add_stars(animation):
    layer = _layer("Stars")
    positions = (
        (70, 90, 2.2),
        (150, 60, 1.5),
        (245, 120, 2.0),
        (330, 70, 1.2),
        (430, 110, 1.8),
        (520, 55, 1.4),
        (610, 100, 2.2),
        (700, 70, 1.6),
        (760, 150, 1.2),
        (95, 210, 1.5),
        (205, 185, 1.1),
        (300, 230, 1.3),
        (500, 205, 1.7),
        (590, 175, 1.2),
    )
    for index, (x, y, radius) in enumerate(positions):
        group = Group()
        group.transform.position = PositionValue(NVector(x, y))
        group.add_shape(Ellipse(position=NVector(0, 0), size=NVector(radius * 2, radius * 2)))
        fill = Fill(_color("#e8f1ff"))
        period = 45 if index % 2 else 90
        phase = index * 0.9
        for frame in range(0, FRAMES + 1, 10):
            angle = 2 * math.pi * frame / period + phase
            opacity = 25 + 70 * (0.5 + 0.5 * math.sin(angle))
            fill.opacity.add_keyframe(frame, opacity, Linear())
        group.add_shape(fill)
        layer.add_shape(group)
    animation.add_layer(layer)


def _add_sun(animation):
    layer = _layer("Sun")
    layer.transform.position = PositionValue(NVector(CX, CY))
    layer.add_shape(_ellipse_group((0, 0), (190, 190), "#ff9f1c", opacity=22))
    layer.add_shape(_ellipse_group((0, 0), (110, 110), "#ffd166"))
    layer.add_shape(_ellipse_group((0, 0), (58, 58), "#fff3b0", opacity=90))
    layer.transform.scale.add_keyframe(0, NVector(100, 100), Sigmoid())
    layer.transform.scale.add_keyframe(FRAMES // 2, NVector(112, 112), Sigmoid())
    layer.transform.scale.add_keyframe(FRAMES, NVector(100, 100), Sigmoid())
    animation.add_layer(layer)


def _add_orbits(animation):
    orbits = (
        (110, 8, "#1f77b4", 360),
        (165, 11, "#ff7f0e", -360),
        (220, 14, "#2ca02c", 720),
    )
    for index, (radius, dot, color, end_rotation) in enumerate(orbits):
        layer = _layer(f"Orbit {index + 1}")
        layer.transform.position = PositionValue(NVector(CX, CY))
        layer.add_shape(_ring_group((0, 0), (radius * 2, radius * 2), "#3b587c", 1.5, 55))
        layer.add_shape(_ellipse_group((radius, 0), (dot * 2, dot * 2), color))
        layer.transform.rotation.add_keyframe(0, 0, Linear())
        layer.transform.rotation.add_keyframe(FRAMES, end_rotation, Linear())
        animation.add_layer(layer)


def _add_equalizer(animation):
    layer = _layer("Equalizer")
    count, bar_width, gap, base = 12, 24, 14, 525
    total = count * bar_width + (count - 1) * gap
    start_x = (WIDTH - total) / 2
    heights = [40 + 70 * abs(math.sin(index * 0.9)) for index in range(count)]

    for index, height in enumerate(heights):
        group = Group()
        x = start_x + index * (bar_width + gap) + bar_width / 2
        group.transform.position = PositionValue(NVector(x, base))
        group.add_shape(
            Rect(pos=NVector(0, -height / 2), size=NVector(bar_width, height), rounded=5)
        )
        group.add_shape(Fill(_color(COLORS[index % len(COLORS)])))
        phase = index * 2.4
        for frame in range(0, FRAMES + 1, 6):
            scale = 0.28 + 0.72 * (0.5 + 0.5 * math.sin(2 * math.pi * frame / 30 + phase))
            group.transform.scale.add_keyframe(frame, NVector(100, scale * 100), Linear())
        layer.add_shape(group)
    animation.add_layer(layer)


def _add_comet(animation):
    layer = _layer("Comet")
    group = Group()
    star = Star()
    star.position = PositionValue(NVector(0, 0))
    star.inner_radius = Value(4)
    star.outer_radius = Value(10)
    star.inner_roundness = Value(20)
    star.outer_roundness = Value(20)
    star.points = Value(5)
    group.add_shape(star)
    group.add_shape(Fill(_color("#ffffff")))
    layer.add_shape(group)

    for step in range(17):
        t = step / 16
        angle = 2 * math.pi * t
        position = NVector(CX + 300 * math.sin(angle), 150 + 55 * math.sin(2 * angle))
        layer.transform.position.add_keyframe(FRAMES * t, position, Linear())
    layer.transform.rotation.add_keyframe(0, 0, Linear())
    layer.transform.rotation.add_keyframe(FRAMES, 360, Linear())
    animation.add_layer(layer)


def build_animation():
    animation = Animation(n_frames=FRAMES, framerate=FPS)
    animation.width = WIDTH
    animation.height = HEIGHT
    animation.name = "Lottie Example - Sun, Orbits and Equalizer"

    _add_comet(animation)
    _add_orbits(animation)
    _add_sun(animation)
    _add_equalizer(animation)
    _add_stars(animation)
    _add_background(animation)
    return animation


def main():
    parser = argparse.ArgumentParser(
        description="Write a demo Lottie animation as JSON."
    )
    parser.add_argument(
        "-o",
        "--output",
        default="lottie_example.json",
        help="output JSON file (default: lottie_example.json)",
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="indent the JSON output for easier reading",
    )
    args = parser.parse_args()

    animation = build_animation()
    export_lottie(animation, args.output, pretty=args.pretty)
    print(
        f"Wrote {args.output}: {len(animation.layers)} layers, "
        f"{FRAMES} frames at {FPS} fps"
    )


if __name__ == "__main__":
    main()

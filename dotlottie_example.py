"""Build the same demo animation and save it as a dotLottie archive.

The scene is defined in :mod:`lottie_example`; this script only changes the
output format.  Instead of a plain JSON file it writes a ``.lottie`` archive
containing ``manifest.json`` and ``animations/<id>.json``.

Install the dependency once with::

    pip install lottie
"""

import argparse

try:
    from lottie.exporters.dot_lottie import export_dotlottie
except ImportError as exc:  # pragma: no cover - depends on the environment
    raise SystemExit("This demo needs python-lottie: pip install lottie") from exc

from lottie_example import FPS, FRAMES, build_animation


def main():
    parser = argparse.ArgumentParser(
        description="Write a demo Lottie animation as a dotLottie archive."
    )
    parser.add_argument(
        "-o",
        "--output",
        default="dotlottie_example.lottie",
        help="output dotLottie file (default: dotlottie_example.lottie)",
    )
    parser.add_argument(
        "--id",
        default=None,
        help="animation id inside the archive (default: derived from its name)",
    )
    parser.add_argument("--author", default=None, help="archive author")
    parser.add_argument("--revision", type=int, default=None, help="file revision")
    parser.add_argument("--speed", type=float, default=1.0, help="playback speed")
    parser.add_argument(
        "--theme-color", default="#ffffff", help="theme color (default: #ffffff)"
    )
    parser.add_argument(
        "--no-loop",
        action="store_false",
        dest="loop",
        help="disable looping in the manifest",
    )
    args = parser.parse_args()

    animation = build_animation()
    export_dotlottie(
        animation,
        args.output,
        id=args.id,
        author=args.author,
        revision=args.revision,
        speed=args.speed,
        theme_color=args.theme_color,
        loop=args.loop,
    )
    print(
        f"Wrote {args.output}: {len(animation.layers)} layers, "
        f"{FRAMES} frames at {FPS} fps"
    )


if __name__ == "__main__":
    main()

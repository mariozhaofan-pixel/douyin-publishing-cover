#!/usr/bin/env python3
"""Validate decodable PNG/JPEG covers and their 3:4 / 4:3 dimensions.

Requires Pillow. This checks image data and dimensions, not text or composition.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

try:
    from PIL import Image, UnidentifiedImageError
except ImportError:
    Image = None
    IMAGE_ERRORS = (OSError, ValueError)
else:
    IMAGE_ERRORS = (OSError, ValueError, SyntaxError, UnidentifiedImageError, Image.DecompressionBombError)


def image_size(path: Path) -> tuple[int, int]:
    formats = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG"}
    expected_format = formats.get(path.suffix.lower())
    if expected_format is None:
        raise ValueError("supported formats are PNG and JPEG")
    if Image is None:
        raise ValueError("Pillow is required; install it in this Python environment: python -m pip install Pillow")

    with Image.open(path) as image:
        if image.format != expected_format:
            raise ValueError("image format does not match filename extension")
        image.verify()
    # verify() checks structure; decoding catches missing or truncated pixel data.
    with Image.open(path) as image:
        image.load()
        width, height = image.size
    if width <= 0 or height <= 0:
        raise ValueError("image dimensions must be positive")
    return width, height


def inspect(path: Path, expected: float, orientation: str, tolerance: float, min_short_edge: int) -> dict:
    if not path.is_file():
        return {"file": str(path), "ok": False, "error": "file not found"}
    try:
        width, height = image_size(path)
    except IMAGE_ERRORS as exc:
        return {"file": str(path), "ok": False, "error": str(exc)}

    ratio = width / height
    orientation_ok = width < height if orientation == "vertical" else width > height
    ratio_ok = abs(ratio - expected) <= tolerance
    size_ok = min(width, height) >= min_short_edge
    return {
        "file": str(path),
        "width": width,
        "height": height,
        "ratio": round(ratio, 4),
        "orientation": orientation,
        "orientation_ok": orientation_ok,
        "ratio_ok": ratio_ok,
        "size_ok": size_ok,
        "ok": orientation_ok and ratio_ok and size_ok,
    }


def nonnegative_finite(value: str) -> float:
    try:
        number = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a finite nonnegative number") from exc
    if not math.isfinite(number) or number < 0:
        raise argparse.ArgumentTypeError("must be a finite nonnegative number")
    return number


def positive_integer(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a positive integer") from exc
    if number <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vertical", required=True, type=Path)
    parser.add_argument("--horizontal", required=True, type=Path)
    parser.add_argument("--tolerance", type=nonnegative_finite, default=0.025,
                        help="absolute width/height ratio tolerance (default: 0.025)")
    parser.add_argument("--min-short-edge", type=positive_integer, default=720,
                        help="minimum shorter edge in pixels (default: 720)")
    args = parser.parse_args()

    results = {
        "vertical": inspect(args.vertical.resolve(), 3 / 4, "vertical", args.tolerance, args.min_short_edge),
        "horizontal": inspect(args.horizontal.resolve(), 4 / 3, "horizontal", args.tolerance, args.min_short_edge),
    }
    results["ok"] = results["vertical"]["ok"] and results["horizontal"]["ok"]
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0 if results["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

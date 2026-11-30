#!/usr/bin/env python3
"""Check that a screenshot is safe to commit to the docs.

Fails (exit 1) if the file:
  - isn't a real PNG;
  - wasn't made by finish-screenshot.py at the standard zoom (device pixel ratio 2) and, for a
    full page, the standard 1280x720 viewport;
  - isn't the standard full-page size, 1456x819 (or, with --crop, is smaller than 400x150);
  - is blank or close to one colour, or partly transparent;
  - is pixelated: scaled up smoothly (blurred edges) or blockily (duplicated pixel columns and rows);
  - went through JPEG compression (faint ringing next to text and borders);
  - shows text from the local hide list (.claude/screenshots.local.json, git-ignored), which
    names UI that customers don't see;
  - doesn't contain every --expect string in its recognized text.

    python3 .claude/scripts/validate-screenshot.py docs/<path>/images/<file>.png \
        --expect "Ignore rules" --expect "Add ignore rule"

How to take a screenshot that passes: .claude/reference/screenshots.md.

Text recognition uses macOS Vision through ocr.swift, next to this script. Use --expect for
plain-text labels you can see in the screenshot; two or three distinctive ones are enough.
Small pills and badges (such as "User") are often misread, so expect body text instead.
"""

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageStat

FULL_PAGE_SIZE = (1456, 819)  # a 1280x720 viewport captured with Claude in Chrome's zoom
FULL_PAGE_STAMP = "mode=full viewport=1280x720 dpr=2"  # written by finish-screenshot.py
CROP_STAMP = "mode=crop dpr=2"
MIN_CROP_SIZE = (400, 150)
MAX_DOMINANT_SHARE = 0.97  # docs screenshots are mostly white (up to ~93%); a blank page is ~100%
MIN_COLOURS = 64
MIN_STDDEV = 8.0  # grayscale standard deviation; a flat image is close to 0

# Thresholds measured on 2026-11-30 against real captures and degraded copies of them
# (upscaled from 50-90% size, bicubic and nearest-neighbour; JPEG at quality 60, 85 and 95).
LOCAL_LIST = Path(__file__).resolve().parent.parent / "screenshots.local.json"

MIN_CRISPNESS = 0.80  # real captures 0.82-0.90; smooth upscales 0.59-0.79
MAX_DUPLICATE_LINES = 0.08  # real captures 0.00-0.035; blocky upscales 0.10 and up
MAX_RINGING = 0.10  # real captures 0.054-0.065, gradients included; any JPEG round trip 0.128 and up


def normalise(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def crispness(gray: np.ndarray) -> float:
    """For strong edges, the share of a 3-pixel change that happens in one step.

    Sharp text and borders change in one pixel. Upscaling spreads the same change over two or
    three pixels, so the score drops.
    """
    step = np.abs(np.diff(gray, axis=1))
    across = np.abs(gray[:, 3:] - gray[:, :-3])
    strong = across > 96
    if not strong.any():
        return 1.0
    largest = np.maximum.reduce([step[:, :-2], step[:, 1:-1], step[:, 2:]])
    return float((largest[strong] / across[strong]).mean())


def duplicate_lines(gray: np.ndarray) -> float:
    """Share of pixel columns (and rows) that repeat their neighbour exactly, among those that
    contain text. Nearest-neighbour upscaling repeats them; a real capture almost never does.
    Returns the lower of the two directions, since upscaling repeats both."""
    shares = []
    for plane in (gray, gray.T):
        change = np.abs(np.diff(plane, axis=1))
        has_text = (np.abs(np.diff(plane, axis=0)) > 24).sum(axis=0)[1:] >= 3
        repeated = change.max(axis=0) == 0
        shares.append(float(repeated[has_text].mean()) if has_text.any() else 0.0)
    return min(shares)


def ringing(gray: np.ndarray) -> float:
    """Next to sharp edges (within 2 px, not on them), the share of pixels that differ from a
    neighbour by only 1-5 levels. JPEG leaves that faint ringing around text and borders. Soft
    gradients and shadows in illustrations sit away from sharp edges, so they don't count."""
    gradient = np.maximum(
        np.abs(np.diff(gray, axis=1))[:-1, :], np.abs(np.diff(gray, axis=0))[:, :-1]
    )
    edges = gradient > 64
    near = np.zeros_like(edges)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            near |= np.roll(np.roll(edges, dy, axis=0), dx, axis=1)
    zone = near & ~edges
    if not zone.any():
        return 0.0
    faint = (gradient > 0) & (gradient < 6)
    return float(faint[zone].mean())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("image", type=Path)
    parser.add_argument("--expect", action="append", default=[], help="text that must appear")
    parser.add_argument(
        "--crop",
        action="store_true",
        help="a cropped detail instead of a full page: any size from 400x150 up",
    )
    parser.add_argument(
        "--allow-line",
        action="append",
        default=[],
        help="a rejectLines entry this page legitimately shows on its own line",
    )
    args = parser.parse_args()

    failures = []
    path = args.image

    if not path.is_file():
        print(f"FAIL {path}: no such file")
        return 1
    if path.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
        failures.append("not a PNG file (check the extension isn't hiding a JPEG)")

    try:
        with Image.open(path) as probe:
            probe.verify()
        image = Image.open(path)
        image.load()
    except Exception as error:  # a truncated or corrupt file
        print(f"FAIL {path}: can't decode the image ({error})")
        return 1

    stamp = getattr(image, "text", {}).get("docs-screenshot")
    wanted = CROP_STAMP if args.crop else FULL_PAGE_STAMP
    if stamp is None:
        failures.append(
            "no capture record: make the image with finish-screenshot.py, which checks the page's "
            "zoom and viewport"
        )
    elif stamp != wanted:
        failures.append(f"captured as {stamp!r}, need {wanted!r}")

    width, height = image.size
    if args.crop:
        if width < MIN_CROP_SIZE[0] or height < MIN_CROP_SIZE[1]:
            failures.append(
                f"too small: {width}x{height}, need at least {MIN_CROP_SIZE[0]}x{MIN_CROP_SIZE[1]}"
            )
    elif (width, height) != FULL_PAGE_SIZE:
        failures.append(
            f"not the full-page size: {width}x{height}, need {FULL_PAGE_SIZE[0]}x{FULL_PAGE_SIZE[1]}"
            " (a 1280x720 viewport; use --crop only for a cropped detail)"
        )

    if "A" in image.getbands():
        alpha_mean = ImageStat.Stat(image.getchannel("A")).mean[0]
        if alpha_mean < 250:
            failures.append(f"partly transparent: mean alpha {alpha_mean:.0f} of 255")

    rgb = image.convert("RGB")
    sample = rgb.copy()
    sample.thumbnail((800, 800))
    colours = Counter(sample.getdata())
    dominant_share = colours.most_common(1)[0][1] / sum(colours.values())
    stddev = ImageStat.Stat(rgb.convert("L")).stddev[0]
    if dominant_share > MAX_DOMINANT_SHARE:
        failures.append(f"looks blank: {dominant_share:.0%} of pixels are one colour")
    if len(colours) < MIN_COLOURS:
        failures.append(f"looks blank: only {len(colours)} colours")
    if stddev < MIN_STDDEV:
        failures.append(f"looks flat: grayscale standard deviation {stddev:.1f}")

    gray = np.asarray(rgb.convert("L"), dtype=float)
    crisp, duplicates, noise = crispness(gray), duplicate_lines(gray), ringing(gray)
    if crisp < MIN_CRISPNESS:
        failures.append(f"blurry or scaled up: edge crispness {crisp:.2f}, need {MIN_CRISPNESS}")
    if duplicates > MAX_DUPLICATE_LINES:
        failures.append(
            f"pixelated: {duplicates:.0%} of text columns and rows repeat their neighbour"
        )
    if noise > MAX_RINGING:
        failures.append(f"JPEG artefacts: ringing {noise:.3f} next to edges, need at most {MAX_RINGING}")

    ocr = subprocess.run(
        ["swift", str(Path(__file__).with_name("ocr.swift")), str(path)],
        capture_output=True,
        text=True,
    )
    if ocr.returncode != 0:
        failures.append(f"text recognition failed: {ocr.stderr.strip()}")
        text = ""
    else:
        text = normalise(ocr.stdout)
        if not text:
            failures.append("no text recognized")
    lines = [normalise(line) for line in ocr.stdout.splitlines()]
    if LOCAL_LIST.is_file():
        hide_list = json.loads(LOCAL_LIST.read_text())
        allowed = {normalise(line) for line in args.allow_line}
        for reject in hide_list.get("rejectText", []):
            if normalise(reject) in text:
                failures.append(f"shows hidden-list text {reject!r}. Run hide-ui.py's script first")
        for reject in hide_list.get("rejectLines", []):
            if normalise(reject) in lines and normalise(reject) not in allowed:
                failures.append(f"shows hidden-list line {reject!r}. Run hide-ui.py's script first")
    else:
        print(f"WARN no local hide list at {LOCAL_LIST}: not checked for UI customers don't see")
    for expected in args.expect:
        if normalise(expected) not in text:
            failures.append(f"expected text not found: {expected!r}")

    summary = (
        f"{width}x{height}, top colour {dominant_share:.0%}, crispness {crisp:.2f}, "
        f"repeated lines {duplicates:.0%}, ringing {noise:.3f}, {len(ocr.stdout.splitlines())} text lines"
    )
    if failures:
        print(f"FAIL {path}: {summary}")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print(f"PASS {path}: {summary}; found {', '.join(repr(e) for e in args.expect) or 'no --expect'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

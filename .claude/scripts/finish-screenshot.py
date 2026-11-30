#!/usr/bin/env python3
"""Turn Claude in Chrome captures into a docs screenshot: check the page's size and zoom, remove
the pointer, and record how the image was made.

Full page (the standard): two captures of the whole 1280x720 viewport, with the pointer over two
different empty spots at least 200 pixels apart.

    python3 .claude/scripts/finish-screenshot.py --page '<page check>' \
        --out docs/<path>/images/<file>.png first.png second.png

Cropped detail (only when the person agreed to one): one capture, with the pointer outside it.

    python3 .claude/scripts/finish-screenshot.py --page '<page check>' --crop \
        --out docs/<path>/images/<file>.png capture.png

<page check> is the JSON that this returns in the page, run right before capturing:

    JSON.stringify({ w: innerWidth, h: innerHeight, dpr: devicePixelRatio })

The script refuses (exit 1) unless the device pixel ratio is exactly 2, which on a Mac screen
means Chrome page zoom at 100%, and, for a full page, the viewport is 1280x720 and both captures
are 1456x819. Every screenshot then renders the same CSS pixels at the same density and is
reduced by the same factor (2560 to 1456 wide). Nothing is ever scaled up.

The pointer: Claude in Chrome draws it into every capture. The two captures differ only where
each pointer is, so the script fills each from the other capture. It refuses if they differ
anywhere else (an animation, a toast, a hover state): retake both.

The result carries a `docs-screenshot` PNG text entry, such as
`mode=full viewport=1280x720 dpr=2`, which validate-screenshot.py requires. It records that the
check ran on what the page reported; it isn't proof against a hand-written --page value.
"""

import argparse
import json
import sys

import numpy as np
from PIL import Image
from PIL.PngImagePlugin import PngInfo

VIEWPORT = (1280, 720)
DEVICE_PIXEL_RATIO = 2
FULL_PAGE_SIZE = (1456, 819)
MAX_POINTER_SIZE = 80  # px on a side; the pointer is about 25x35 px in a 1456px-wide capture
PAD = 3  # include the pointer's soft edge
STAMP_KEY = "docs-screenshot"


def fail(message: str) -> int:
    print(f"FAIL {message}")
    return 1


def regions(mask: np.ndarray) -> list[tuple[int, int, int, int]]:
    """Bounding boxes (top, left, bottom, right) of the connected areas in a boolean mask,
    joining pixels that are up to PAD apart."""
    height, width = mask.shape
    seen = np.zeros_like(mask)
    boxes = []
    for y, x in zip(*np.nonzero(mask)):
        if seen[y, x]:
            continue
        stack, box = [(y, x)], [y, x, y, x]
        seen[y, x] = True
        while stack:
            cy, cx = stack.pop()
            box = [min(box[0], cy), min(box[1], cx), max(box[2], cy), max(box[3], cx)]
            y0, y1 = max(cy - PAD, 0), min(cy + PAD + 1, height)
            x0, x1 = max(cx - PAD, 0), min(cx + PAD + 1, width)
            for ny, nx in zip(*np.nonzero(mask[y0:y1, x0:x1] & ~seen[y0:y1, x0:x1])):
                seen[y0 + ny, x0 + nx] = True
                stack.append((y0 + ny, x0 + nx))
        boxes.append((int(box[0]), int(box[1]), int(box[2]), int(box[3])))
    return boxes


def remove_pointer(first: np.ndarray, second: np.ndarray) -> np.ndarray | str:
    """The merged image, or the reason it can't be trusted."""
    differs = np.abs(first.astype(int) - second.astype(int)).max(axis=2) > 8
    boxes = regions(differs)
    too_big = [b for b in boxes if b[2] - b[0] > MAX_POINTER_SIZE or b[3] - b[1] > MAX_POINTER_SIZE]
    if len(boxes) != 2 or too_big:
        detail = f" (too large: {too_big})" if too_big else ""
        return (
            f"expected the captures to differ in 2 pointer-sized areas, found {len(boxes)}{detail}. "
            "The page changed between captures, or the pointer didn't move. Retake both."
        )
    merged = first.copy()
    height, width = differs.shape
    for top, left, bottom, right in boxes:
        y0, y1 = max(top - PAD, 0), min(bottom + PAD + 1, height)
        x0, x1 = max(left - PAD, 0), min(right + PAD + 1, width)
        # The pointer is a dark arrow over a light empty area, so the darker side has it.
        if merged[y0:y1, x0:x1].mean() < second[y0:y1, x0:x1].mean():
            merged[y0:y1, x0:x1] = second[y0:y1, x0:x1]
    return merged


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--page", required=True, help="the page check JSON: {w, h, dpr}")
    parser.add_argument("--out", required=True, help="the docs image to write")
    parser.add_argument("--crop", action="store_true", help="one capture of a cropped detail")
    parser.add_argument("captures", nargs="+")
    args = parser.parse_args()

    try:
        page = json.loads(args.page)
        width, height, ratio = int(page["w"]), int(page["h"]), float(page["dpr"])
    except (ValueError, KeyError, TypeError):
        return fail(f"--page isn't the page check JSON with w, h and dpr: {args.page!r}")

    if abs(ratio - DEVICE_PIXEL_RATIO) > 0.01:
        return fail(
            f"device pixel ratio is {ratio:g}, need exactly {DEVICE_PIXEL_RATIO}. Set Chrome's page "
            "zoom to 100% (Cmd+0) on a Retina screen. Other zoom levels change how sharp the "
            "capture is, and a 1x screen would need the image scaled up."
        )

    for path in args.captures:
        with open(path, "rb") as capture:
            if capture.read(8) != b"\x89PNG\r\n\x1a\n":
                return fail(
                    f"{path} isn't a PNG. Use the zoom action's saved file, not screenshot's (a JPEG)."
                )

    if args.crop:
        if len(args.captures) != 1:
            return fail("--crop takes one capture, with the pointer outside it")
        image = np.asarray(Image.open(args.captures[0]).convert("RGB"))
        stamp = f"mode=crop dpr={DEVICE_PIXEL_RATIO}"
    else:
        if (width, height) != VIEWPORT:
            return fail(
                f"viewport is {width}x{height}, need {VIEWPORT[0]}x{VIEWPORT[1]}. Resize the window "
                "and run the page check again."
            )
        if len(args.captures) != 2:
            return fail("a full page takes two captures, with the pointer in different places")
        first, second = (np.asarray(Image.open(c).convert("RGB")) for c in args.captures)
        for path, capture in zip(args.captures, (first, second)):
            size = (capture.shape[1], capture.shape[0])
            if size != FULL_PAGE_SIZE:
                return fail(
                    f"{path} is {size[0]}x{size[1]}, need {FULL_PAGE_SIZE[0]}x{FULL_PAGE_SIZE[1]}. "
                    "Capture the whole viewport with zoom, scale 1."
                )
        merged = remove_pointer(first, second)
        if isinstance(merged, str):
            return fail(merged)
        image = merged
        stamp = f"mode=full viewport={VIEWPORT[0]}x{VIEWPORT[1]} dpr={DEVICE_PIXEL_RATIO}"

    info = PngInfo()
    info.add_text(STAMP_KEY, stamp)
    Image.fromarray(image).save(args.out, "PNG", pnginfo=info)
    print(f"OK wrote {args.out} ({image.shape[1]}x{image.shape[0]}, {stamp})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

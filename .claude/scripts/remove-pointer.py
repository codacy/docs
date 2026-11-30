#!/usr/bin/env python3
"""Remove the mouse pointer from a full-page screenshot.

Claude in Chrome draws the pointer into every capture, and a full-page capture has nowhere to
hide it. Take the same page twice with the pointer over two different empty spots, at least
200 pixels apart, then:

    python3 .claude/scripts/remove-pointer.py first.png second.png docs/<path>/images/<file>.png

The two captures differ only where each pointer is. The script finds the two areas, fills each
from the other capture, and writes the result. It refuses (exit 1) if the captures aren't the
same size, or if they differ anywhere else: something on the page moved or changed between them
(an animation, a toast, a hover state), so the result couldn't be trusted. Retake both.
"""

import sys

import numpy as np
from PIL import Image

MAX_POINTER_SIZE = 80  # px on a side; the pointer is about 25x35 px in a 1568px-wide capture
PAD = 3  # include the pointer's soft edge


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
        boxes.append(tuple(box))
    return boxes


def main() -> int:
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    first_path, second_path, out_path = sys.argv[1:]
    first = np.asarray(Image.open(first_path).convert("RGB")).copy()
    second = np.asarray(Image.open(second_path).convert("RGB"))
    if first.shape != second.shape:
        print(f"FAIL the captures differ in size: {first.shape[1]}x{first.shape[0]} and "
              f"{second.shape[1]}x{second.shape[0]}")
        return 1

    differs = np.abs(first.astype(int) - second.astype(int)).max(axis=2) > 8
    boxes = regions(differs)
    too_big = [b for b in boxes if b[2] - b[0] > MAX_POINTER_SIZE or b[3] - b[1] > MAX_POINTER_SIZE]
    if len(boxes) != 2 or too_big:
        print(f"FAIL expected the captures to differ in 2 pointer-sized areas, found {len(boxes)}"
              f"{' (some too large: ' + str(too_big) + ')' if too_big else ''}. "
              "The page changed between captures, or the pointer didn't move. Retake both.")
        return 1

    # Each area has a pointer in one capture and the page in the other. The pointer is the
    # darker of the two (a black arrow with a white outline over a mostly light page).
    height, width = differs.shape
    for top, left, bottom, right in boxes:
        y0, y1 = max(top - PAD, 0), min(bottom + PAD + 1, height)
        x0, x1 = max(left - PAD, 0), min(right + PAD + 1, width)
        if first[y0:y1, x0:x1].mean() < second[y0:y1, x0:x1].mean():
            first[y0:y1, x0:x1] = second[y0:y1, x0:x1]

    Image.fromarray(first).save(out_path, "PNG")
    print(f"OK removed the pointer from 2 areas: {boxes}; wrote {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

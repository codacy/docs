# Taking and updating screenshots

How an agent replaces a product screenshot in `docs/`. The risk is a file that looks fine in the
transcript but isn't on disk: a blank loading page, a renamed JPEG, an image scaled up until it's
soft. **Never commit a screenshot that hasn't passed `validate-screenshot.py` and that you haven't
opened from disk.**

## The standard

-   **A 1280×720 viewport, captured whole, saved as a 1456×819 PNG.** Every screenshot shows the
    product at the same scale. Don't compress it; a scheduled workflow does that.
-   **Chrome page zoom 100% on a Retina screen** (device pixel ratio exactly 2), so every capture
    has the same density and nothing is scaled up.
-   **No pointer, hover state or open menu,** unless the screenshot is about the menu.
-   **Only what a customer sees.** UI that only some accounts see is listed in the
    [local hide list](#the-local-hide-list).

A cropped detail is the exception: ask the person first, and use `--crop` in steps 6 and 7.

## Steps (Claude in Chrome)

Use the `mcp__claude-in-chrome__*` tools in the person's own Chrome, signed in to Codacy. Ask which
organization and repository to use: the data must be fine to publish.

**Every time, before the first capture,** ask the person to reset the zoom. Claude can't, and
Chrome keeps zoom per site:

> In the Chrome window Claude is using, click into a Codacy tab and press **Cmd+0**. Make it a
> normal window on your laptop screen: not full screen (**Ctrl+Cmd+F**) and not tiled to a corner
> or half of the screen (**Window › Move & Resize › Center**, or drag it somewhere else). Tell me
> when it's done.

1.  **Check the page.** Run `JSON.stringify({ w: innerWidth, h: innerHeight, dpr: devicePixelRatio })`.
    `dpr` must be 2: if not, ask again, or ask them to set **Settings › Appearance › Page zoom** to
    100%. `w`×`h` must be 1280×720: adjust with `resize_window`. If the size doesn't change, the
    window is full screen or tiled; ask the person to fix it.
2.  **Open the page** with `navigate`, then **wait for the content**: `find` a label you expect,
    and check a low-scale `screenshot`. The app first shows a white page with a spinner.
3.  **Set the state** (search, filters, tab). Don't create or change data unless the person says
    so. Click an empty area so nothing keeps focus.
4.  **Hide what customers don't see.** Run the output of `python3 .claude/scripts/hide-ui.py` with
    `javascript_tool`. `stillVisible` must be `[]`. Repeat after any navigation.
5.  **Run the page check again** and keep its JSON for step 7.
6.  **Capture twice.** `hover` over an empty, light spot, then `zoom` with region
    `[0, 0, 1280, 720]`, `save_to_disk: true`, `scale: 1`. Repeat with the pointer at least 200 px
    away. The saved PNG's path follows `source:` in each result.
7.  **Finish:**

    ```bash
    python3 .claude/scripts/finish-screenshot.py --page '<page check JSON>' \
        --out docs/<path>/images/<file>.png <first>.png <second>.png
    ```

    It checks zoom, viewport and capture size, removes the pointer, and records how the image was
    made. If it says the captures differ elsewhere (a toast, a hover state), retake both.
8.  **Validate,** then open the file from disk with `Read` and look at it.
9.  Remove any `<!-- TODO: retake ... -->` marker. Keep the filename; update the alt text if what
    the image shows changed.

## Validating

```bash
python3 .claude/scripts/validate-screenshot.py docs/<path>/images/<file>.png \
    --expect "Ignore rules" --expect "Add ignore rule"
```

It fails images that aren't a real PNG from `finish-screenshot.py` at the standard size, or that
are blank, transparent, blurry, pixelated, JPEG-compressed, show text from the local hide list,
or miss an `--expect` string. Pick two or three plain labels (tab, button, heading), not small
badges. For a page that legitimately shows a `rejectLines` entry, pass `--allow-line "<text>"`.

Needs Python 3 with Pillow and NumPy, and macOS with Swift for text recognition.

## The local hide list

`.claude/screenshots.local.json` is git-ignored, so the list stays off this public repo. Get it
from whoever maintains the screenshots.

```json
{
  "hide": ["#some-element"],
  "check": ["a[href*='/some-path']"],
  "rejectText": ["a phrase customers never see"],
  "rejectLines": ["a line that must not appear on its own"]
}
```

`hide` and `check` are CSS selectors for `hide-ui.py`: hidden, and reported if still visible.
`rejectText` and `rejectLines` are what the validator fails on, ignoring case.

## What doesn't work

-   **`screenshot` with `save_to_disk`:** a scaled-down JPEG. Use `zoom`.
-   **Claude changing the zoom:** the extension blocks zoom shortcuts and `chrome://` pages.
-   **CSS `zoom` or `transform`, or `cursor: none`:** the layout still sees the real width, and the
    capture tool draws its own pointer.
-   **The built-in browser pane or headless Chrome:** not signed in to Codacy.
-   **macOS `screencapture`:** the session has no Screen Recording permission.

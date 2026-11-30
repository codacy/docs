# Taking and updating screenshots

How an agent replaces a product screenshot in `docs/` so that the file committed is sharp, the
standard size, and the UI the reader will see. Worked out on 2026-11-30.

The risk isn't a bad crop. It's a file that looks fine in the agent's transcript but is something
else on disk: a white page captured while the app was loading, a JPEG with a `.png` extension, an
image scaled up until it's soft or blocky. **Never commit a screenshot that hasn't passed
`validate-screenshot.py` and that you haven't opened from disk afterwards.**

## The standard

-   **Full page, always the same size.** A 1280×720 browser viewport, captured whole. The file is
    1456×819 pixels. Every screenshot on the site then shows the product at the same scale.
    (1280×720 fits a laptop screen with Chrome's toolbars and the Dock; 1280×800 doesn't. The
    capture tool limits images to about 1.2 megapixels, which is why 1280×720 saves as 1456×819.)
-   **Always the same zoom.** Chrome page zoom at 100% on a Retina screen: a device pixel ratio of
    exactly 2. Other zoom levels lay the page out the same at 1280×720 but render it at a different
    pixel density, so screenshots would differ in sharpness. A 1× screen can't be used.
-   **Never scaled up.** The page renders at 2560×1440 device pixels and the capture reduces that
    to 1456×819, the same factor every time. Nothing is enlarged, so nothing is pixelated.
-   **PNG, uncompressed.** A scheduled workflow (`.github/workflows/scheduled.yml`) compresses
    images in `docs/` later. Don't compress or convert locally.
-   **No pointer, no hover state, no open menus** unless the screenshot is about the menu.
-   **Only what a customer sees.** Some accounts see UI that customers don't. That UI is listed in
    a local file (see [the local hide list](#the-local-hide-list)) and none of it goes in the docs.

A cropped detail is the exception, for a page that needs to point at one small part of the UI.
Ask the person first, and validate it with `--crop`.

## Taking one: Claude in Chrome

Use the `mcp__claude-in-chrome__*` tools, in the person's own Chrome, signed in to Codacy. Ask
which organization and repository to use: screenshots need real data that's fine to publish.

**Before the first capture, always ask the person to reset the zoom.** Claude can't change
Chrome's page zoom (see [what doesn't work](#what-doesnt-work)), and Chrome keeps a zoom level per
site, so app.codacy.com can be at 80% while every other site is at 100%. Ask, every time, even if
it was fine last time:

> In the Chrome window Claude is using (the one with Claude's tab group), click into a Codacy
> tab and press **Cmd+0**. Make it a normal window that I can resize: not full screen
> (**Ctrl+Cmd+F** leaves it) and not tiled or maximized (**Window › Move & Resize › Return to
> Previous Size**). Use your laptop screen, not an external monitor. Tell me when it's done.

Cmd+0 resets the site to Chrome's *default* zoom. If the page check still shows a `dpr` other
than 2 afterwards, the default isn't 100%: ask the person to set **Settings › Appearance › Page
zoom** to 100%.

1.  **Check the zoom and set the viewport.** Run the page check on the Codacy tab:

    ```js
    JSON.stringify({ w: innerWidth, h: innerHeight, dpr: devicePixelRatio })
    ```

    -   **`dpr` must be 2.** If it isn't, the page zoom isn't 100% or the screen isn't a Retina
        one. Don't work around it: ask the person again, as above, and check again.
    -   **`w` and `h` must be 1280 and 720.** Use `resize_window`, check again, and adjust: the
        window size that gives that viewport depends on the browser's toolbars. If
        `resize_window` reports success but the numbers don't change, the window can't be resized
        from here (it's full screen or tiled): ask the person to make it a normal window.

    The viewport can change between runs without anyone touching it (a toolbar appearing, the
    window being tiled again), so run the check again right before step 6 and pass that JSON to
    step 7.

2.  **Open the page** with `navigate`.

3.  **Wait for the content, not the page.** The app loads as a white page with a small spinner,
    and a capture taken then is the blank image you're trying to avoid. Use `find` on a label you
    expect in the final screenshot, and take a low-scale `screenshot` to check the page is
    rendered.

4.  **Set the state.** Searches, filters, selected tabs, so the image shows what the page text
    describes. Don't create, edit or delete data in the person's organization to stage a
    screenshot unless they say so. Click an empty area afterwards so no field keeps focus.

5.  **Hide what customers don't see.** Run `python3 .claude/scripts/hide-ui.py`. It prints a
    script built from the local hide list; run that output in the page with `javascript_tool`. It
    returns what it hid, and `stillVisible` must be `[]`. Run it again after any navigation, since
    a new page renders those elements again. If there's no local hide list, ask the person for one
    before capturing.

6.  **Capture the whole viewport twice,** with the pointer over a different empty spot each time,
    at least 200 pixels apart. Claude in Chrome draws the pointer into every capture, and a full
    page has nowhere to hide it.

    -   `hover` over an empty, light area (not a button, row or link: that changes the page).
    -   `zoom` with `region` `[0, 0, 1280, 720]` (the coordinate frame matches the viewport), `save_to_disk: true` and
        `scale: 1`. The frame size is in the result of the latest `screenshot`. `scale` also
        applies to the saved file, so anything below 1 saves a smaller image.
    -   Repeat with the pointer somewhere else.

    Each result names the saved PNG after `source:`, in the session's `tool-results` folder.

7.  **Finish the image:**

    ```bash
    python3 .claude/scripts/finish-screenshot.py --page '<page check JSON>' \
        --out docs/<path>/images/<file>.png <first>.png <second>.png
    ```

    It refuses unless the page check shows a device pixel ratio of 2 and a 1280×720 viewport and
    both captures are 1456×819. It fills each pointer from the other capture, and refuses if the
    captures differ anywhere else (an animation, a toast, a hover state): retake both. It records
    `mode=full viewport=1280x720 dpr=2` in the PNG, which the validator requires.

    For an agreed crop: one capture with the pointer outside it, and `--crop`. The zoom check
    still applies.

8.  **Validate** (below), then **open the file from disk with `Read`** and look at it. The image in
    the tool result is a preview; the file is what ships.

9.  Remove any `<!-- TODO: retake ... -->` marker for that image. Keep the filename when you
    replace an image, so the page and its alt text don't change; update the alt text if what the
    image shows changed.

## Validating

```bash
python3 .claude/scripts/validate-screenshot.py docs/<path>/images/<file>.png \
    --expect "Ignore rules" --expect "Add ignore rule"
```

It fails if the file:

-   **Isn't a real PNG.** A JPEG renamed to `.png` fails.
-   **Wasn't made by `finish-screenshot.py`,** or was made at another zoom or viewport. The record
    is what the page reported when the agent ran the check; it shows the check ran, not that
    nobody typed the values by hand.
-   **Isn't 1456×819.** With `--crop`: smaller than 400×150.
-   **Is blank or close to it:** one colour covers more than 97% of it, it has fewer than 64
    colours, or its brightness barely varies. Real screenshots run up to about 93% white; a
    loading page is 100%.
-   **Is partly transparent.**
-   **Is blurry or scaled up smoothly:** in sharp UI text and borders, most of an edge happens in
    one pixel. Scaling up spreads it over two or three.
-   **Is pixelated:** more than 8% of the pixel columns or rows that contain text repeat their
    neighbour exactly, which is what blocky (nearest-neighbour) scaling does.
-   **Went through JPEG:** faint ringing (differences of 1 to 5 levels) right next to text and
    borders. Soft gradients and shadows in illustrations sit away from sharp edges, so they don't
    trigger it.
-   **Shows text from the local hide list:** any of its `rejectText` anywhere, or a line that reads
    exactly one of its `rejectLines`. For a page that legitimately shows such a line, pass
    `--allow-line "<text>"`. Without a local hide list the validator warns and skips this check.
-   **Doesn't contain each `--expect` text,** read with macOS Vision text recognition
    (`ocr.swift`, next to the script).

Pick two or three `--expect` strings that are plain text in the image: a tab name, a button, a
heading. Small pills and badges (such as **User**) are often misread, so don't rely on those.

Both scripts need Python 3 with Pillow and NumPy; the validator also needs macOS and Swift.

**How the thresholds were set.** Five real captures, two of them full pages at the standard size
(one with a soft-edged illustration), and 55 degraded copies: each capture scaled up from 50%,
67%, 80% and 90% of its size (smooth and blocky) and saved as JPEG at quality 60, 85 and 95. All
real captures pass the quality checks and every copy fails. An all-white image, a white image with
one line of text, a renamed JPEG and a capture of the loading spinner also fail. A smooth upscale
of less than 10% can still pass: following the steps is what rules it out.

`finish-screenshot.py` refused, as it should: a window at 80% zoom, a wrong viewport (including a
real one that had grown from 720 to 777 pixels tall between runs), captures of the wrong size,
and a real pair where the pointer had turned a table row grey. On matching pairs it removed both
pointers and changed no other pixel.

## The local hide list

`.claude/screenshots.local.json` is git-ignored: it describes UI that only some accounts see, and
that list stays off this public repo. Get it from whoever maintains the screenshots. Its shape:

```json
{
  "hide": ["#some-element", "nav > :has(#some-link)"],
  "check": ["a[href*='/some-path']"],
  "rejectText": ["a phrase customers never see"],
  "rejectLines": ["a line that must not appear on its own"]
}
```

-   `hide`: CSS selectors that `hide-ui.py`'s script hides.
-   `check`: CSS selectors that must have no visible match after hiding; they're reported in
    `stillVisible`.
-   `rejectText` and `rejectLines`: what `validate-screenshot.py` fails on, matched without case.

## What doesn't work

| Method | Result |
|---|---|
| macOS `screencapture` from Claude's shell | Fails with "could not create image from rect": the session has no Screen Recording permission. |
| Claude in Chrome `screenshot` with `save_to_disk` | A JPEG of the window, scaled down. Fine for checking the page, not for the docs. |
| Capturing right after `navigate` | A white page with a spinner. Wait for a label with `find` first. |
| Claude resetting the zoom | The extension rejects page zoom shortcuts (Cmd+0, Cmd+plus, Cmd+minus), and it can't open `chrome://` pages, so Chrome's zoom settings are out of reach. The person does it. |
| Undoing the zoom with CSS (`zoom` or `transform` on the page) | The app's layout rules still see the real window width, so the page can lay out differently from what a reader sees at 100%. |
| Any page zoom other than 100% (`dpr` other than 2) | Same layout at 1280×720, different pixel density, so screenshots don't match each other. On a 1× screen the capture would come out smaller than 1456 wide. |
| A 1280×800 viewport | Doesn't fit a laptop screen with Chrome's toolbars and the Dock: the window stops at the screen's usable height. |
| Resizing a full-screen, tiled or maximized window | `resize_window` reports success and nothing changes. Tell-tale: `outerHeight` equals `innerHeight` (no toolbar), or the size doesn't move. The person makes it a normal window. |
| Hiding the pointer with CSS (`cursor: none`) | The capture tool draws its own pointer; CSS doesn't affect it. |
| Cropping out the pointer | Works only for crops. A full page always contains it. |
| Headless Chrome through the DevTools protocol | Isn't signed in. Signing it in means copying the person's session cookies, which is their call; not set up here. |
| Drawing the page in JavaScript (`html2canvas` and similar) | Re-renders the page instead of capturing it, so fonts and layout differ. |
| The built-in browser pane | A separate browser that isn't signed in to Codacy. |

# Taking and updating screenshots

How an agent replaces a product screenshot in `docs/` so that the file committed is sharp, the
standard size, and the UI the reader will see. Worked out on 2026-11-30.

The risk isn't a bad crop. It's a file that looks fine in the agent's transcript but is something
else on disk: a white page captured while the app was loading, a JPEG with a `.png` extension, an
image scaled up until it's soft or blocky. **Never commit a screenshot that hasn't passed
`validate-screenshot.py` and that you haven't opened from disk afterwards.**

## The standard

-   **Full page, always the same size.** A 1280×800 browser viewport, captured whole. The file is
    1568×980 pixels. Every screenshot on the site then shows the product at the same scale.
-   **Native pixels or fewer, never more.** The capture comes from the screen's own pixels, scaled
    down to 1568 wide. Nothing is ever scaled up, so nothing is pixelated.
-   **PNG, uncompressed.** A scheduled workflow (`.github/workflows/scheduled.yml`) compresses
    images in `docs/` later. Don't compress or convert locally.
-   **No pointer, no hover state, no open menus** unless the screenshot is about the menu.

A cropped detail is the exception, for a page that needs to point at one small part of the UI.
Ask the person first, and validate it with `--crop`.

## Taking one: Claude in Chrome

Use the `mcp__claude-in-chrome__*` tools, in the person's own Chrome, signed in to Codacy. Ask
which organization and repository to use: screenshots need real data that's fine to publish.

1.  **Set the viewport to 1280×800** with `resize_window`, then check it from the page:

    ```js
    JSON.stringify({ w: innerWidth, h: innerHeight, dpr: devicePixelRatio })
    ```

    You need `w` 1280, `h` 800, and `dpr` at least 1.225 (a Retina screen at 100% or 80% page
    zoom is fine; an external 1× monitor isn't: the image would come out too small). The window
    size that gives 1280×800 depends on the browser's toolbars and page zoom, so adjust and check
    again. If `resize_window` reports success but the numbers don't change, the window can't be
    resized from here (it's full screen or tiled): ask the person to make it a normal window.

2.  **Open the page** with `navigate`.

3.  **Wait for the content, not the page.** The app loads as a white page with a small spinner,
    and a capture taken then is the blank image you're trying to avoid. Use `find` on a label you
    expect in the final screenshot, and take a low-scale `screenshot` to check the page is
    rendered.

4.  **Set the state.** Searches, filters, selected tabs, so the image shows what the page text
    describes. Don't create, edit or delete data in the person's organization to stage a
    screenshot unless they say so. Click an empty area afterwards so no field keeps focus.

5.  **Capture the whole viewport twice,** with the pointer over a different empty spot each time,
    at least 200 pixels apart. Claude in Chrome draws the pointer into every capture, and a full
    page has nowhere to hide it.

    -   `hover` over an empty, light area (not a button, row or link: that changes the page).
    -   `zoom` with `region` `[0, 0, <frame width>, <frame height>]`, `save_to_disk: true` and
        `scale: 1`. The frame size is in the result of the latest `screenshot`. `scale` also
        applies to the saved file, so anything below 1 saves a smaller image.
    -   Repeat with the pointer somewhere else.

    Each result names the saved PNG after `source:`, in the session's `tool-results` folder.

6.  **Remove the pointer:**

    ```bash
    python3 .claude/scripts/remove-pointer.py <first>.png <second>.png docs/<path>/images/<file>.png
    ```

    It fills each pointer from the other capture. It refuses if the captures differ anywhere else
    (an animation, a toast, a hover state): retake both.

7.  **Validate** (below), then **open the file from disk with `Read`** and look at it. The image in
    the tool result is a preview; the file is what ships.

8.  Remove any `<!-- TODO: retake ... -->` marker for that image. Keep the filename when you
    replace an image, so the page and its alt text don't change; update the alt text if what the
    image shows changed.

## Validating

```bash
python3 .claude/scripts/validate-screenshot.py docs/<path>/images/<file>.png \
    --expect "Ignore rules" --expect "Add ignore rule"
```

It fails if the file:

-   **Isn't a real PNG.** A JPEG renamed to `.png` fails.
-   **Isn't 1568×980.** With `--crop`: smaller than 400×150.
-   **Is blank or close to it:** one colour covers more than 97% of it, it has fewer than 64
    colours, or its brightness barely varies. Real screenshots run up to about 93% white; a
    loading page is 100%.
-   **Is partly transparent.**
-   **Is blurry or scaled up smoothly:** in sharp UI text and borders, most of an edge happens in
    one pixel. Scaling up spreads it over two or three.
-   **Is pixelated:** more than 8% of the pixel columns or rows that contain text repeat their
    neighbour exactly, which is what blocky (nearest-neighbour) scaling does.
-   **Went through JPEG:** faint noise of 1 to 5 levels between neighbouring pixels, which flat UI
    colours don't have.
-   **Doesn't contain each `--expect` text,** read with macOS Vision text recognition
    (`ocr.swift`, next to the script).

Pick two or three `--expect` strings that are plain text in the image: a tab name, a button, a
heading. Small pills and badges (such as **User**) are often misread, so don't rely on those.

Needs macOS, Swift, Python 3 with Pillow and NumPy.

**How the thresholds were set.** Three real captures and 37 bad images: each capture scaled up
from 50%, 67%, 80% and 90% of its size (smooth and blocky), saved as JPEG at quality 60, 85 and
95, plus an all-white image, a white image with one line of text, a renamed JPEG and a capture of
the loading spinner. The real captures pass and every bad image fails. A smooth upscale of less
than 10% can still pass: following the steps above is what rules it out, and the checks catch it
when the steps weren't followed.

## What doesn't work

| Method | Result |
|---|---|
| macOS `screencapture` from Claude's shell | Fails with "could not create image from rect": the session has no Screen Recording permission. |
| Claude in Chrome `screenshot` with `save_to_disk` | A JPEG of the window, scaled down. Fine for checking the page, not for the docs. |
| Capturing right after `navigate` | A white page with a spinner. Wait for a label with `find` first. |
| Hiding the pointer with CSS (`cursor: none`) | The capture tool draws its own pointer; CSS doesn't affect it. |
| Cropping out the pointer | Works only for crops. A full page always contains it. |
| Headless Chrome through the DevTools protocol | Isn't signed in. Signing it in means copying the person's session cookies, which is their call; not set up here. |
| Drawing the page in JavaScript (`html2canvas` and similar) | Re-renders the page instead of capturing it, so fonts and layout differ. |
| The built-in browser pane | A separate browser that isn't signed in to Codacy. |

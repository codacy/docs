# The main feature's image

How to make the image above the main feature in a release note. It shows the product UI only, as Linear's changelog does: no headline, logo or label, because the note's own heading says what changed. It's rebuilt from what production shows, so it's sharp at any size and carries no customer data.

You need Claude in Chrome, signed in to Codacy, and headless Chrome on the machine. A scheduled run has neither, so it leaves a TODO marker and the screenshot box in the pull request checklist instead.

## 1. Find the moment in production

1.  In Claude in Chrome, open `app.codacy.com` in **codacy-acme**, Codacy's test organization.
2.  Go to the screen the feature changed, and set up the state that shows it: select the rows, open the menu or the dialog.
3.  **Change nothing.** Open a dialog only to read it, and close it with **Cancel**. Close your tab when you're done.

## 2. Read the real UI

-   Copy every string, file name and path exactly as the page shows it.
-   Read the styles with `getComputedStyle`: font, colours, font sizes, borders, corner radius, padding.
-   Zoom in on the key elements to check icons, focus rings and spacing.

## 3. Rebuild it in HTML

Rebuild that moment in a standalone HTML file, with the product's own sizes and colours, and the Inter font.

**Every element and every string must exist in the shipped screen.** Simplify only by leaving things out, such as the navigation, banners and extra table columns. Never invent UI, rows or data.

## 4. Frame it

| | |
|---|---|
| Canvas | 1440 × 810 px |
| Background | `linear-gradient(180deg, #EFF3FB, #E5EBF6)`, plus `radial-gradient(55% 60% at 80% 20%, rgba(0, 93, 240, .11), transparent 70%)` |
| UI scale | About 1.3×, so it reads at the docs' column width |
| Cards | White, 1px `#DFE4EC` border, soft shadow such as `0 12px 40px rgba(23, 29, 38, .08)` |
| Crop | Tight on the change. Fade the bottom of the main card with a mask instead of cutting it |
| Follow-up UI | A dialog or menu the change opens overlaps the lower right of the main card, with a stronger shadow |

## 5. Render and check

1.  Render it with headless Chrome at 2×:

    ```bash
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars \
      --force-device-scale-factor=2 --window-size=1440,810 --virtual-time-budget=6000 \
      --screenshot="$PWD/image.png" "file://$PWD/image.html"
    ```

2.  Look at the result. Fix anything clipped, overflowing the canvas or faded before the part that matters.
3.  Resize it to 1920 px wide: `sips --resampleWidth 1920 image.png --out <destination>`.

## 6. Put it in the note

1.  Save it as `docs/release-notes/images/<YYYY-MM-DD>-<slug>.png`.
2.  Replace the TODO marker above the main feature's heading with the image. The alt text says what the image shows:

    ```markdown
    ![The Files page with three files selected, and the Add ignore rules dialog listing their paths](../images/2026-12-11-ignore-from-files.png)
    ```

3.  Run `mkdocs build --strict`, and tick the screenshot box in the pull request.

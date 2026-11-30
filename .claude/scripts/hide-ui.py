#!/usr/bin/env python3
"""Print a script that hides UI customers don't see, built from the local hide list.

    python3 .claude/scripts/hide-ui.py

Run the output in the page with Claude in Chrome's javascript_tool right before capturing, after
the page has loaded and after any navigation (a new page renders the elements again). It returns
what it hid and anything matching a `check` selector that is still visible; that list must be
empty.

The list is .claude/screenshots.local.json, which is git-ignored. Its shape is in
.claude/reference/screenshots.md.
"""

import json
import sys
from pathlib import Path

LOCAL_LIST = Path(__file__).resolve().parent.parent / "screenshots.local.json"

SCRIPT = """(() => {
  const config = %s;
  const hidden = [];
  for (const selector of config.hide || []) {
    document.querySelectorAll(selector).forEach((element) => {
      if (element.style.display !== 'none') {
        element.style.display = 'none';
        hidden.push(selector);
      }
    });
  }
  const stillVisible = (config.check || []).flatMap((selector) =>
    [...document.querySelectorAll(selector)]
      .filter((element) => element.offsetParent)
      .map((element) => `${selector}: ${element.innerText.trim()}`)
  );
  return JSON.stringify({ hidden, stillVisible });
})();"""


def main() -> int:
    if not LOCAL_LIST.is_file():
        print(f"FAIL no local hide list at {LOCAL_LIST}. Ask for it before capturing.", file=sys.stderr)
        return 1
    config = json.loads(LOCAL_LIST.read_text())
    page_config = {"hide": config.get("hide", []), "check": config.get("check", [])}
    print(SCRIPT % json.dumps(page_config))
    return 0


if __name__ == "__main__":
    sys.exit(main())

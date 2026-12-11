"""Release notes: generate the paginated listings and lay out each note.

Listings (theme/release-notes.html): release-notes/index.md is page 1 of "All"; this hook
generates release-notes/page/<n>.md, release-notes/<channel>/index.md and
release-notes/<channel>/page/<n>.md, and passes each one its entries as `rn`.

Notes (theme/release-note.html): every note under release-notes/cloud/ and
release-notes/self-hosted/ gets that template, its date and channel for the left column,
its newer and older neighbours, a headline under its title, and a table of contents that
includes ### headings (the site's toc_depth stops at ##, but monthly notes use ### for
Features and Improvements). The note files themselves are not changed.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import markdown
from mkdocs.structure.files import File
from mkdocs.structure.toc import get_toc

_spec = importlib.util.spec_from_file_location(
    "codacy_release_notes", Path(__file__).resolve().parent.parent / "release_notes.py")
rn = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = rn  # dataclasses look their module up here
_spec.loader.exec_module(rn)

_notes: list = []
_by_src: dict = {}
_listings: dict[str, tuple[str, int]] = {}

# Lines every monthly Cloud note repeats under its title: the date (now in the left
# column) and the roadmap link (now there too).
_BOILERPLATE = re.compile(
    r"^(These release notes are for the Codacy Cloud updates during .*|📢 \[Visit the Codacy roadmap\].*)\n+", re.MULTILINE)
_HEADING = re.compile(r'<h([23]) id="([^"]+)"[^>]*>(.*?)</h\1>', re.DOTALL)


def on_files(files, config, **kwargs):
    _notes[:] = rn.scan(Path(config["docs_dir"]))
    _by_src.clear()
    _by_src.update({n.src: n for n in _notes})
    _listings.clear()
    for channel, _ in rn.CHANNELS:
        for page in range(1, rn.page_count(_notes, channel) + 1):
            src = rn.listing_src(channel, page)
            _listings[src] = (channel, page)
            if src != "release-notes/index.md":  # a real file
                files.append(File.generated(config, src, content=rn.listing_page(channel, page)))
    return files


def on_page_markdown(text, page, **kwargs):
    note = _by_src.get(page.file.src_uri)
    if not note:
        return text
    page.meta["template"] = "release-note.html"
    text = _BOILERPLATE.sub("", text)
    headline = rn.summary(note)[0]
    if headline != note.title:
        text = re.sub(r"^(# .+\n)", lambda m: m.group(1) + f'\n<p class="rn-note__headline">{headline}</p>\n',
                      text, count=1, flags=re.MULTILINE)
    return text


def on_page_content(html, page, **kwargs):
    if page.file.src_uri not in _by_src:
        return html
    tokens, last_h2 = [], None
    for level, anchor, inner in _HEADING.findall(html):
        name = re.sub(r"<[^>]+>", "", re.sub(r'<a class="headerlink".*?</a>', "", inner)).strip()
        token = {"level": int(level), "id": anchor, "name": name, "children": []}
        if level == "3" and last_h2:
            last_h2["children"].append(token)
        else:
            tokens.append(token)
            last_h2 = token if level == "2" else last_h2
    page.toc = get_toc(tokens)
    return html


def _to_html(text: str, config) -> str:
    """Render a note excerpt with the site's own Markdown extensions."""
    return markdown.markdown(text, extensions=config["markdown_extensions"],
                             extension_configs=config["mdx_configs"])


def on_page_context(context, page, config, **kwargs):
    src = page.file.src_uri
    if src in _listings:
        channel, number = _listings[src]
        context["rn"] = rn.listing_context(_notes, channel, number, lambda text: _to_html(text, config))
        return context
    note = _by_src.get(src)
    if not note:
        return context
    same = [n for n in _notes if n.channel == note.channel]
    i = same.index(note)
    context["rn_note"] = {
        "date_label": note.date_label, "channel": note.channel, "channel_label": note.channel_label,
        "kind": note.kind, "listing_url": rn.url_of(rn.listing_src(note.channel, 1)),
    }
    context["rn_newer"] = same[i - 1] if i > 0 else None
    context["rn_older"] = same[i + 1] if i + 1 < len(same) else None
    return context

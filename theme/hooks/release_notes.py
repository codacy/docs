"""Release notes: generate the paginated listings and lay out each note.

Listings (theme/release-notes.html): release-notes/index.md is page 1 of "All"; this hook
generates release-notes/page/<n>.md, release-notes/<channel>/index.md and
release-notes/<channel>/page/<n>.md, and passes each one its entries as `rn`.

Notes (theme/release-note.html): every note under release-notes/cloud/ and
release-notes/self-hosted/ gets that template, its date and channel for the left column,
its newer and older neighbours, a headline under its title, and a table of contents that
includes ### headings (the site's toc_depth stops at ##, but monthly notes use ### for
Features and Improvements). The note files themselves are not changed.

Nothing here is maintained by hand: adding a note file is enough.
"""

from __future__ import annotations

import posixpath
import re
from dataclasses import dataclass
from pathlib import Path

import markdown
from mkdocs.structure.files import File
from mkdocs.structure.toc import get_toc

# --- Reading notes -----------------------------------------------------------------

RN_DIR = "release-notes"
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]

_CLOUD_FILE = re.compile(r"^cloud-(\d{4})-(\d{2})(?:-(\d{2}))?(-.+)?\.md$")
_SH_FILE = re.compile(r"^self-hosted-v(\d+)\.(\d+)\.(\d+)\.md$")
_RELEASED = re.compile(r"released on (\w+)(?: (\d{1,2}))?, (\d{4})")
_LINK = re.compile(r"(\]\(|src=\"|href=\")([^)\"\s]+)")
_TOOLS = ("tool versions", "updated tools", "unchanged tools")
_INCLUDE = re.compile(r"\{%\s*include-markdown.*?%\}", re.DOTALL)
# Titles end with their date ("Ignore files … – December 11, 2026"), which the date column already shows.
_TITLE_DATE = re.compile(r"\s+[–—-]\s+(?:" + "|".join(MONTHS) + r")(?: \d{1,2})?,? \d{4}$")


@dataclass
class Note:
    src: str            # path relative to docs/, e.g. release-notes/cloud/cloud-2026-11.md
    channel: str        # "cloud" or "self-hosted"
    kind: str           # "Release", "Monthly release", "Announcement" or "Version"
    title: str
    date: tuple[int, int, int]
    sections: list[tuple[str, str]]

    @property
    def date_label(self) -> str:
        year, month, day = self.date
        return f"{MONTHS[month - 1]} {day}, {year}" if day else f"{MONTHS[month - 1]} {year}"

    @property
    def channel_label(self) -> str:
        return "Cloud" if self.channel == "cloud" else "Self-hosted"

    @property
    def url(self) -> str:
        return self.src[:-3] + "/"


def split(text: str) -> tuple[str, list[tuple[str, str]]]:
    """Strip front matter; return the H1 and (heading, body) for each H2/H3 section."""
    if text.startswith("---"):
        text = text.split("---", 2)[2]
    title, sections, heading, buf = "", [], "", []
    for line in text.splitlines():
        if line.startswith("# ") and not title:
            title = line[2:].strip()
            continue
        if re.match(r"^#{2,3} ", line):
            sections.append((heading, "\n".join(buf).strip()))
            heading, buf = re.sub(r"\s*\{.*\}\s*$", "", line.lstrip("#").strip()), []
            continue
        buf.append(line)
    sections.append((heading, "\n".join(buf).strip()))
    return title, sections


def scan(docs_dir: Path) -> list[Note]:
    """Every release note, newest first."""
    notes = []
    for path in (docs_dir / RN_DIR / "cloud").glob("cloud-*.md"):
        m = _CLOUD_FILE.match(path.name)
        if not m:
            continue
        title, sections = split(path.read_text(encoding="utf-8"))
        title = _TITLE_DATE.sub("", title)
        monthly = not m.group(3) and not m.group(4)
        # A month's announcements sort just below that month's monthly release.
        day = int(m.group(3) or 0) if not monthly else 31
        # cloud-YYYY-MM-DD.md is a release: the two-week roundups since December 2026, and
        # the "Cloud <date>" notes before monthly ones. A slug makes it a single-topic note.
        kind = "Monthly release" if monthly else "Announcement" if m.group(4) else "Release"
        notes.append(Note(f"{RN_DIR}/cloud/{path.name}", "cloud", kind,
                          title, (int(m.group(1)), int(m.group(2)), day), sections))
    for path in (docs_dir / RN_DIR / "self-hosted").glob("self-hosted-v*.md"):
        if not _SH_FILE.match(path.name):
            continue
        text = path.read_text(encoding="utf-8")
        title, sections = split(text)
        released = _RELEASED.search(text)
        if not released or released.group(1) not in MONTHS:
            continue
        date = (int(released.group(3)), MONTHS.index(released.group(1)) + 1, int(released.group(2) or 0))
        notes.append(Note(f"{RN_DIR}/self-hosted/{path.name}", "self-hosted", "Version", title, date, sections))
    notes.sort(key=lambda n: (n.date, n.kind == "Monthly release"), reverse=True)
    # Cloud monthly notes carry day 31 only for sorting; show them as a month.
    for note in notes:
        if note.kind == "Monthly release":
            note.date = (note.date[0], note.date[1], 0)
    return notes


def relink(body: str, note_src: str, page_src: str) -> str:
    """Rewrite a note's relative links so they work from a listing page's URL.

    The listing template outputs the body as HTML, which MkDocs doesn't rewrite, so links
    become URLs: `../x.md#y` from the note turns into `../../x/#y` from the listing page.
    """
    note_dir = posixpath.dirname(note_src)

    def fix(match: re.Match) -> str:
        target = match.group(2)
        if re.match(r"^([a-z]+:|/)", target):
            return match.group(0)
        path, _, anchor = target.partition("#")
        path = posixpath.normpath(posixpath.join(note_dir, path or posixpath.basename(note_src)))
        if path.endswith(".md"):
            moved = href(page_src, url_of(path))
        else:  # images and other files keep their path
            moved = posixpath.relpath(path, url_of(page_src))
        return match.group(1) + moved + (f"#{anchor}" if anchor else "")

    # include-markdown can't run here, so a note's shared snippets stay on the note itself;
    # its entry links there.
    return _INCLUDE.sub("", _LINK.sub(fix, body))


FEED_ITEMS = 6  # top-level items per entry in a feed; the rest stay on the note


def _bullets(body: str) -> int:
    """Top-level list items only."""
    return len(re.findall(r"^-\s+", body, re.MULTILINE))


def _first_items(body: str, limit: int) -> tuple[str, int]:
    """Keep the text up to the first `limit` top-level list items (with what's nested in them)."""
    kept, count = [], 0
    for line in body.splitlines():
        if re.match(r"^-\s+", line):
            count += 1
            if count > limit:
                break
        elif count >= limit and line and not line.startswith((" ", "\t")):
            break  # a heading-like line after the last kept item
        kept.append(line)
    return "\n".join(kept).rstrip(), min(count, limit)


def _intro(body: str) -> str:
    keep = [p for p in body.split("\n\n")
            if p.strip() and "roadmap.codacy.com" not in p and not p.startswith("These release notes are for")]
    return "\n\n".join(keep)


def summary(note: Note) -> tuple[str, str, str]:
    """(headline, markdown body, closing link text) for a note's entry in the feed."""
    by_name = {h.lower(): b for h, b in note.sections}
    if note.channel == "self-hosted":
        body = by_name.get("product enhancements") or by_name.get("bug fixes") or ""
        body, _ = _first_items(body, FEED_ITEMS)
        return note.title, body, f"Upgrade steps, fixes and tool versions in {note.title}"
    if note.kind == "Monthly release":
        # Newer notes have "Features"; older ones "Product enhancements (and Bug fixes)".
        lead = by_name.get("features") or next(
            (b for h, b in note.sections if h.lower().startswith("product enhancements")), "")
        if lead:
            labels = [l.rstrip(":") for l in re.findall(r"^-\s+\*\*(.+?):?\*\*", lead, re.MULTILINE)]
            if len(labels) > 2:
                headline = f"{labels[0]}, {labels[1]} and {len(labels) - 2} more"
            else:
                headline = " and ".join(labels) or note.title
            body, shown = _first_items(lead, FEED_ITEMS)
            total = sum(_bullets(b) for h, b in note.sections if h and h.lower() not in _TOOLS)
            rest = total - shown
            more = f"{rest} more updates in {note.title}" if rest > 0 else f"Read {note.title}"
            return headline, body, more
    # Otherwise: the intro, or if there's none, the first section that isn't a tool list.
    intro = _intro(note.sections[0][1])
    body = intro or next(
        (b for h, b in note.sections[1:] if b and h.lower() not in _TOOLS), "")
    body, _ = _first_items(body, FEED_ITEMS)
    if note.kind == "Announcement":
        return note.title, body, "Read the full announcement"
    # A roundup: its intro names the main features; count everything the note holds.
    # A section without a list is one feature; a list (Improvements, Fixes) counts its items.
    updates = sum(_bullets(b) or 1 for h, b in note.sections[1:] if b and h.lower() not in _TOOLS)
    more = f"Read all {updates} updates" if intro and updates > 1 else f"Read {note.title}"
    return note.title, body, more


# --- Listing pages -------------------------------------------------------------------
# release-notes/index.md is page 1 of "All". The hook generates the rest:
#   release-notes/page/<n>.md, release-notes/<channel>/index.md, release-notes/<channel>/page/<n>.md

PER_PAGE = 10
CHANNELS = (("all", "All"), ("cloud", "Cloud"), ("self-hosted", "Self-hosted"))
LISTING_TITLES = {
    "all": "Codacy release notes",
    "cloud": "Codacy Cloud release notes",
    "self-hosted": "Codacy Self-hosted release notes",
}
def listing_src(channel: str, page: int) -> str:
    base = RN_DIR if channel == "all" else f"{RN_DIR}/{channel}"
    return f"{base}/index.md" if page == 1 else f"{base}/page/{page}.md"


def url_of(src: str) -> str:
    """The directory URL MkDocs serves a source file at."""
    return src[: -len("index.md")] if src.endswith("index.md") else src[:-3] + "/"


def href(from_src: str, to_url: str) -> str:
    """A relative link for raw HTML, which MkDocs doesn't rewrite."""
    rel = posixpath.relpath(to_url, url_of(from_src))
    return "./" if rel == "." else rel + "/"


def page_count(notes: list[Note], channel: str) -> int:
    count = len(notes) if channel == "all" else len([n for n in notes if n.channel == channel])
    return max(1, -(-count // PER_PAGE))


def listing_context(notes: list[Note], channel: str, page: int, to_html) -> dict:
    """What theme/release-notes.html needs to draw a listing page. `to_html` renders Markdown."""
    src = listing_src(channel, page)
    pool = notes if channel == "all" else [n for n in notes if n.channel == channel]
    pages = page_count(notes, channel)
    entries = []
    for note in pool[(page - 1) * PER_PAGE: page * PER_PAGE]:
        headline, body, more = summary(note)
        entries.append({
            "url": note.url, "date_label": note.date_label, "channel": note.channel,
            "channel_label": note.channel_label, "kind": note.kind, "headline": headline,
            "body": to_html(relink(body, note.src, src)), "more": more,
        })
    return {
        "channel": channel, "page": page, "pages": pages, "entries": entries,
        "tabs": [{"label": label, "url": url_of(listing_src(key, 1)), "active": key == channel}
                 for key, label in CHANNELS],
        "newer": url_of(listing_src(channel, page - 1)) if page > 1 else None,
        "older": url_of(listing_src(channel, page + 1)) if page < pages else None,
    }


def listing_page(channel: str, page: int) -> str:
    """The Markdown source of a generated listing page: front matter only, the template does the rest."""
    title = LISTING_TITLES[channel] + (f" – page {page}" if page > 1 else "")
    return ("---\n"
            f"title: {title}\n"
            "template: release-notes.html\n"
            "hide:\n  - toc\n"
            "description: Release notes for Codacy Cloud and Codacy Self-hosted.\n"
            "---\n")


# --- MkDocs hooks -------------------------------------------------------------------

_notes: list = []
_by_src: dict = {}
_listings: dict[str, tuple[str, int]] = {}

# Lines every monthly Cloud note repeats under its title: the date (now in the left
# column) and the roadmap link (now there too).
_BOILERPLATE = re.compile(
    r"^(These release notes are for the Codacy Cloud updates during .*|📢 \[Visit the Codacy roadmap\].*)\n+", re.MULTILINE)
_HEADING = re.compile(r'<h([23]) id="([^"]+)"[^>]*>(.*?)</h\1>', re.DOTALL)


def on_files(files, config, **kwargs):
    _notes[:] = scan(Path(config["docs_dir"]))
    _by_src.clear()
    _by_src.update({n.src: n for n in _notes})
    _listings.clear()
    for channel, _ in CHANNELS:
        for page in range(1, page_count(_notes, channel) + 1):
            src = listing_src(channel, page)
            _listings[src] = (channel, page)
            if src != "release-notes/index.md":  # a real file
                files.append(File.generated(config, src, content=listing_page(channel, page)))
    return files


def on_page_markdown(text, page, **kwargs):
    note = _by_src.get(page.file.src_uri)
    if not note:
        return text
    page.meta["template"] = "release-note.html"
    text = _BOILERPLATE.sub("", text)
    # The date sits in the left column, so the heading drops it.
    text = re.sub(r"^# .+$", lambda m: _TITLE_DATE.sub("", m.group(0)), text, count=1, flags=re.MULTILINE)
    headline = summary(note)[0]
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
        context["rn"] = listing_context(_notes, channel, number, lambda text: _to_html(text, config))
        return context
    note = _by_src.get(src)
    if not note:
        return context
    same = [n for n in _notes if n.channel == note.channel]
    i = same.index(note)
    context["rn_note"] = {
        "date_label": note.date_label, "channel": note.channel, "channel_label": note.channel_label,
        "kind": note.kind, "listing_url": url_of(listing_src(note.channel, 1)),
    }
    context["rn_newer"] = same[i - 1] if i > 0 else None
    context["rn_older"] = same[i + 1] if i + 1 < len(same) else None
    return context

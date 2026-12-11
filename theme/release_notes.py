"""Read Cloud and Self-hosted release notes from docs/release-notes/ into one dated list.

Shared by the macros module (the feed on release-notes/index.md) and the release notes
hook (the rail and the newer/older links on every release notes page), so both agree
on titles, dates and order. Nothing here is hand-maintained: adding a note file is enough.
"""

from __future__ import annotations

import posixpath
import re
from dataclasses import dataclass
from pathlib import Path

RN_DIR = "release-notes"
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]

_CLOUD_FILE = re.compile(r"^cloud-(\d{4})-(\d{2})(?:-(\d{2}))?(-.+)?\.md$")
_SH_FILE = re.compile(r"^self-hosted-v(\d+)\.(\d+)\.(\d+)\.md$")
_RELEASED = re.compile(r"released on (\w+)(?: (\d{1,2}))?, (\d{4})")
_LINK = re.compile(r"(\]\(|src=\"|href=\")([^)\"\s]+)")
_TOOLS = ("tool versions", "updated tools", "unchanged tools")
_INCLUDE = re.compile(r"\{%\s*include-markdown.*?%\}", re.DOTALL)


@dataclass
class Note:
    src: str            # path relative to docs/, e.g. release-notes/cloud/cloud-2026-11.md
    channel: str        # "cloud" or "self-hosted"
    kind: str           # "Monthly release", "Announcement" or "Version"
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
        monthly = not m.group(3) and not m.group(4)
        # A month's announcements sort just below that month's monthly release.
        day = int(m.group(3) or 0) if not monthly else 31
        # Before monthly notes, releases were dated notes titled "Cloud <date>".
        kind = "Monthly release" if monthly else "Release" if title.startswith("Cloud ") else "Announcement"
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
    body = _intro(note.sections[0][1]) or next(
        (b for h, b in note.sections[1:] if b and h.lower() not in _TOOLS), "")
    body, _ = _first_items(body, FEED_ITEMS)
    more = "Read the full announcement" if note.kind == "Announcement" else f"Read {note.title}"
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


def _version_key(note: Note) -> tuple[int, ...]:
    return tuple(int(part) for part in _SH_FILE.match(posixpath.basename(note.src)).groups())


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
    versions = None
    if channel == "self-hosted" and page == 1:
        # By version, not release date: a patch can ship after the next major (v3.5.1 after v4.0.0).
        shipped = sorted((n for n in notes if n.channel == "self-hosted"), key=_version_key, reverse=True)
        versions = [{"label": n.title.replace("Self-hosted ", ""), "url": n.url, "date_label": n.date_label}
                    for n in shipped]
    return {
        "channel": channel, "page": page, "pages": pages, "entries": entries, "versions": versions,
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

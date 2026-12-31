#!/usr/bin/env python3
"""Check built or fetched HTML pages for the on-page items in references/seo-checklist.md §1.

Usage:
  python3 page-check.py site/              every .html file under a build output directory
  python3 page-check.py a.html b.html      named files
  curl -fsSL https://example.org/ | python3 page-check.py -      one fetched page

It parses the HTML, because line-based grep misreads minified pages: two <h1> on one line
count as one, and one-line JSON-LD looks empty. It reads only: no network, no file writes.
What it cannot judge (is the title specific, does the description fit) is left to the reader.

Exit code: 0 nothing found, 1 findings, 2 usage error or nothing to check.
"""
import json
import sys
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path

if sys.version_info < (3, 11):
    sys.stderr.write(f"page-check.py needs Python 3.11 or newer; this is Python "
                     f"{sys.version.split()[0]} ({sys.executable})\n")
    sys.exit(2)

VAGUE_LINK_TEXT = {"click here", "here", "this", "link", "read more", "more", "learn more"}
HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.titles, self.descriptions, self.canonicals = [], [], []
        self.robots, self.headings, self.jsonld, self.links = [], [], [], []
        self.images_without_alt = []
        self._svg = 0            # an <svg> may carry its own <title>; that is not the page's
        self._capture = None     # (kind, end tag, text parts)

    def _start_capture(self, kind, tag):
        self._capture = (kind, tag, [])

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "").strip() for k, v in attrs}
        if tag == "svg":
            self._svg += 1
        elif tag == "html":
            self.lang = a.get("lang") or None
        elif tag == "title" and not self._svg:
            self._start_capture("title", tag)
        elif tag == "meta":
            name = a.get("name", "").lower()
            if name == "description":
                self.descriptions.append(a.get("content", ""))
            elif name in ("robots", "googlebot"):
                self.robots.append(a.get("content", "").lower())
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonicals.append(a.get("href", ""))
        elif tag == "img":
            if "alt" not in a:
                self.images_without_alt.append(a.get("src", "?"))
            elif self._capture:                 # an image link is named by its alt text
                self._capture[2].append(a["alt"])
        elif tag in HEADINGS:
            self._start_capture(tag, tag)
        elif tag == "script" and a.get("type", "").lower().startswith("application/ld+json"):
            self._start_capture("jsonld", tag)
        elif tag == "a" and "href" in a and self._capture is None and "aria-label" not in a:
            self._start_capture("link", tag)

    def handle_data(self, data):
        if self._capture:
            self._capture[2].append(data)

    def handle_endtag(self, tag):
        if tag == "svg" and self._svg:
            self._svg -= 1
        if not self._capture or tag != self._capture[1]:
            return
        kind, _, parts = self._capture
        self._capture = None
        text = "".join(parts)
        flat = " ".join(text.split())
        if kind == "title":
            self.titles.append(flat)
        elif kind == "jsonld":
            self.jsonld.append(text)
        elif kind == "link":
            self.links.append(flat)
        else:
            self.headings.append((int(kind[1]), flat))


def check_jsonld(blocks):
    out = []
    for i, block in enumerate(blocks, 1):
        try:
            data = json.loads(block)
        except ValueError as e:
            out.append(f"JSON-LD block {i} is invalid, so consumers ignore it: {e}")
            continue
        for item in data if isinstance(data, list) else [data]:
            if not isinstance(item, dict):
                out.append(f"JSON-LD block {i} is not an object")
                continue
            if "@context" not in item:
                out.append(f"JSON-LD block {i} has no @context")
            if "@type" not in item and "@graph" not in item:
                out.append(f"JSON-LD block {i} has no @type")
    return out


def check_page(page):
    out = []
    if any("noindex" in r or "none" in map(str.strip, r.split(",")) for r in page.robots):
        out.append("noindex: search engines are told to leave this page out")
    if not page.titles or not page.titles[0]:
        out.append("no <title>")
    elif len(page.titles) > 1:
        out.append(f"{len(page.titles)} <title> elements")
    if not page.descriptions or not page.descriptions[0]:
        out.append("no meta description")
    elif len(page.descriptions) > 1:
        out.append(f"{len(page.descriptions)} meta descriptions")
    if not page.canonicals:
        out.append("no canonical URL")
    elif len(page.canonicals) > 1:
        out.append(f"{len(page.canonicals)} canonical URLs")
    elif not page.canonicals[0].startswith(("http://", "https://")):
        out.append(f"canonical URL is not absolute: {page.canonicals[0]!r}")
    if not page.lang:
        out.append("no lang attribute on <html>")
    h1 = sum(1 for level, _ in page.headings if level == 1)
    if h1 != 1:
        out.append(f"{h1} <h1> elements, expected 1")
    previous = 0
    for level, text in page.headings:
        if previous and level > previous + 1:
            out.append(f"heading level jumps from h{previous} to h{level}: {text!r}")
        previous = level
    for src in page.images_without_alt:
        out.append(f"image without an alt attribute: {src}")
    for text in page.links:
        if text.lower().rstrip(".") in VAGUE_LINK_TEXT:
            out.append(f"link text does not say where it goes: {text!r}")
    return out + check_jsonld(page.jsonld)


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv else 2
    sources = []
    for arg in argv:
        path = Path(arg)
        if arg == "-":
            sources.append(("(stdin)", sys.stdin.buffer.read()))
        elif path.is_dir():
            found = sorted(p for p in path.rglob("*") if p.is_file() and p.suffix in (".html", ".htm"))
            sources += [(str(p), p.read_bytes()) for p in found]
        elif path.is_file():
            sources.append((str(path), path.read_bytes()))
        else:
            sys.stderr.write(f"page-check.py: no such file or directory: {arg}\n")
            return 2
    if not any(raw.strip() for _, raw in sources):
        sys.stderr.write("page-check.py: no HTML to check\n")
        return 2

    findings, titles, descriptions = 0, defaultdict(list), defaultdict(list)
    for name, raw in sources:
        page = Page()
        page.feed(raw.decode("utf-8", errors="replace"))
        page.close()
        for finding in check_page(page):
            print(f"{name}: {finding}")
            findings += 1
        if page.titles and page.titles[0]:
            titles[page.titles[0]].append(name)
        if page.descriptions and page.descriptions[0]:
            descriptions[page.descriptions[0]].append(name)
    for label, seen in (("title", titles), ("meta description", descriptions)):
        for text, names in seen.items():
            if len(names) > 1:
                print(f"same {label} on {len(names)} pages ({', '.join(names)}): {text!r}")
                findings += 1
    print(f"Checked {len(sources)} page(s), {findings} finding(s). Not checked: wording, "
          f"response headers (status, X-Robots-Tag), redirects, robots.txt, sitemap, orphan pages.")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

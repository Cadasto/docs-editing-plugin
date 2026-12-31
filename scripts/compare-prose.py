#!/usr/bin/env python3
"""List what an edit lost or added: numbers, links, code, quotations and headings.

Usage: python3 compare-prose.py BEFORE.md AFTER.md

An advisory list, not a verdict. A lost number is right when the edit cut an unsourced claim,
and wrong when it fell out of a rewritten sentence; only the editor can tell which. It compares
these literal items only, so it cannot see a changed unit ("40 ms" to "40 s") or meaning.

Exit code: 0 whether or not there are differences, 2 for a usage error.
"""
import re
import sys
from collections import Counter
from pathlib import Path

if sys.version_info < (3, 11):
    sys.stderr.write(f"compare-prose.py needs Python 3.11 or newer; this is Python "
                     f"{sys.version.split()[0]} ({sys.executable})\n")
    sys.exit(2)

FENCE_RE = re.compile(r"^[ \t]*(?P<f>```+|~~~+)[^\n]*\n.*?^[ \t]*(?P=f)[^\n]*$", re.M | re.S)
CODE_RE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)", re.S)
LINK_RE = re.compile(r"\]\(\s*<?([^)>\s]+)>?[^)]*\)")
URL_RE = re.compile(r"https?://[^\s)>\]\"']+")
HEADING_RE = re.compile(r"^#{1,6}[ \t]+(.+?)[ \t]*#*[ \t]*$", re.M)
QUOTE_RE = re.compile(r"\"([^\"\n]{3,})\"|“([^”\n]{3,})”")
BLOCKQUOTE_RE = re.compile(r"^>[ \t]?(.*\S)[ \t]*$", re.M)
# A number is any word with a digit in it, so v3.9, PHP8 and 40ms count. A minus sign belongs to
# it unless a letter or digit comes first, as in 10-20 and UTF-8.
WORD = r"[^\W_]*\d[^\W_]*"
NUMBER_RE = re.compile(rf"(?<![^\W_])[-\u2212]?\.?{WORD}(?:[.,:]{WORD})*(?:[ \t]?%)?")


def take(regex, text, pick):
    """Collect matches, then blank them so a later pattern does not count them again."""
    found = Counter(pick(m) for m in regex.finditer(text))
    return found, regex.sub(" ", text)


def items(text):
    out = {}
    out["code block"], text = take(FENCE_RE, text, lambda m: m.group(0).strip())
    out["inline code"], text = take(CODE_RE, text, lambda m: m.group(2).strip())
    links, text = take(LINK_RE, text, lambda m: m.group(1))
    urls, text = take(URL_RE, text, lambda m: m.group(0).rstrip(".,;:"))
    out["link"] = links + urls
    out["heading"] = Counter(m.group(1) for m in HEADING_RE.finditer(text))
    out["block quote line"] = Counter(m.group(1) for m in BLOCKQUOTE_RE.finditer(text))
    out["quotation"] = Counter((m.group(1) or m.group(2)).strip() for m in QUOTE_RE.finditer(text))
    out["number"] = Counter(re.sub(r"\s", "", m.group(0)).replace("\u2212", "-") for m in NUMBER_RE.finditer(text))
    return out


def shorten(text):
    text = " ".join(text.split())
    return text if len(text) <= 90 else text[:87] + "..."


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("usage: compare-prose.py BEFORE.md AFTER.md\n")
        return 2
    texts = []
    for arg in argv:
        try:
            texts.append(Path(arg).read_text(encoding="utf-8", errors="replace"))
        except OSError as e:
            sys.stderr.write(f"compare-prose.py: {e}\n")
            return 2
    before, after = items(texts[0]), items(texts[1])
    differences = 0
    for kind in before:
        for label, delta in (("lost", before[kind] - after[kind]), ("added", after[kind] - before[kind])):
            for text, count in delta.items():
                times = f" (x{count})" if count > 1 else ""
                print(f"{label:5} {kind}: {shorten(text)}{times}")
                differences += count
    if differences:
        print(f"{differences} difference(s). Account for each one: intended, or restore it. "
              "Units and meaning were not checked.")
    else:
        print("No numbers, links, code, quotations or headings were lost or added. "
              "Units and meaning were not checked.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Build a review page from any .md doc (the .md stays the source): one band per "## " section, a nav of them.

Usage, from the ways clone:
  uv run --project <ways clone> python -X utf8 -I tools/review-pages/build_doc.py
      <doc.md> <out index.html> <head.html> <strip.txt> "<by>" [--state <STATE.md>]

<strip.txt> holds the header's one paragraph (what waits on the person), in the doc's markdown; its first line, if it
starts with "# ", is the page's title instead of the doc's own. Give STATE instead of a file, with --state <STATE.md>,
to take the header from the item in that STATE's section 4 whose Source line names this doc, its one holder (an item
there is the ask); once decided, from the newest section 2 entry that names the doc (the person's word, its one
holder). STATE is read by the section numbers of ways/the-record.md.

The page's head gets a `claude:search` meta right after its <title>: the doc's title and opening paragraph, cut to
whole sentences, under 600 characters.
"""
import argparse
import html
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build2 import (body_html, head_with, inline, opening_paragraph, search_description,  # noqa: E402
                    sections, stamp, state_section)

ap = argparse.ArgumentParser(description="Build a review page from a .md doc.")
ap.add_argument("doc")
ap.add_argument("out")
ap.add_argument("head")
ap.add_argument("strip", help="a file holding the header's paragraph, or STATE (then give --state)")
ap.add_argument("by", help="who builds the page; the time beside it is read from the clock")
ap.add_argument("--state", help="the project's STATE.md, where the strip is STATE")
args = ap.parse_args()
DOC, OUT, HEAD, STRIP = args.doc, args.out, args.head, args.strip
STAMP = stamp(args.by)

md = io.open(DOC, encoding="utf-8").read()
title = re.search(r"^# (.+)$", md, flags=re.M).group(1).strip()
if STRIP == "STATE":
    if not args.state:
        sys.exit("the strip is STATE, so give the project's STATE.md with --state <path>")
    _st = io.open(args.state, encoding="utf-8").read()
    _name = os.path.basename(DOC)
    _sec4 = state_section(_st, 4)
    _items = [i for i in re.split(r"^#### ", _sec4, flags=re.M)[1:]
              if re.search(r"^- Source: .*" + re.escape(_name), i, flags=re.M)]
    assert len(_items) <= 1, f"STATE section 4 has {len(_items)} items whose Source names {_name}"
    if _items:
        strip = re.split(r"^- ", _items[0].partition("\n")[2], flags=re.M)[0].strip()
    else:  # decided: the newest section 2 entry naming the doc is its header
        _entries = [e for e in re.split(r"^- (?=\*\*20)", state_section(_st, 2), flags=re.M)[1:] if _name in e]
        assert _entries, f"neither STATE section 4 nor section 2 names {_name}"
        strip = re.sub(r"\s*\n\s*", " ", _entries[0]).strip()
else:
    strip = io.open(STRIP, encoding="utf-8").read().strip()
if strip.startswith("# "):
    title, _, strip = strip.partition("\n")
    title, strip = title[2:].strip(), strip.strip()
top, secs = sections(md)
intro = "\n".join(l for l in top.split("\n") if not l.startswith("# "))


def sid(t):
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", t).lower()).strip("-")[:40] or "s"


nav = '<nav class="nav" aria-label="Sections">' + "".join(
    f'<a href="#{sid(t)}">{inline(re.sub(r"^[0-9]+[.] ", "", t))}</a>' for t, _ in secs) + "</nav>"
# What the page is: the doc's own title and opening paragraph (not the strip's, which is what waits on the person).
doc_title = re.search(r"^# (.+)$", md, flags=re.M).group(1).strip()
opening = opening_paragraph(md)
head = head_with(io.open(HEAD, encoding="utf-8").read(), inline(title), search_description(doc_title, opening))
src = os.path.abspath(DOC)
page = [head, '<body><header class="band strip"><div class="wrap">', "<h1>" + inline(title) + "</h1>",
        '<p class="ask">' + inline(" ".join(strip.split())) + "</p>",
        f'<p class="meta">{STAMP} · source: <code>{html.escape(src)}</code></p>' + nav + "</div></header>"]
if intro.strip():
    page.append('<section class="band" id="start"><div class="wrap"><div class="src">' + body_html(intro)
                + "</div></div></section>")
for i, (t, b) in enumerate(secs):
    cls = "plate" if i % 2 == 0 else ""
    page.append(f'<section class="band {cls}" id="{sid(t)}"><div class="wrap"><h2>{inline(t)}</h2>'
                + body_html(b) + "</div></section>")
page.append("</body></html>\n")
io.open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(page))
print("written", OUT)

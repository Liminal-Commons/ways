"""The markdown helpers the review-page builders share (build_doc.py and build_desk.py import this module).

It renders the markdown a doc or a STATE uses to HTML: inline marks, lists, tables, headings, paragraphs and fenced
code blocks. It reads STATE by the section numbers of ways/the-record.md (2 decisions, 4 waiting, 5 next). And it
writes a page's head: its title and the `claude:search` meta that says what the page is. And it writes the stamp, the
line in a page's header that says when and by whom it was built.
"""
import datetime
import html
import re
import sys


def stamp(by: str, now: "datetime.datetime | None" = None) -> str:
    """The stamp: the time read from the clock here, never passed in, and who built the page. A time a session types
    drifts from the clock (ways/working-with-a-person.md, *Read the clock before any stamp*). `now` is for the tests."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    return f"{now:%Y-%m-%d %H:%M} UTC, by {html.escape(by, quote=False)}"


def inline(t: str) -> str:
    t = html.escape(t, quote=False)
    codes = []

    def keep(m):
        codes.append("<code>" + m.group(1) + "</code>")
        return f"\x00{len(codes) - 1}\x00"

    t = re.sub(r"`([^`]+)`", keep, t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<span class="ref">\1</span>', t)
    t = re.sub(r"\b(inv|pos)-(\d+)\b", r'<a class="sid" href="#\1-\2">\1-\2</a>', t)
    t = re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], t)
    return t


def slug(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:48]


def render_list(items):
    out = []

    def walk(i, level):
        ordered = items[i][1]
        start = items[i][3] if len(items[i]) > 3 else 1
        out.append((f'<ol start="{start}">' if start != 1 else "<ol>") if ordered else "<ul>")
        while i < len(items) and items[i][0] >= level:
            if items[i][0] > level:
                i = walk(i, items[i][0])
                continue
            out.append("<li>" + inline(items[i][2]))
            i += 1
            if i < len(items) and items[i][0] > level:
                i = walk(i, items[i][0])
            out.append("</li>")
        out.append("</ol>" if ordered else "</ul>")
        return i

    walk(0, items[0][0])
    return "".join(out)


def render_table(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    head, body = cells[0], cells[2:]
    o = ['<div class="scroll"><table class="stack"><thead><tr>']
    o += [f"<th>{inline(h)}</th>" for h in head]
    o.append("</tr></thead><tbody>")
    for r in body:
        o.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
    o.append("</tbody></table></div>")
    return "".join(o)


def render_pre(lines):
    """A fenced code block: its text escaped, its lines kept."""
    return "<pre>" + html.escape("\n".join(lines), quote=False) + "</pre>"


FENCE = re.compile(r"^(\s*)```")


def blocks(md: str):
    lines = md.split("\n")
    para, items, table = [], [], []
    fence = None  # the indent of the opening fence, while inside a fenced block
    code = []

    def flush():
        nonlocal para, items, table
        res = []
        if para:
            res.append(("p", "<p>" + inline(" ".join(para)) + "</p>"))
        if items:
            res.append(("list", render_list(items)))
        if table:
            res.append(("table", render_table(table)))
        para, items, table = [], [], []
        return res

    for ln in lines:
        if fence is not None:
            if FENCE.match(ln) and not ln.strip().strip("`"):
                yield ("pre", render_pre(code))
                fence, code = None, []
            else:  # inside the block: the opening fence's indent comes off, nothing else changes
                code.append(ln[fence:] if not ln[:fence].strip() else ln.lstrip())
            continue
        h = re.match(r"^(#{1,3})\s+(.*)$", ln)
        li = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", ln)
        fm = FENCE.match(ln)
        if fm:
            yield from flush()
            fence = len(fm.group(1))
        elif not ln.strip():
            yield from flush()
        elif h:
            yield from flush()
            yield ("h" + str(len(h.group(1))), h.group(2))
        elif ln.startswith("|"):
            if para or items:
                yield from flush()
            table.append(ln)
        elif ln.startswith(">"):
            if items or table:
                yield from flush()
            para.append(ln.lstrip("> ").strip())
        elif li:
            if para or table:
                yield from flush()
            indent = len(li.group(1))
            level = 0 if indent == 0 else (1 if indent <= 3 else 2)
            num = int(li.group(2)[:-1]) if li.group(2)[0].isdigit() else 1
            items.append([level, li.group(2)[0].isdigit(), li.group(3), num])
        elif items and ln.startswith(" "):
            items[-1][2] += " " + ln.strip()
        else:
            if items or table:
                yield from flush()
            para.append(ln.strip())
    yield from flush()
    if fence is not None:  # a fence never closed: what it holds is still shown as code
        yield ("pre", render_pre(code))


def sections(md: str):
    """The text before the first "## " heading, and each "## " section as (title, body). A "## " line inside a
    fenced code block is code, not a heading."""
    top, out, cur, in_fence = [], [], None, False
    for ln in md.split("\n"):
        if FENCE.match(ln):
            in_fence = not in_fence
        if not in_fence and ln.startswith("## "):
            cur = (ln[3:].strip(), [])
            out.append(cur)
        else:
            (cur[1] if cur else top).append(ln)
    return "\n".join(top), [(t, "\n".join(b)) for t, b in out]


def body_html(md: str) -> str:
    o = []
    for kind, pay in blocks(md):
        if kind == "h3":
            o.append(f'<h3 id="{slug(pay)}">{inline(pay)}</h3>')
        elif kind in ("h1", "h2"):
            o.append(f"<h2>{inline(pay)}</h2>")
        else:
            o.append(pay)
    return "\n".join(o)


def state_section(state_md: str, n: int) -> str:
    """The body of STATE's section n ("## n. Title"), up to the next numbered section. A STATE may leave a number
    out (section 3, where nothing runs), so the end is the next section found, not n + 1."""
    m = re.search(r"^## " + str(n) + r"\. .*?$(.*?)(?=^## [0-9]+\. |\Z)", state_md, flags=re.M | re.S)
    if not m:
        sys.exit(f"the STATE has no section {n} (a heading that begins `## {n}. `)")
    return m.group(1)


def plain(t: str) -> str:
    """Markdown text as plain text: marks and link targets removed, white space single."""
    t = re.sub(r"`([^`]*)`", r"\1", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\1", t)
    return " ".join(t.split())


def opening_paragraph(md: str) -> str:
    """The first paragraph of a doc after its title: a run of plain lines, not a heading, list, table or fenced block.
    A quotation line counts as text. Empty if the doc has none."""
    para, in_fence = [], False
    for ln in md.split("\n"):
        if FENCE.match(ln):
            in_fence = not in_fence
            continue
        skip = in_fence or re.match(r"^(#{1,6}\s|\||\s*([-*]|\d+\.)\s)", ln)
        if not ln.strip() or skip:
            if para:
                break
            continue
        para.append(ln.lstrip("> ").strip())
    return " ".join(para)


def search_description(title: str, opening: str, limit: int = 600, most: int = 4) -> str:
    """What a page is, for its `claude:search` meta: the title as a sentence, then the opening paragraph's sentences,
    whole ones only, at most `most` of them and under `limit` characters in all. A bold label that opens the
    paragraph ("What this is.") is dropped. If the title alone is over the limit it is cut at a word, the one case
    of a cut that is not a whole sentence."""
    first = plain(title).rstrip(".!?:;, ") + "."
    text = plain(re.sub(r"^\*\*[^*]+\.\*\*\s*", "", opening))
    sentences = [first] + [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", text) if s]
    out = []
    for s in sentences:
        if len(out) == most or len(" ".join(out + [s])) >= limit:
            break
        out.append(s)
    if not out:
        return first[:limit - 1].rsplit(" ", 1)[0]
    return " ".join(out)


def head_with(head: str, title_html: str, description: str) -> str:
    """The page head with its <title> set, and right after it the claude:search meta carrying the description."""
    meta = f'<meta name="claude:search" content="{html.escape(description, quote=True)}">'
    new, n = re.subn(r"<title>.*?</title>", lambda m: "<title>" + title_html + "</title>\n" + meta, head, count=1)
    if n != 1:
        sys.exit("the head file has no <title> element")
    return new

"""The check of the ways: refuses a way that does not keep the shape of ways_index.py's parse, and reports what it
only notes.

Usage, from the root of the product (a clone of the ways repository):
    uv run --project . python -X utf8 -I tools/plugin/check_ways.py                 (the product's own docs)
    uv run --project . python -X utf8 -I tools/plugin/check_ways.py --page <file>   (a project's page of its own ways)

Exit code: 0 when nothing is refused, 1 when anything is, 2 on a usage error. Each refusal is printed as
`file:line: <finding>`; each report, which never changes the exit code, as `file:line: report: <note>`.

Refused (the design's section 3): a way missing a field, a field out of order, twice or unknown, text outside the
fields, a *When:* over 12 words, a *Settles:* that is not one question, a *Since:* that is neither a date nor
*proposed*, a field with nothing in it; a name used twice; a question held twice (the same after lower case and
dropping small words); a link that does not resolve, a *Within:* chain that loops, a *Serves:* that names no
principle; a retired way with no date or no successor that exists; a built file out of date.
Reported: a way whose *Answer:* runs over 12 lines, a way that serves no principle, and two questions that share most
of their words. *Why* and *Held by* are read for presence only.

In page mode the page is read as one more doc of project ways, against the general docs of the product (its parts
that no field opens are not ways, and its older retired entries are reported, not refused): its links
are written from the product's root (`ways/delegating.md`), *Serves:* names a general principle or none, and a
question written the same as a general way's is refused unless the way's *Within:* says `narrows` and names it.

Narrowest readings, where the design is silent: *Serves:* `none` is exact; `the frame, *<clause>*` needs the clause
in the frame's paragraph, in any case; small words are the list SMALL; two questions are near when at least 3 words
remain in each and their words overlap by 0.7 or more (Jaccard); a *Within:* or *See also:* links the first heading
that stands in italics after the optional link.
"""

import datetime
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ways_index  # noqa: E402
from ways_index import FIELDS, OPTIONAL, parse_link  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
MAX_WHEN_WORDS = 12
MAX_ANSWER_LINES = 12
NEAR = 0.7
SMALL = {"a", "an", "the", "of", "to", "in", "on", "at", "for", "by", "with", "is", "are", "was", "were", "be", "do",
         "does", "did", "i", "me", "my", "we", "our", "you", "it", "its", "this", "that", "and", "or", "as"}


class Finder:
    """The findings and reports of one run: each (path, line, text)."""

    def __init__(self):
        self.findings = []
        self.reports = []

    def refuse(self, path, line, text):
        self.findings.append((path, line, text))

    def report(self, path, line, text):
        self.reports.append((path, line, text))


def question_words(text):
    """A question as its words, lower case, without punctuation or small words."""
    return [w for w in re.findall(r"[a-z0-9']+", text.lower()) if w not in SMALL]


def frame_paragraph(docs):
    """The frame's paragraph in principles.md's opening, or None."""
    doc = next((d for d in docs if d.path == "principles.md"), None)
    if not doc:
        return None
    found = re.search(r"\*\*The frame\.\*\* (.+?)(?:\n\n|\Z)", "\n".join(doc.opening), flags=re.S)
    return " ".join(found.group(1).split()) if found else None


class Check:
    def __init__(self, docs, project=()):
        """docs: every Doc; project: the paths of the docs that are a project's page, not the product's."""
        self.docs = docs
        self.project = set(project)
        self.by_path = {d.path: d for d in docs}
        self.out = Finder()
        self.frame = frame_paragraph(docs)

    # ------------------------------------------------------------ links

    def target(self, doc, link):
        """The way a link names, or a string saying why there is none."""
        return ways_index.find_target(self.by_path, doc, link, self.project)

    def is_principle(self, way):
        return way.doc == "principles.md" and ways_index.serves_frame(way)

    # ------------------------------------------------------------ one way

    def shape(self, doc, way):
        out = self.out
        for line, text in way.stray:
            out.refuse(doc.path, line, f"{way.name}: text outside the fields: {text[:40]}")
        seen = {}
        for item in way.fields:
            if item.name in seen:
                out.refuse(doc.path, item.line, f"{way.name}: field *{item.name}:* written twice")
            seen[item.name] = item
            if not item.text:
                out.refuse(doc.path, item.line, f"{way.name}: field *{item.name}:* is empty")
        for name in FIELDS:
            if name not in seen and name not in OPTIONAL:
                out.refuse(doc.path, way.line, f"{way.name}: missing field *{name}:*")
        last = -1
        for item in way.fields:
            place = FIELDS.index(item.name)
            if place < last:
                out.refuse(doc.path, item.line, f"{way.name}: field *{item.name}:* is out of order")
            last = max(last, place)
        when = seen.get("When")
        if when and len(when.text.split()) > MAX_WHEN_WORDS:
            out.refuse(doc.path, when.line,
                       f"{way.name}: *When:* is {len(when.text.split())} words, at most {MAX_WHEN_WORDS}")
        settles = seen.get("Settles")
        if settles and settles.text and not (settles.text.endswith("?") and settles.text.count("?") == 1):
            out.refuse(doc.path, settles.line, f"{way.name}: *Settles:* is not one question ending in a question mark")
        since = seen.get("Since")
        if since and since.text and since.text != "proposed" and not valid_date(since.text):
            out.refuse(doc.path, since.line, f"{way.name}: *Since:* is neither a date (YYYY-MM-DD) nor proposed")
        answer = seen.get("Answer")
        if answer:
            count = len([line for line in answer.lines if line.strip()])
            if count > MAX_ANSWER_LINES:
                out.report(doc.path, answer.line, f"{way.name}: *Answer:* runs {count} lines; does it settle two "
                           "questions?")
        serves = seen.get("Serves")
        if serves and serves.text.lower() == "none":
            out.report(doc.path, serves.line, f"{way.name}: serves no principle")

    def links(self, doc, way):
        out = self.out
        for name in ("Within", "See also"):
            item = way.get(name)
            if not item or not item.text:
                continue
            link = parse_link(item.text)
            if link is None:
                out.refuse(doc.path, item.line, f"{way.name}: *{name}:* names no way (a link and a *Heading*)")
                continue
            found = self.target(doc, link)
            if isinstance(found, str):
                out.refuse(doc.path, item.line, f"{way.name}: *{name}:* {found}")
        self.serves(doc, way)

    def serves(self, doc, way):
        item = way.get("Serves")
        if not item or not item.text or item.text.lower() == "none":
            return
        out = self.out
        if ways_index.serves_frame(way):
            clause = re.search(r"\*([^*]+)\*", item.text)
            if doc.path != "principles.md" or way.get("Within"):
                out.refuse(doc.path, item.line, f"{way.name}: *Serves:* the frame is for a way of principles.md "
                           "with no *Within:*")
            elif not clause:
                out.refuse(doc.path, item.line, f"{way.name}: *Serves:* the frame names no *clause*")
            elif self.frame is None:
                out.refuse(doc.path, item.line, f"{way.name}: principles.md holds no `**The frame.**` paragraph")
            elif clause.group(1).lower() not in self.frame.lower():
                out.refuse(doc.path, item.line, f"{way.name}: *Serves:* clause *{clause.group(1)}* is not in the "
                           "frame")
            return
        link = parse_link(item.text)
        if link is None:
            out.refuse(doc.path, item.line, f"{way.name}: *Serves:* names no principle (a link and a *Heading*)")
            return
        found = self.target(doc, link)
        if isinstance(found, str):
            out.refuse(doc.path, item.line, f"{way.name}: *Serves:* {found}")
        elif not self.is_principle(found):
            out.refuse(doc.path, item.line, f"{way.name}: *Serves:* *{link.heading}* is not a principle")

    def loops(self, doc, way):
        """Refuse a way that lies on a *Within:* loop: its chain of larger ways comes back to it."""
        here, seen = (doc, way), set()
        while id(here[1]) not in seen:
            seen.add(id(here[1]))
            item = here[1].get("Within")
            link = parse_link(item.text) if item and item.text else None
            found = self.target(here[0], link) if link else None
            if found is None or isinstance(found, str):
                return
            if found is way:
                self.out.refuse(doc.path, way.get("Within").line, f"{way.name}: *Within:* loops back to it")
                return
            here = (self.by_path[found.doc], found)

    # ------------------------------------------------------------ all ways

    def retired(self, doc):
        out = self.out
        if doc.path in self.project:
            self.page_retired(doc)
            return
        for entry in doc.retired:
            label = entry.name or "(unnamed)"
            if not entry.name:
                out.refuse(doc.path, entry.line, "a retired way has no name (a bullet opening in bold)")
            if not entry.date:
                out.refuse(doc.path, entry.line, f"retired way {label}: no date (`Retired YYYY-MM-DD`)")
            link = parse_link(entry.successor) if entry.successor else None
            if link is None:
                out.refuse(doc.path, entry.line, f"retired way {label}: names no successor (`Replaced by "
                           "[doc](doc.md), *Heading*`)")
                continue
            found = self.target(doc, link)
            if isinstance(found, str):
                out.refuse(doc.path, entry.line, f"retired way {label}: successor: {found}")

    def page_retired(self, doc):
        """A project's page: an entry not in the form is reported, since a page may keep older entries as written."""
        for entry in doc.retired:
            link = parse_link(entry.successor) if entry.successor else None
            if not entry.name or not entry.date or link is None:
                self.out.report(doc.path, entry.line, f"retired entry {entry.name or '(unnamed)'}: not in the form "
                                "(a name in bold, `Retired YYYY-MM-DD`, `Replaced by [doc](doc.md), *Heading*`)")
                continue
            found = self.target(doc, link)
            if isinstance(found, str):
                self.out.refuse(doc.path, entry.line, f"retired way {entry.name}: successor: {found}")

    def questions(self):
        out = self.out
        ways = [(d, w) for d in self.docs for w in d.ways]
        names = {}
        for doc, way in ways:
            key = (way.name, doc.path in self.project)
            if key in names:
                first = names[key]
                out.refuse(doc.path, way.line, f"{way.name}: the name is used twice (also {first[0].path}:"
                           f"{first[1].line})")
            names.setdefault(key, (doc, way))
        words = [(d, w, question_words(w.text("Settles") or "")) for d, w in ways]
        for i, (d1, w1, q1) in enumerate(words):
            for d2, w2, q2 in words[i + 1:]:
                if not q1 or not q2:
                    continue
                p1, p2 = d1.path in self.project, d2.path in self.project
                if q1 == q2:
                    # Where one is the project's and one the product's, the project's is the one refused.
                    (doc, way), (od, ow) = ((d1, w1), (d2, w2)) if p1 and not p2 else ((d2, w2), (d1, w1))
                    if p1 != p2 and self.narrows(doc, way, ow):
                        continue
                    out.refuse(doc.path, way.get("Settles").line,
                               f"{way.name}: its question is also held by {ow.name} ({od.path}:{ow.line})")
                elif p1 == p2 and near(q1, q2):
                    out.report(d2.path, w2.get("Settles").line,
                               f"{w2.name}: its question shares most of its words with {w1.name} "
                               f"({d1.path}:{w1.line})")

    def narrows(self, doc, way, general):
        """Whether a project's way says it narrows that general way."""
        item = way.get("Within")
        link = parse_link(item.text) if item and item.text else None
        return link is not None and link.kind == "narrows" and self.target(doc, link) is general

    def run(self):
        for doc in self.docs:
            for way in doc.ways:
                self.shape(doc, way)
                self.links(doc, way)
                self.loops(doc, way)
            self.retired(doc)
        self.questions()
        self.out.findings.sort(key=lambda i: (i[0], i[1]))
        self.out.reports.sort(key=lambda i: (i[0], i[1]))
        return self.out


def valid_date(text):
    try:
        datetime.date.fromisoformat(text)
    except ValueError:
        return False
    return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", text))


def near(first, second):
    a, b = set(first), set(second)
    return len(a) >= 3 and len(b) >= 3 and len(a & b) / len(a | b) >= NEAR


def built_findings(root):
    """The built files that are out of date, as findings; the build's own refusal is one too."""
    import build_plugin
    try:
        stale = build_plugin.stale_files(Path(root))
    except SystemExit as stopped:
        return [("tools/plugin/build_plugin.py", 0, f"the build refused: {stopped.code}")]
    return [(name, 0, "built file out of date: run tools/plugin/build_plugin.py") for name in stale]


def check_product(root, built=True):
    """Run every check on a product folder: returns (findings, reports)."""
    docs = ways_index.load(root)
    out = Check(docs).run()
    if built:
        out.findings.extend(built_findings(root))
    return out.findings, out.reports


def check_page(page, root):
    """Run the checks on a project's page against the product's general docs: returns (findings, reports).

    Only the page's own ways are held to the rules; the product's docs are read as the ways it links to and as the
    questions it must not repeat."""
    page = Path(page)
    general = ways_index.load(root)
    name = page.as_posix()
    doc = ways_index.parse_doc(name, page.read_bytes().decode("utf-8"), page=True)
    out = Check(general + [doc], project=[name]).run()
    return [i for i in out.findings if i[0] == name], [i for i in out.reports if i[0] == name]


def show(path, line, text):
    return f"{path}:{line}: {text}"


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    root = ROOT
    page = None
    while args:
        flag = args.pop(0)
        if flag in ("--root", "--page") and args:
            value = args.pop(0)
            if flag == "--root":
                root = Path(value)
            else:
                page = value
        else:
            print(__doc__.split("\n\n")[0] + "\n" + __doc__.split("\n\n")[1], file=sys.stderr)
            return 2
    if page is not None:
        if not Path(page).is_file():
            print(f"check_ways: no such file: {page}", file=sys.stderr)
            return 2
        findings, reports = check_page(page, root)
    else:
        findings, reports = check_product(root)
    for item in findings:
        print(show(*item))
    for path, line, text in reports:
        print(show(path, line, "report: " + text))
    print(f"check_ways: {len(findings)} finding(s), {len(reports)} report(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())

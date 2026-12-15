"""Small made-up products for the tests of the ways tools: a few docs in the shape of the design's section 1."""

import tempfile
from pathlib import Path

PRINCIPLES = """# Principles

The principles the ways serve.

*Read when:* a design or a change needs a judgment of how.

**The frame.** Together, people and agents turn intent into work that is true and costs no more than it needs. Each
principle fills out one clause.

## Keep it true

- *When:* saying that something is done or works
- *Settles:* what may I say is done?
- *Answer:* Claim only what was checked.
- *Why:* agents sound sure whether or not they checked.
- *Serves:* the frame, *true*
- *Since:* 2026-12-10
- *Held by:* advice

## Spend in proportion

- *When:* deciding how much to spend
- *Settles:* how much do I spend?
- *Answer:* Spend in proportion to what is at stake.
- *Why:* attention is scarce.
- *Serves:* the frame, *costs no more than it needs*
- *Since:* 2026-12-10
- *Held by:* advice

## Retired

None yet.
"""

ALPHA = """# Alpha

Opening of alpha.

*Read when:* the work touches alpha matters, which are many and varied, and which a session meets often in a day.

## First way

- *When:* starting the first kind of work
- *Settles:* where does the first thing go?
- *Answer:* Put it in the first place.
  Say so.
- *Why:* it is found there.
- *Serves:* [principles.md](../principles.md), *Keep it true*
- *Since:* 2026-12-01
- *Held by:* advice

## Second way

- *When:* finishing the first kind of work
- *Settles:* when is the first thing finished?
- *Answer:*
  1. Check it.
  2. Say what was checked.
- *Why:* unchecked work is not finished.
- *Serves:* [principles.md](../principles.md), *Keep it true*
- *Within:* *First way*
- *See also:* [beta.md](beta.md), *Third way*, for what comes after
- *Since:* proposed
- *Held by:* a check; advice for the rest

## Retired

- **An old way** (one workspace's way). Retired 2026-12-08. Replaced by *First way*: the first place holds it.
"""

BETA = """# Beta

Opening of beta.

*Read when:* the work touches beta matters.

## Third way

- *When:* after the first kind of work
- *Settles:* what comes after the first kind of work?
- *Answer:* Begin the next.
- *Why:* work goes on.
- *Serves:* none
- *Within:* [alpha.md](alpha.md), *Second way*
- *Since:* 2026-12-02
- *Held by:* advice

## A fresh check before a design goes to the person

- *When:* a design is drafted
- *Settles:* who reads a design before the person does?
- *Answer:*
  - **The lenses that recur,** read by the session before it drafts:
    - a term a stranger would not know ([alpha.md](alpha.md), *First way*);
    - a fact held twice ([beta.md](beta.md), *Third way*).
- *Why:* the faults are not seen by their author.
- *Serves:* [principles.md](../principles.md), *Keep it true*
- *Since:* 2026-12-03
- *Held by:* the fresh-check agent

## The brief

- *When:* a piece is handed off
- *Settles:* what does a brief hold?
- *Answer:*
  1. **A brief holds the piece's own part:** what to build.
  2. **The common rules:**
     - keep to the piece ([alpha.md](alpha.md), *First way*);
     - stop every process you start
       before you finish.
- *Why:* an agent starts with nothing.
- *Serves:* [principles.md](../principles.md), *Keep it true*
- *Since:* 2026-12-03
- *Held by:* the agent for a piece

## Retired

None yet.
"""

CORE = [("ways/alpha.md", "First way"), ("ways/beta.md", "Third way")]
LENSES = ("ways/beta.md", "A fresh check before a design goes to the person", "The lenses that recur")
PIECE = ("ways/beta.md", "The brief", "The common rules:")

PLUGIN = '{"name": "ways", "version": "1.2.3"}\n'
FILES = {"principles.md": PRINCIPLES, "ways/alpha.md": ALPHA, "ways/beta.md": BETA,
         ".claude-plugin/plugin.json": PLUGIN}


def write_product(root, files=None, edits=()):
    """Write a product folder under root. files replaces the whole set; edits is a list of (path, old, new): old is
    replaced once by new in that doc's text, and must be found there."""
    files = dict(FILES if files is None else files)
    for path, old, new in edits:
        assert old in files[path], (path, old)
        files[path] = files[path].replace(old, new, 1)
    for path, text in files.items():
        target = Path(root) / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text.encode("utf-8"))
    return Path(root)


def temp_product(test, edits=(), files=None):
    """A product folder in a temporary folder that the test removes."""
    folder = tempfile.TemporaryDirectory()
    test.addCleanup(folder.cleanup)
    return write_product(folder.name, files, edits)

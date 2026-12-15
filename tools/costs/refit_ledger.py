"""Refit a cost ledger's header to the neutral column names, once; its rows are not touched.

Usage: refit_ledger.py <ledger.tsv>

The ledger (time-and-cost.md, *An estimate before, a ledger row after*) is a tab-separated file whose first line names
the columns. Three were named for one vendor and one person; they become neutral:
  claude_working_min -> agent_working_min
  his_messages       -> person_messages
  words_to_him       -> words_to_person

The tool refuses a file that is not a ledger (no `piece` first column, or none of the three old names and not all
three new ones) and writes nothing. A ledger already refit is left as it is. Only the first line is rewritten, in
bytes, so every row and every line ending is kept. Exit codes: 0 refit or already neutral; 2 refused.
Standard library only.
"""

import sys

RENAMES = {"claude_working_min": "agent_working_min", "his_messages": "person_messages",
           "words_to_him": "words_to_person"}


def refit(data):
    """(new bytes, message) for a ledger's bytes; raises ValueError, saying why, for a file that is not a ledger."""
    head, sep, rest = data.partition(b"\n")
    ending = b"\r" if head.endswith(b"\r") else b""
    names = head.rstrip(b"\r").decode("utf-8").split("\t")
    if names[0] != "piece" or len(names) < 2:
        raise ValueError("the first line is not a ledger header (its first column is not `piece`)")
    old = [n for n in names if n in RENAMES]
    new = [n for n in names if n in RENAMES.values()]
    if len(old) == len(RENAMES):
        out = "\t".join(RENAMES.get(n, n) for n in names).encode("utf-8") + ending
        return out + sep + rest, "refit: the header names the neutral columns now; the rows are unchanged"
    if not old and len(new) == len(RENAMES):
        return data, "already neutral: nothing changed"
    raise ValueError("the header holds %d of the 3 old column names and %d of the 3 new: not a ledger this tool "
                     "knows" % (len(old), len(new)))


def main(argv):
    if len(argv) != 1:
        print(__doc__.split("\n\n")[0], file=sys.stderr)
        return 2
    try:
        with open(argv[0], "rb") as handle:
            data = handle.read()
        out, message = refit(data)
    except (OSError, ValueError) as error:
        print(f"refit_ledger.py: refused {argv[0]}: {error}", file=sys.stderr)
        return 2
    if out != data:
        with open(argv[0], "wb") as handle:
            handle.write(out)
    print(message)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

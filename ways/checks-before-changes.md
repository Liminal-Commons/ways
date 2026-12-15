# Checks before changes

What a session reads before it changes anything, the order of shape, check and code, and what counts as checked.
Dependencies have their own doc, [dependencies.md](dependencies.md); a shared node's ways are
[shared-nodes.md](shared-nodes.md); landing work is [reviewing-and-landing.md](reviewing-and-landing.md).
How to read a way: [how to read a way](../docs/how-to-read-a-way.md).

*Read when:* changing code, a contract or a check; running checks; a screen people see; a flaky check; what runs, a
secret or a key; a shared machine; Windows.

## Read the machine's rules first

- *When:* working on a shared machine, before changing anything that runs
- *Settles:* on a shared machine, what comes before the project's own rules?
- *Answer:*
  1. On a shared machine, read its rules before the project's: its rules file, and its alert, status and tools pages
     where it has them (the alert first, if one exists). They are the machine's, held there, and cited, not restated.
  2. A finding in the machine's vulnerability ledger that the person has already accepted (that package, that version)
     needs nothing. A new finding, or a new version of an accepted one, is the person's to accept or have fixed, asked
     at the end of the session's message.
- *Why:* the machine's rules are held there, so a copy here would drift; several people's agents build at once.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *See also:* [shared-nodes.md](shared-nodes.md), *Who owns what on a node*, for what a shared node's rules take in
- *Since:* 2026-12-06
- *Held by:* the machine's guard hook, for what it blocks; advice for the rest

## The shape, then its checks, then the code

- *When:* changing what crosses a seam: messages, inputs, answers, refusals
- *Settles:* in what order do a shape, its checks and its code come?
- *Answer:*
  1. Write the contract first: what crosses a seam has one holder of its shape.
  2. Write the checks from the contract, and see them fail for want of the code.
  3. Write the code until they pass.
  4. Change a shape's schema, its examples and its callers in one commit.
- *Why:* a shape with one holder cannot drift from its callers; a check written first can fail.
- *Serves:* [principles.md](../principles.md), *Write it down, once*
- *Since:* 2026-12-06
- *Held by:* the contract's own check (a command such as `npm run check:contract`)

## The whole check before every commit

- *When:* about to commit
- *Settles:* which checks run before every commit?
- *Answer:* Run the project's whole check before each commit, and pass it: its one check command, such as
  `npm run check`. For docs, the prose check is part of it ([writing.md](writing.md), *The prose check*). Read its exit
  code as it is (*Claim no more than was checked*). Where the project's full check (every suite, its long end-to-end
  runs included) is long, it is not part of this: it runs once after a run of landings
  ([reviewing-and-landing.md](reviewing-and-landing.md), *A full check after a run of landings*). On a machine several
  sessions share, where the whole check cannot run before every commit, each commit runs the checks near its change
  (the tests of what it changed and of what points to it), and the whole check runs after a run of landings, one
  runner at a time. A check that reads the repository's files reads the untracked ones that are not ignored as well as
  the tracked ones (`git ls-files --cached --others --exclude-standard`), so a new file is checked before its first
  commit; it passes over a path listed there that is a link or no longer exists, rather than failing on it.
- *Why:* a commit that fails the check lands the failure on whoever comes next.
- *Serves:* [principles.md](../principles.md), *Claim only what was checked*
- *Since:* 2026-12-03
- *Held by:* the project's check command; a pre-commit hook where the project has one

## Landing against a named baseline

- *When:* a piece is ready to land and some checks already fail
- *Settles:* may a piece land while some checks fail?
- *Answer:* Land when every check passes but a named baseline of failures, the same as before the piece began, each
  baseline failure said to wait on what (a part not built yet, a phase to come). A failure outside the baseline stops
  the landing until it is mended or understood.
- *Why:* a baseline named before the piece shows which failures the piece caused. It was practised in landings before,
  each landing's record having a *Checks* section.
- *Serves:* [principles.md](../principles.md), *Claim only what was checked*
- *See also:* [reviewing-and-landing.md](reviewing-and-landing.md), *A landing's record*, which says the baseline
- *Since:* 2026-12-08
- *Held by:* advice; the landing's record says the baseline

## A check changes only where a decided design replaces it

- *When:* a check fails, or a change would edit, repair or remove one
- *Settles:* a check fails: may I edit, repair or remove it?
- *Answer:*
  1. Change an existing check only where a decided design replaces what it asserts, and name each such change, with
     why, in the report of the work.
  2. A check of a flow that no longer exists is removed, not repaired.
  3. A dependency update changes no check.
  4. An assumption of a check that no design names may change; the commit says which, and why.
- *Why:* a check bent to pass proves nothing; a check of a flow that is gone cannot fail. It was practised before in
  briefs to agents, in their *Rules*.
- *Serves:* [principles.md](../principles.md), *Claim only what was checked*
- *See also:* [dependencies.md](dependencies.md), *Keeping them current*, for an update that breaks a check
- *Since:* 2026-12-08
- *Held by:* advice; the review of the diff ([reviewing-and-landing.md](reviewing-and-landing.md))

## Try before you keep

- *When:* a change can be run and rolled back, as a dry run
- *Settles:* may I keep a change before I have seen what it would do?
- *Answer:* Where the system can run a change and roll it back, run it so first, read what it would do, and keep it
  only when the answer is what you meant.
- *Why:* a change seen before it is kept can be undone.
- *Serves:* [principles.md](../principles.md), *Claim only what was checked*
- *Since:* 2026-12-01
- *Held by:* the system, where it offers a dry run; advice otherwise

## A refusal teaches

- *When:* a tool, hook, guard or model refuses a step
- *Settles:* a refusal: retry, or follow it?
- *Answer:* Read the refusal and change what it names; mend the step, never retry it. Never look for another path to the
  same write.
- *Why:* a refusal marks a rule someone set; another path to the same write goes round the rule.
- *Serves:* [principles.md](../principles.md), *People decide*
- *Since:* 2026-12-01
- *Held by:* the system's refusals; advice for the rest

## Claim no more than was checked

- *When:* saying what was checked, or what a check showed
- *Settles:* what may I claim as checked, and what is unverified?
- *Answer:*
  1. Run the checks that cover what you changed and what points to it.
  2. Read a check's exit code as it is, never through a pipe that hides it.
  3. Say what was not checked, and what still runs.
  4. A check that cannot fail is not a check; for one whose flow is gone, see *A check changes only where a decided
     design replaces it*.
  5. A claim about a cause or an absence (why something failed, that nothing does a thing) is read first at its
     source: the code, or the data that steers it (a config, a row, a graph), never from an account of it.
- *Why:* on 2026-12-03 a deploy's wait script piped through `| tail` hid a failed smoke check; on 2026-12-14 a cause and
  an absence, each said from an account of the code, were wrong, and the source was both code and the data it read.
- *Serves:* [principles.md](../principles.md), *Claim only what was checked*
- *Since:* 2026-12-01
- *Held by:* advice

## A screen is checked by looking at it

- *When:* calling a change to what people see on a screen done
- *Settles:* is a passing test enough for a change to what people see?
- *Answer:*
  1. Look at it as people will: capture the served build at a desktop size and at a phone's size, with its overlays
     open as they combine (drawers, dialogs, notices, bars that stay fixed).
  2. Read each capture for overlap, clipping, layers stacked in the wrong order, text too faint to read, and the
     parts of a phone's screen that hardware covers. Mend each before calling the change done.
  3. Say which sizes and states were looked at, and which were not (*Claim no more than was checked*).
  4. A check of a screen finds what it checks by what a person meets there (its words, its role), not by where it
     sits, so a change of layout leaves the check standing.
- *Why:* tests passed while screens overlapped, clipped and hid text, again and again in one project's builds; when
  one project's layout changed, about ten checks broke only because they found things by where they were.
- *Serves:* [principles.md](../principles.md), *Claim only what was checked*
- *Since:* 2026-12-12
- *Held by:* advice; a project's capture script, where it has one

## A failure called flaky is traced first

- *When:* a check fails on some runs and passes on others
- *Settles:* run it again, loosen it, or find the cause?
- *Answer:* Trace what happened in a failing run (its requests, messages, logs and timings) before running it again or
  loosening a limit. Loosen a limit only where the trace shows the limit itself was wrong, and say why in the change
  (*A check changes only where a decided design replaces it*). A timeout that comes just after a change to what the
  check waits on is a finding about the change, not load.
- *Why:* three such failures in one project each hid a fault: a storm of a hundred requests, two calls racing for want
  of an await, and a time limit read from the wall clock on a busy shared machine.
- *Serves:* [principles.md](../principles.md), *Claim only what was checked*
- *Since:* 2026-12-12
- *Held by:* advice

## What runs: pinned, and bound close

- *When:* starting, deploying or exposing something that runs
- *Settles:* how is what runs pinned, and where does it listen?
- *Answer:*
  1. Pin each image to an exact version, never a floating one such as the latest.
  2. Bind a listening port to the loopback address, unless something off the machine needs it.
- *Why:* a floating version goes stale silently, and every open port is exposure.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *See also:* [dependencies.md](dependencies.md), *Keeping them current*, for how a pinned version moves
- *Since:* 2026-12-10
- *Held by:* advice; the review of the diff

## Secrets

- *When:* a secret is to be stored, passed on, logged or committed
- *Settles:* where may a secret be kept?
- *Answer:*
  1. Never put a secret in version control, in a remote address, in a trace, or in an environment every process
     inherits (the user's or the machine's). A tunnel address is one.
  2. A project's secrets are files of its own, outside version control: one file per secret, or an ignored file the
     project loads itself. Its launcher hands each secret to the one process that needs it.
  3. A harness keeps its own sign-in where its docs put it, never on a command line, in a log or in chat. People
     keep their own secrets as they like, except in an environment every process inherits.
  4. This keeps a secret where it is meant to be used. It is not access control, where users share one account.
- *Why:* tokens leak from a shared machine, and a secret in the inherited environment reaches every process of every
  harness and can silently win over another credential.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *Since:* 2026-12-10
- *Held by:* a guard in the harnesses that have one; a scan for names in the environment, where there is one; advice
  for the rest

## Post-quantum keys

- *When:* choosing a key, a key exchange or a protocol for a connection
- *Settles:* how do a node's keys and connections move to post-quantum cryptography?
- *Answer:*
  1. Every connection that leaves the machine uses a post-quantum hybrid key exchange wherever the far end offers one.
     Use a library or client that can.
  2. Make no new key for authentication on a 256-bit elliptic curve. Use a post-quantum or hybrid signature where
     the server offers one; otherwise RSA of at least 3072 bits. Rotate the existing keys by a date the node sets.
  3. Where a channel is classical and there is a choice, send no long-lived secret through it.
  4. Measure, do not assume: use the node's read-only measuring tool, where it has one.
- *Why:* recorded traffic can be decrypted later, so key exchange cannot wait, and replacing keys takes time. What is
  offered, by what, and by which date ages fast, so those parts are a node's own.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *Since:* 2026-12-10
- *Held by:* advice; the node's measuring tool and scan, where it has them

## On a Windows machine

- *When:* editing files by script on Windows
- *Settles:* how does a script edit a file on Windows without damaging it?
- *Answer:*
  1. Keep the file's line endings: read and write bytes, or `open(..., newline="")`, not `read_text` and `write_text`.
     `git diff --stat` before a commit shows a rewrite. The rule for endings is
     [writing.md](writing.md), *Lines and endings*.
  2. Change text with the editor's own edit tool. A script that writes text reads that text from a file the editor
     wrote, never from a heredoc. The prose check refuses what a lost backslash leaves (`vertical-tab`,
     `control-char`, and a `tab` in Markdown), and a project's commit hook runs it
     ([tools/prose-check/](../tools/prose-check/README.md), *As a pre-commit hook*).
- *Why:* on Windows, Python's `read_text` and `write_text` turn an LF file into CRLF, and the commit rewrites every
  line; a script through a heredoc can reach Python with its backslashes halved, so a path's `\v` becomes a vertical
  tab, `\t` a tab and `\20` a control character. Learned from one project's commits on 2026-12-04; advice alone kept
  missing it, five times in one session on 2026-12-10.
- *Serves:* none
- *See also:* [writing.md](writing.md), *Lines and endings*, for the rule on endings
- *Since:* 2026-12-04
- *Held by:* `.gitattributes` (`eol=lf`) for line endings; the prose check, in a project's commit hook, for the
  backslashes

## Retired

- **A shared place with no rules** (since 2026-12-09). Retired 2026-12-10, moved. Replaced by
  [shared-nodes.md](shared-nodes.md), *A shared place with no rules*.
- **A resource under a place's rules** (since 2026-12-10). Retired 2026-12-10, moved. Replaced by
  [shared-nodes.md](shared-nodes.md), *A resource under a place's rules*.

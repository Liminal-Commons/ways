# How to read a way

The ways are Markdown docs of decisions, each in one shape. This page says how to read one, and what the terms mean.

- **The person** is whoever the session serves. Where a way gives a number or a setting (about 200 words, the middle
  rung for agents), it is the setting of the person the ways were first written with; a project serving someone else may
  name theirs.
- **The machine** is the computer the session runs on. Where several people's agents share it, it has rules of its
  own (a rules file, and often an alert, a status page, a vulnerability ledger and a guard hook), which come before a
  project's. Such a machine is a *node*.
- **Each way is a decision,** in one shape. Its heading names it. *When:* is the moment a session meets it;
  *Settles:*, the one question it answers, which no other way answers; *Answer:*, what to do; *Why:*, what makes it
  the answer.
- *Serves:* names the principle it applies ([principles.md](../principles.md)), or *none*. *Within:* names the larger
  way it helps complete; *See also:*, a decision held elsewhere, with why.
- *Since:* is the date the person decided it, or *proposed* until their word. A later change is in
  [CHANGELOG.md](../CHANGELOG.md) and never a second date.
- *Held by:* says what makes a way happen without a session remembering it: a tool, a check or a hook. Where nothing
  does, it says advice.
- Each doc ends with *Retired*: the ways retired or renamed, each with what replaced it.
- [index.md](../index.md) lists every way by its moment and question, and the ways within each; it is built from the
  docs, never written by hand.
- A project **cites** a way by its doc and heading (`ways/delegating.md`, *The brief*) and never copies it
  ([the-record.md](../ways/the-record.md), *A project's own ways*).
- **Always-on** ways are those put in front of every session at its start ([hooks/core.md](../hooks/core.md)); the
  others are read when their moment comes.
- **A project's STATE** is its one file of what is decided, what runs and what waits
  ([the-record.md](../ways/the-record.md), *A project's STATE*).
- **A harness** is a program that runs an agent: Claude Code, Gemini CLI, Antigravity, Grok Build, Codex and opencode
  are six ([the install pages](../README.md#install)).
- **A pin** is the release of the ways that a node's projects run, which the node's rules settle; where a harness has
  no pin of its own, a tag of the ways' clone ([shared-nodes.md](../ways/shared-nodes.md), *The pinned release and the
  projects on a node*; [install/on-a-node.md](../install/on-a-node.md)).

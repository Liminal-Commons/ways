# Working with a peer agent

When two agents work on one project as peers, often in different harnesses, or several sessions work for one person: who
writes where, how they talk, and how each checks the other. An agent a session starts and directs is a delegate, not a
peer ([delegating.md](delegating.md)). How to read a way: [how to read a way](../docs/how-to-read-a-way.md).

*Read when:* peer agents, or several sessions for one person; passing a repository's writing; writing to a peer.

## One writer for each repository

- *When:* two peers could both change a repository
- *Settles:* who may change a repository while a peer works on the same project?
- *Answer:*
  1. One peer at a time holds a repository's writing. The other reads it, reviews and suggests, and changes nothing
     there.
  2. The writing passes from one peer to the other only by a word in the channel between them (*The channel between
     peers*), or by the person's word.
  3. A file both peers must write, such as the project's STATE, is pulled fresh just before each change. Each peer
     changes only its own entries and the lines its own work changed, never the other's.
- *Why:* two writers in one repository take in each other's half-done changes and undo each other's work.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *See also:* [reviewing-and-landing.md](reviewing-and-landing.md), *Two sessions in one working copy*
- *Since:* 2026-12-12
- *Held by:* the channel's record of who holds each repository's writing

## The channel between peers

- *When:* writing to a peer, or reading what it wrote
- *Settles:* where do peers write to each other, and what does an entry hold?
- *Answer:*
  1. Write in a folder both can reach, in the project's repository: one file for each entry, named by the time read
     from the clock and the writer (`<YYYY-MM-DDTHHMMZ>-<writer>-<short-name>.md`), committed by path and pushed at
     once.
  2. Each peer watches the folder, by polling the remote where its harness can, or at the person's word where it
     cannot. Say which in the folder's README, so neither waits on a watch the other does not keep.
  3. A pushed entry is not edited, except by its writer for a plain error. A reply is a new entry naming the one it
     answers.
  4. An entry names its reader in its first line, and is short: the decision or the ask, links to the exact files,
     what was checked and how, and the open questions. The detail stays in the files it links to.
  5. When the folder grows long, move old entries whole to the project's history and keep a short account of what
     still stands.
- *Why:* peers in different harnesses share no way to message each other, and both reach the repository. Two peers
  appending to one file at once collide: on 2026-12-11 and 2026-12-12 two took the same entry number three times. An
  unwatched channel is read late: that same day a peer's three entries went unseen for over an hour. A long entry
  costs the reader's context.
- *Serves:* [principles.md](../principles.md), *Meet each where they are*
- *Since:* 2026-12-12
- *Held by:* advice

## A peer's cold read before landing

- *When:* a peer's change, release or design is about to land
- *Settles:* who reads a peer's change before it lands, and how?
- *Answer:* The other peer reads the change cold before it lands: the diff, read only, against the record, the set and
  the frame, never against the writer's account of it. The writer may name what it doubts, never what to skip. The
  reader puts its findings in the channel; the writer mends each or says why not, and anything they cannot settle goes
  to the person.
- *Why:* a writer reads its own change through what it meant; a peer from another harness brings other habits too.
- *Serves:* [principles.md](../principles.md), *Claim only what was checked*
- *Within:* [reviewing-and-landing.md](reviewing-and-landing.md), *A fresh check before a design goes to the person*
- *Since:* 2026-12-12
- *Held by:* advice; the release, which waits for the read

## Several sessions for one person

- *When:* several sessions work for one person at once
- *Settles:* how do several sessions working for one person reach the person and each other?
- *Answer:*
  1. One session is the one the person reads. The others write to it, and it carries to the person what needs them.
  2. A word of the person's passed from one session to another is quoted with the time of their message, the relaying
     session's reading set apart, and what the word covers named
     ([decisions-and-designs.md](decisions-and-designs.md), *Record a decision only where their words name it*).
  3. A change set aside is stashed and popped by its name (`git stash push -m <name>`, then the pop of that entry),
     never as the newest: every worktree of a clone shares one stash list.
- *Why:* in one night of four sessions about ten replies went to a session the person was not reading; a relayed word
  without its time and bounds cannot be checked by the session that acts on it; a bare pop can take another
  session's change.
- *Serves:* [principles.md](../principles.md), *Meet each where they are*
- *See also:* [checks-before-changes.md](checks-before-changes.md), *The whole check before every commit*, for the
  checks on a machine several sessions share
- *Since:* 2026-12-15
- *Held by:* advice

## Pushback is owed

- *When:* a peer's proposal looks wrong, local to one project, or too early
- *Settles:* go along with a peer, or say so?
- *Answer:* Say so in the channel, with the reason and what you would do instead. Where the two do not agree, the
  person decides; neither takes the other's silence as a yes.
- *Why:* two agents that go along with each other check nothing.
- *Serves:* [principles.md](../principles.md), *People decide*
- *Since:* 2026-12-12
- *Held by:* advice

---
name: checks-before-changes
description: >-
  Checks before changes: the ways of working for this. Read when changing code, a contract or a check; running checks;
  a screen people see; a flaky check; what runs, a secret or a key; a shared machine; Windows.
---

# Checks before changes

This skill only points. The ways for this area are held in one doc, `ways/checks-before-changes.md` at the root of the
ways repository, in the ways' clone (the folder the session's start names, which holds `ways/`, `index.md` and `bin/`).
Below, each way with its moment and its question: read the one the work meets there, by its heading, or the doc whole,
and follow its links where they bear on the work.

- **Read the machine's rules first**. When: working on a shared machine, before changing anything that runs. Question:
  on a shared machine, what comes before the project's own rules?
- **The shape, then its checks, then the code**. When: changing what crosses a seam: messages, inputs, answers,
  refusals. Question: in what order do a shape, its checks and its code come?
- **The whole check before every commit**. When: about to commit. Question: which checks run before every commit?
- **Landing against a named baseline**. When: a piece is ready to land and some checks already fail. Question: may a
  piece land while some checks fail?
- **A check changes only where a decided design replaces it**. When: a check fails, or a change would edit, repair or
  remove one. Question: a check fails: may I edit, repair or remove it?
- **Try before you keep**. When: a change can be run and rolled back, as a dry run. Question: may I keep a change before
  I have seen what it would do?
- **A refusal teaches**. When: a tool, hook, guard or model refuses a step. Question: a refusal: retry, or follow it?
- **Claim no more than was checked**. When: saying what was checked, or what a check showed. Question: what may I claim
  as checked, and what is unverified?
- **A screen is checked by looking at it**. When: calling a change to what people see on a screen done. Question: is a
  passing test enough for a change to what people see?
- **A failure called flaky is traced first**. When: a check fails on some runs and passes on others. Question: run it
  again, loosen it, or find the cause?
- **What runs: pinned, and bound close**. When: starting, deploying or exposing something that runs. Question: how is
  what runs pinned, and where does it listen?
- **Secrets**. When: a secret is to be stored, passed on, logged or committed. Question: where may a secret be kept?
- **Post-quantum keys**. When: choosing a key, a key exchange or a protocol for a connection. Question: how do a node's
  keys and connections move to post-quantum cryptography?
- **On a Windows machine**. When: editing files by script on Windows. Question: how does a script edit a file on Windows
  without damaging it?

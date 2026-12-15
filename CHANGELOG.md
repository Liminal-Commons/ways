# What changed

Each release, newest first. A way removed, or changed so that a project must work differently, is a major release; a
way added, a minor; wording and fixes that change no way, a patch. While the repository is private the version stays
below 1.0.0, and a release that would be major raises the minor number instead.

## v0.17.0 (2026-12-15)

- **Six harnesses, equally supported** (`ways 140` to `ways 144`, at his word of 2026-12-15 ~03:55 UTC): Claude Code,
  Gemini CLI, Antigravity, Grok Build, Codex and opencode.
  - **One hook script** (`ways 142`): `bin/ways-hook <harness> <event>` puts the always-on ways in at a session's start,
    in the form each harness takes. The build makes each harness's package under `harnesses/`, and Claude Code's
    `hooks/hooks.json`. A package stays inside the ways' clone: link it, never copy it. Claude Code's start hook runs it
    too, through uv (`uv run --no-project`), so uv must be on the path of the shell that runs the hook. Without it, the
    start hook falls back to printing `hooks/core.md` and the folder line; the time is not printed. The folder line now
    reads "The ways folder:" in place of "The ways plugin folder:", since it names the clone for every harness. Each
    package's `AGENTS.md` links its ways as `../../ways/<doc>.md`, so the links resolve from the package's folder.
  - **An install page for each,** under `install/`, each with the same five headings, its last, *Tried*, saying what was
    run. Claude Code is the harness the ways are used in; the other five are read from each harness's docs, not tried
    (`ways 141` (b), and his ~03:59 word); where a page rests on a fact its harness's docs leave open, it says so.
  - **The README is short:** what the ways are, the six harnesses, and where to read on. A shared machine and its pin
    is `install/on-a-node.md`; how to read a way is `docs/how-to-read-a-way.md`, which every way's doc now links; a
    worked example is `docs/worked-example.md`; the tools are listed in `tools/README.md`.
- **Changed ways:**
  - *Read the clock before any stamp:* the person's message time comes from the harness's hook, its session record
    (`bin/ways-message-time` reads the records it knows), or the person.
  - *An estimate before, a ledger row after* (`ways 143`): the ledger's columns are `agent_working_min`,
    `person_messages` and `words_to_person`.
  - *The pinned release and the projects on a node*, point 5 (`ways 144`): where a harness has no pin of its own, a
    pin is a tag of the ways' clone, and taking a release is checking out the new tag there.
- **Tools:** `tools/records/` reads a harness's session records, Claude Code's first, the others left as a seam that
  the tools name. A reader for Gemini CLI's records, in the design's estimate (about 2 hours), is not built: no harness
  but Claude Code was tried (his word of 2026-12-15 ~03:59), so the format of the others' session records is
  unconfirmed. `tools/costs/` reads each model's prices from the project's config (`[prices."<model>"]`) and stops
  on a model it has no prices for. `tools/costs/refit_ledger.py` refits a ledger's old header to the new columns.
  `tools/commons/build_rules.py check --clone-tag <tag>` checks a pin held as a tag of the clone.
- **What a project must do:** add a `[prices."<model>"]` table to its `costs.toml` for each model it uses
  (`tools/costs/config.example.toml`), and refit its ledger once with `refit_ledger.py`. So this release raises the
  minor number.

## v0.16.0 (2026-12-15)

- **What a reflection by four sessions found** (`ways 123` to `ways 132`, at his words of 2026-12-15 ~01:28 to ~02:09
  UTC). Most of it the ways already said; these are the parts that were new.
  - **A miss:** *Where a change lands* (`learning.md`) gains point 6: name the principle a miss breaks, ask what does
    not fit, list the others of its kind and say where the kind ends; an exception a rule keeps is a hint.
    *Changing a way* (`the-record.md`): a candidate names the principle it serves, and a miss of a way held only by
    advice asks whether a check, a tool or a hook could hold it.
  - **Read at the source:** a claim about a cause or an absence is read first in the code or the data that steers it
    (*Claim no more than was checked*, point 5). A timeout just after a change is a finding (*A failure called flaky
    is traced first*). An estimate names the seams it crosses (*An estimate before, a ledger row after*). A writer
    names to a cold reader what it doubts, never what to skip (*A peer's cold read before landing*).
  - **New ways:** *The walk after a release* (`reviewing-and-landing.md`); *Several sessions for one person*
    (`peer-working.md`); *A reflection* and *The moment of the cycle (a trial)* (`learning.md`); *Walk a step before
    sending the person to it* (`working-with-a-person.md`).
  - **Changed:** *The whole check before every commit*, on a machine several sessions share, runs the checks near each
    change and the whole check after a run of landings. *The channel between peers*: an entry names its reader first.
    *One holder for each fact*: a made copy has a check. *A screen is checked by looking at it*, point 4, and *A check
    changes only where a decided design replaces it*, point 4: checks find what a person meets, and an assumption no
    design names may change, said in the commit. *Lines and endings* points to the rewrap tool. *The prose check*:
    commit and peer messages get a second look at their quotation marks. *A rehearsal before production* uses the way
    back.
  - **Tools** (`ways 129`, and `ways 132`'s): the page builders (`tools/review-pages/`) read the clock for their
    stamp, and take only who builds the page (`"<by>"` in place of `"<stamp>"`). The prose check's `future-stamp`
    reads a date beside a stamp as its day, so an earlier day's time passes, and passes over a file that says it is
    not edited by hand.
  - Ways added, so this release raises the minor number.
- **Wording for any agent and harness** (a read he asked for on 2026-12-15 at about 02:38 UTC): where the docs, the
  core and the index named Claude or Claude Code without need, they now say the agent or the harness, with Claude
  Code as an example where a command is its own (`/usage`, `/clear`, the `ways` plugin, skills). The README follows:
  a project's one line may go in its CLAUDE.md or AGENTS.md, an agent of another harness is named among what the
  short install leaves out, and the example page of how a session works is `docs/how-a-session-works.md`. So do the
  built index's lead-in, *Where a change lands* (`learning.md`) and `time-and-cost.md`, where `/usage` and `/clear`
  are marked as Claude Code's. What the ways ask is unchanged.
- **For any agent and harness** (`ways 133` to `ways 135` (b), at his word of 2026-12-15 ~03:21 UTC): *Which model*
  says agents run on the middle rung of the harness's models, with Sonnet as Claude's; *A page for their review* asks
  for a private page the person can open, an artifact where the harness makes them; *Commit by path, and push* has
  each agent commit as its own identity, set for its worktree or its commits. The core's size stays as it is until
  its trial is read (`ways 136` (a)).

## v0.15.1 (2026-12-13)

- **The front page, refreshed:** `README.md` now opens with what the ways are and what a person gets from them, shows
  three of the ways at work (a session without each and with it) and what a session leaves behind, and gives the
  install as two commands, after a line that says to read what installing brings first (`ways 105` to `ways 108` (a),
  at his word of 2026-12-13 ~22:43 UTC). *What installing brings into a session* is word for word as it was. Three
  docs are named to start with, and one table lists every doc with when to read it. The steps that a first install
  does not need (the clone path, taking a release, a shared machine, an agent of another harness) are lower on the
  page under headings of their own. *How to read a way* gains four terms: always-on, STATE, harness and pin. Every
  fact of the page before is kept. No way changes, so this release raises the patch number.
- **Fixed:** the table of docs lacked `peer-working.md`, added in v0.15.0; it lists all 15 now.

## v0.15.0 (2026-12-12)

- **A screen is checked by looking at it:** a new way in `checks-before-changes.md` (`ways 101` (a), at his word of
  2026-12-12 ~20:46 UTC). A change to what people see is called done only once a capture of the served build has
  been read, at a desktop and a phone size with its overlays open together, for overlap, clipping, stacking, contrast
  and covered edges, and what was not looked at is said. A way added, so this release raises the minor number.
- **A failure called flaky is traced first:** a new way in the same doc (`ways 102` (a), the same word). A check that
  fails only sometimes is traced to its cause before it is run again or its limit loosened. With it, *The whole check
  before every commit* reads the untracked files that are not ignored too, so a new file is checked before its first
  commit, passing over a link or a path that no longer exists. A way added.
- **Working with a peer agent:** a new doc, `ways/peer-working.md` (`ways 103` (a), the same word), with four ways:
  one writer for each repository; the channel between peers, a folder with one file for each entry, watched by each;
  a peer's cold read before landing; and pushback is owed. A doc added, with its skill.
- **Changed:** *The pinned release and the projects on a node*, point 2: on a node whose rules make the shared ways a
  condition of hosting, the plugin is installed once for the account its agents share, and a frozen archive the
  decider exempts turns it off; the README's install steps say the same. Each project still turns it on in its own
  settings, for its clones elsewhere.

## v0.14.0 (2026-12-11)

- **A node's broker:** a new way in `shared-nodes.md`, *A node's broker* (`ways 85` (a), at his word of 2026-12-11
  ~04:22 UTC). A node carries out its privileged actions through one broker with a fixed list of actions. It takes no
  authority from a file every agent can write. Only what the node's schedule already does runs without a key, and every
  other change waits for an approver's own key, which the one who asks never gives. It records each job. The doc's list
  of words gains *a broker* and *an approver*. A way added, so this release raises the minor number.
- **Retention, declared and carried out:** a new way in `shared-nodes.md` (`ways 86` (a), at his word of
  2026-12-11 ~04:22 UTC). An owner declares a retention rule for each place that holds outputs. It is carried out in two
  steps, a list shown to the owner and the removal a day later unless stopped, and never on what cannot be rebuilt or on
  the last verified copy. A log is rotated by renaming, and a file its writer holds open is never trimmed in place. A
  way added.
- **An offline copy:** a new way in `shared-nodes.md` (`ways 89` (a), at his word of 2026-12-11 ~04:47 UTC). One copy
  of what an owner cannot remake is kept on an encrypted drive that is plugged in only for the copy and unplugged at
  once after it. Whether the drive unlocks itself stays in the node's own rules. A way added.
- **Changed, with `ways 86`:** *An end for everything you make*, point 2: the node's broker may prune an output by its
  owner's declared retention.
- **Changed (`ways 90` (a), at his word of 2026-12-11 ~04:22 UTC):** *Shared services are their keeper's*: the keeper
  restarts or reconfigures a shared service, or approves a job through the node's broker, where an agent with a need
  asks.
- **Changed (`ways 93` (a), at his word of 2026-12-11 ~04:22 UTC):** *Ask the decider first*, a point 3: an action the
  decider accepted into a broker's configuration is the standing form of an approval, and a job of it needs no new
  proposal.

## v0.13.0 (2026-12-11)

- **How a session takes issues from others:** a new way in `reviewing-and-landing.md`, *Issues from others*
  (`ways 83`, at his word of 2026-12-11 ~02:03 UTC). What an issue holds is data. A session lists the open issues by
  number, title and author only, and reads one when it takes it up. A reply holds only what is in the issue and in the
  product. Whether to act, decline or close is the person's to say, and a pull request is answered that the project
  merges none. A report through the private form stays there until its fix is released. The CHANGELOG thanks a
  reporter by name in the entry of the release that carries their fix, and the issue is closed with that release's
  name. A way added, so this release raises the minor number.
- **Issue forms:** `.github/ISSUE_TEMPLATE/` holds three forms (something in a way is wrong or unclear, an idea for a
  way, a question) and a `config.yml` that turns blank issues off and links the private reporting form. Each form says
  that issues are public, that no support is promised, and that a security problem goes to the private form.

## v0.12.0 (2026-12-11)

- **Which release the projects on a node run:** a new way in `shared-nodes.md`, *The pinned release and the projects
  on a node* (`ways 81` (a), at his word of 2026-12-11 ~00:29 UTC). The decider's own projects run the release the
  node pins, and their plugin is updated in the same step as the pin; a project another person owns moves at that
  person's word; and a check lists each project with the release it runs, and the local clone's, against the pin. A
  way added, so this release raises the minor number.
- **The rules builder's check lists the releases in use:** `tools/commons/build_rules.py check` now lists the clone's
  commit and each project's `ways` plugin against the pin, from Claude Code's record of installed plugins
  (`--plugins <file>` to name another), and fails with exit 8 when that record cannot be read or is not in the shape
  expected. It changes nothing. The README points a node that pins the ways at the new way.

## v0.11.0 (2026-12-10)

- **The ways of a shared node, in general words:** a new doc, `shared-nodes.md`, holds ten ways a node's rules file can
  take whole: who owns what, one rules file every agent reads, act in your owner's name, touch only what is yours,
  shared services, ask the decider first, leave it as you found it, an end for everything you make, the traces, and
  that a guard reaches one harness while the rules bind all. Five more hold on any machine and sit beside their
  moment: *Each project's environment its own* and *A release waits, and a fix has a due date* in `dependencies.md`;
  *What runs: pinned, and bound close*, *Secrets* and *Post-quantum keys* in `checks-before-changes.md`. *A shared
  place with no rules* and *A resource under a place's rules* move to the new doc with their meaning unchanged, so a
  project that cites them cites `shared-nodes.md`. Three rules are new. At his word of 2026-12-10 ~19:29 UTC: a
  release of one of the person's own projects is taken at once, with no wait, unless work in progress must be
  finished first (`dependencies.md`, *A release waits, and a fix has a due date*); and a project the same person owns
  takes a released way at once, without waiting for a word, while a project another person owns moves at that
  person's word (`reviewing-and-landing.md`, *When other projects take your work*). At his word of ~19:33 UTC
  (`ways 78` (a)): every project's dependency pass is weekly, not monthly (`dependencies.md`, *Keeping them
  current*). Otherwise no rule is new. A project that works on a shared machine or keeps a dependency pass works
  differently, so this release raises the minor number.
- **A tool that builds a node's rules file:** `tools/commons/build_rules.py` builds a shared node's rules file from
  the node's own source and a pinned ways release, each general way included by doc and heading, and refuses a
  general way that names an operating system, a regime or a tool. `check` says whether a built file was edited by
  hand, is stale against its pin, or is over its size limit. `deploy` shows the change first, writes only with
  `--yes`, refuses a hand-edited file unless forced (saving it first, outside the node's shared folder), and appends
  one line to the node's change log. Its README holds the source's format.

## v0.10.0 (2026-12-10)

- **Backslashes on Windows, held by a check:** `checks-before-changes.md`, *On a Windows machine*, point 2: change
  text with the editor's own edit tool, and a script that writes text reads it from a file, never from a heredoc. The
  prose check gains `control-char` (any character below U+0020 but a tab, or U+007F, in any text) and `tab` (in
  Markdown outside fenced code), the marks a lost backslash leaves, so a project's commit hook refuses them. A
  project's sessions work differently, so this release raises the minor number.

## v0.9.0 (2026-12-10)

- **A brief holds only the piece's own part:** `delegating.md`, *The brief*, now says the common rules come with the
  plugin's new agent for a piece, `piece` ([agents/piece.md](agents/piece.md)), built from the way's own list of them;
  where that agent cannot be used, the brief holds the list. A project that writes briefs works differently, so this
  release raises the minor number.
- **A new way:** `checks-before-changes.md`, *A resource under a place's rules*: when a session proposes that a
  resource come under a shared place's rules, or that a rule change; the how is the place's, and every owner's agents
  are told once it decides.
- **An agent of another harness:** the README says how an agent that is not Claude Code takes the ways: its standing
  instructions point at `hooks/core.md` and `index.md` in the ways' local clone.
- **Within ways:** *One right way*'s *Why*: one way gathers decisions into a few recurring shapes, and a shape written
  down can move down the cost-capability ladder.
- **Tools:** the prose check's `--staged` runs every rule on the lines a commit adds (every rule in Markdown; dashes,
  quotes, carriage returns and vertical tabs in other text files), skipping files a project names in
  `.prose-check-ignore`; its README holds a pre-commit hook any agent's commit meets. A new tool, `tools/rewrap`,
  rewraps one list item or paragraph of Markdown to 120 columns. `tools/review-pages/shot_el.py` keeps one profile
  folder (`--profile`) and closes its browser when it ends.

## v0.8.0 (2026-12-10)

- **Each way is a decision, in one shape:** *When:*, *Settles:* (the one question it answers), *Answer:*, *Why:*,
  *Serves:*, *Within:*, *See also:*, *Since:* and *Held by:* (the README's *How to read a way*). *Since* holds one
  date; a date a way stated beside its first is dropped, its change being in this file.
- **One holder for each decision:** 21 decisions settled by two or more ways are each held by one way now, the others
  linking to it. Five that looked alike stay apart, each with its own question.
- **The principles:** ten, under a frame (*Together, people and agents turn a person's intent into work that is true,
  holds together, serves those it reaches, and costs no more than it needs.*), from 18 facts about people and agents
  building together, with the test a principle meets. The four principles that were there stay, each serving one of the
  ten. Every way but two names the principle it serves. One principle, *The least the purpose needs*, no way serves yet;
  by the principles' own test it is a candidate to fold, at the person's word.
- **New ways:** `working-with-a-person.md`, *Asks go at the end, each naming its decision*, *Say plainly what is built
  and what runs*, *A message for another's agent stands alone* and *How a change to what is live is held*;
  `decisions-and-designs.md`, *A choice put to the person* and *A model call is a named decision*; `the-record.md`, *A
  decision reaches every doc*, *What waits on the person* and *A hand-over to a new session*; `delegating.md`, *The
  report an agent returns*; `learning.md`, *Say what the loaded ways changed*; `reviewing-and-landing.md`, *A full
  check after a run of landings*. Most were parts of a way and are ways of their own now.
- **Headings that moved,** each in its doc's *Retired* with its successor:
  - `working-with-a-person.md`, *Messages: short, with asks at the end*: now *Messages: short* and *Asks go at the end,
    each naming its decision*.
  - `the-record.md`, *How a doc here is kept*: now *Changing a way*.
  - `reviewing-and-landing.md`, *A landing reworks its designs whole*: retired, consolidated into `the-record.md`, *A
    decision reaches every doc*.
- **Within ways:** *Which model* and *Reproducible work moves to cheaper capability*: a piece's rung by what being wrong
  costs. *Reuse before you make*: count before ruling. *Where a change lands*: cycles at their own speeds. *Changing a
  way*: a way held by advice whose misses recur moves to a tool, a check or a hook, or is written again. *Read the clock
  before any stamp*: holds the time of the person's message too. *What waits on the person*: a project keeps its
  proposals in one organized set, each with its answer (before, in *A design for their word*). *The research*: a legal
  question is researched to an answer for the person, not by writing to an authority. *A fresh check before a design
  goes to the person*: two new lenses, a decision settled by two ways and a model call not stated as a named decision;
  the *In practice* lens points to *A choice put to the person*. *A full check after a run of landings* and *The whole
  check before every commit* say how the full check and the whole check differ.
- **What a session loads:** the core, 892 words, holds eight ways (the two on messages counted as one in the design),
  opening with the frame. `index.md` lists every way, by doc, with its moment and question; each skill lists its doc's
  ways the same way. A skill's description is its doc's *Read when:* line.
- **New tools:** the ways check (`tools/plugin/check_ways.py`), run by the release, refuses a way out of its shape, a
  question held twice, a link that does not resolve and a retired way with no successor; `bin/ways-index` checks a
  project's own ways in the same shape. The plugin prints the UTC time with each of the person's messages, and the
  prose check's `--staged` refuses a time stamp later than the clock.
- **A release that would be major, numbered 0.8.0** while the repository is private: headings moved. A project that
  cites the ways runs `bin/ways-cite-check docs`, moves each citation it lists to the heading above, and reads its page
  of how a session works against `index.md`.

## v0.7.0 (2026-12-09)

- The core, printed at the start of every session, ends with an index: for each doc, its skill and when to read it.
  Sessions had seldom loaded the skills; whether the index changes that is a trial.
- `decisions-and-designs.md`, *A design for their word*: each option has an *In practice* line of what it would be
  like, with an example; past four choices, the message offers to walk through them a few at a time.
- `decisions-and-designs.md`, *Record a decision only where their words name it*: a word that may or may not be a
  decision leaves the ask open, and it is asked again with both readings.
- `reviewing-and-landing.md`, *A fresh check before a design goes to the person*: the lenses that recur, read before
  drafting and given to every check; the plugin's new `fresh-check` agent is built from them.
- `the-record.md`, *A project's STATE*: its lengths (the opening, sections 2 and 5), a design waiting with its entry
  in the proposals set, and what waits on the person listed in the chat when they ask; *A project's page of how a
  session works*: what the *Interim?* column holds.
- New tools, each with a command in the plugin's `bin/`, run by its path (the core names the plugin's folder):
  `state-check` (STATE's shape, run by the desk's builder), `cite-check` (a project's citations of the ways, run when it
  takes a release) and `message-time` (the time of the person's message, from the transcript).
- `writing.md`, *Plain English*, and `working-with-a-person.md`, *Their words, exactly*: their *Held by* lines made
  true.
- A minor release: ways and tools are added. No project must work differently; the state check and the citation check
  report, and change nothing.

## v0.6.0 (2026-12-09)

- `working-with-a-person.md`, *What the world meets is theirs to release*: how it is held, for a project with
  something live. Six things to aim for, whatever carries a change to what is live: no keys of the session's own, a
  fixed list of acts, the person approving the act that will run, a record of each act, a way back, and a gate the
  session never changes. An aim the project's mechanism cannot yet hold is marked in its table of kinds of change.
- New: `checks-before-changes.md`, *A shared place with no rules*: the six questions a shared place's rules answer,
  proposed to the person where a place has none.
- New: `reviewing-and-landing.md`, *When other projects take your work*: a list of who takes it, a message after each
  release, each project moving at its person's word, and a change that would stop a project's sessions told first.
- A minor release: ways are added. A project with nothing live, and one with its mechanism already recorded, need not
  work differently.

## v0.5.0 (2026-12-09)

- Ready to be public: the MIT licence; a README for strangers, with what installing brings into a session; how to
  report a problem (SECURITY.md) and how to contribute (by issue, CONTRIBUTING.md); the plugin's homepage, repository,
  licence and keywords.
- The marketplace is now `liminal-commons`, so the plugin is `ways@liminal-commons`; its skills stay `ways:<doc>`. A
  project that has `ways@ways` moves once: remove the marketplace `ways`, add `liminal-commons`, install
  `ways@liminal-commons` at project scope, and drop `ways@ways` from its settings.
- A minor release, though no way changes: the marketplace's new name asks each project to move once.

## v0.4.0 (2026-12-09)

- New: `law-and-regulation.md`, how a session helps a project's founders make informed choices about the laws that
  may apply: the project's frame, research with its guards, where each obligation goes, choices and counsel marks,
  and when the frame is reviewed. Not legal advice.
- `invariants-and-possibilities.md`, *An item*: a field, *From a law*, for an item that comes from one.
- `decisions-and-designs.md`, *A design for their word*: a design that would change an answer of the project's frame
  says so.
- A minor release: a way is added. The new field is used only by items from a law, and no project must work
  differently.

## v0.3.0 (2026-12-08)

- New: `the-record.md`, *A project's own ways*: where a project writes its own ways and in what shape, how each
  relates to a way here (cites, narrows, adds), which wins, and when one moves up.
- New: `invariants-and-possibilities.md`, a project's set of what must always hold and what must always stay
  possible, kept by a project that makes a system, at the person's word; the fresh check, the brief and a
  landing's record read against it where a project keeps one.
- A minor release: ways are added. A project without a set, and without an exception, works as before.

## v0.2.2 (2026-12-08)

- *What the world meets is theirs to release* is decided in its general form (2026-12-08), no longer proposed. No way
  changes in what it asks.

## v0.2.1 (2026-12-08)

- Nine ways once marked New are decided (2026-12-08) and carry their date: each ask names its decision; landing
  against a named baseline; a check changes only where a decided design replaces it; taking in an agent's work; a
  landing's record; the attribution line; plain English; lines and endings; pages. The mark comes off their
  headings, which now read as they are cited. No way changes in what it asks.

## v0.2.0 (2026-12-08)

- The first release. The ways are written for any project: each says what to do, why and when it was decided, with no
  names or private citations. No way is added, removed or changed in what it asks.
- `principles.md` no longer carries its section on the homes it points to.
- The plugin's version rises from 0.1.0, so a project that installed it sees this release.
- The README says how a project takes a release: Claude Code installs a copy per version, so a pull alone reaches no
  session.

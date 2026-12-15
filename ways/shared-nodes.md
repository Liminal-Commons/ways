# Shared nodes

What holds on any node: a shared machine where several people's agents act at once. These are the ways a node's rules
file takes in general words, each with its reason; how a node keeps each (its paths, tools and numbers) is the node's
own, held beside the way in its own rules. Five more ways hold on any machine, shared or not, and sit in the docs
nearest their moment: [dependencies.md](dependencies.md), *Each project's environment its own* and *A release waits,
and a fix has a due date*; [checks-before-changes.md](checks-before-changes.md), *What runs: pinned, and bound close*,
*Secrets* and *Post-quantum keys*. How to read a way: [how to read a way](../docs/how-to-read-a-way.md).

*Read when:* a shared machine, its owners, its rules or its traces.

The words used here:
- **A shared place** is any place where more than one person's agents act: a machine, a repository, a cloud account.
  **A node** is a shared place that is one machine.
- **An owner** is a person whose agents act on the node. The ways speak of "the person" a session works with; on a
  node, each owner is that person for their own sessions.
- **The decider** is the person whose word decides the node's rules.
- **A broker** is the one gate through which a node carries out its privileged actions.
- **An approver** is a person whose own key a change waits for.
- **A regime** is how a node runs isolated work: containers, virtual machines or plain processes. A node may run more
  than one. These ways name none: they speak of what runs (a process, a container, a machine) and what is kept (a
  file, an image, a disk, a checkpoint, a volume), and a node's own rules hold each regime's rules.

## Who owns what on a node

- *When:* an agent acts on a shared machine where ownership is unclear
- *Settles:* how does a node say who owns what?
- *Answer:*
  1. The node's rules file names its owners, its decider, its shared services and each service's keeper.
  2. Ownership follows the session an agent acts in, not the software: an agent of any harness in an owner's session
     has that owner's ownership.
  3. The node's shared folder holds only its rule files, its generated state, its guards and its traces. Agents read
     all of it and write only in the traces. No secrets file is kept or named there.
- *Why:* several people's agents act as one user on one machine, so without a named owner anyone's work can look like
  a leftover, and a rule with no named decider has no one to ask.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *Within:* [checks-before-changes.md](checks-before-changes.md), *Read the machine's rules first*
- *Since:* 2026-12-10
- *Held by:* advice

## One rules file every agent reads

- *When:* a node's agents of different harnesses must find its rules
- *Settles:* how does every agent on a node find its rules?
- *Answer:*
  1. A node keeps its rules in one file. Every harness carries one pointer to it in its standing instructions: before
     changing anything that runs here, read the rules file, the status page and the tools page, and the alert page
     first if it exists.
  2. A harness that has no pointer yet is listed as owed, with who adds it.
  3. The file's first section lists the state an agent reads before acting, and the node's tools. Use a tool rather
     than improvising; where the tool is the decider's, ask.
- *Why:* agents that do not load these ways still meet the rules, and a rule in a second place drifts from the first.
- *Serves:* [principles.md](../principles.md), *Write it down, once*
- *Within:* [checks-before-changes.md](checks-before-changes.md), *Read the machine's rules first*
- *Since:* 2026-12-10
- *Held by:* the harnesses' standing instructions, where they point at the file; advice for the rest

## The pinned release and the projects on a node

- *When:* a node pins the ways and its projects take the plugin
- *Settles:* which release of the ways do the projects on a node run?
- *Answer:*
  1. The decider's own projects run the pinned release. When a release is taken, the pin moves as the node's rule for
     releases says, and the plugin is updated in the same step.
  2. Where the node's rules make the shared ways a condition of hosting a project, the plugin is installed once for
     the account the agents share, so every project there runs the pin. A frozen archive the decider exempts by name
     turns it off in its own local settings. Each project still turns it on in its own committed settings, for its
     clones on other machines.
  3. Elsewhere, a project another person owns moves at that person's word
     ([reviewing-and-landing.md](reviewing-and-landing.md), *When other projects take your work*, point 3).
  4. A check lists each install on the node with the release it runs, and the local clone's, against the pin.
  5. Where a harness has no pin of its own, a pin is a tag of the ways' clone: taking a release is checking out the
     new tag there.
- *Why:* two copies with no check drift apart, so the rules file could say one thing and the plugin another.
- *Serves:* [principles.md](../principles.md), *Write it down, once*
- *Within:* [shared-nodes.md](shared-nodes.md), *One rules file every agent reads*
- *See also:* [reviewing-and-landing.md](reviewing-and-landing.md), *When other projects take your work*
- *Since:* 2026-12-11
- *Held by:* the rules builder's `check` (`tools/commons/build_rules.py`); advice for the rest

## Act in your owner's name

- *When:* writing a trace, a notice or a commit on a shared machine
- *Settles:* how does an agent show whose session it acts in?
- *Answer:*
  1. Every trace names the agent as `<agent> (<owner>'s session)`.
  2. Where a trace or notice says the owner asked, quote the request with its date, or say where it is.
  3. A commit carries the agent's own name, never a repository's default identity. Each repository's own landing
     rules still apply.
- *Why:* every agent is the same user on the machine, so the trace and the commit's author are the only record of who
  did what, and for whom.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *See also:* [reviewing-and-landing.md](reviewing-and-landing.md), *Commit by path, and push*, for the identity a
  clone commits as
- *Since:* 2026-12-10
- *Held by:* advice; the review of the diff

## Touch only what is yours

- *When:* about to stop, remove or change something on a shared machine
- *Settles:* what may an agent stop, remove or change on a shared node?
- *Answer:*
  1. Never stop, kill, remove or prune a process, container, image, volume, task or folder that you did not start or
     create, unless its owner asked. Then quote the ask in the trace.
  2. Stop only what you started, by its process identifier or its own command line, never by the port it holds.
  3. Never stop a service that everything else on the node stands on. Where the node's rules name one, they say how it
     may be stopped.
- *Why:* several projects share one engine and one user, so anyone's process can look like a leftover; and a port
  often has more than one holder, so stopping by port once took down every container on a machine.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *Since:* 2026-12-10
- *Held by:* a guard in the harnesses that have one; advice for the rest

## Shared services are their keeper's

- *When:* a shared service needs a restart, a change or a load
- *Settles:* who may restart, reconfigure or load models into a node's shared services?
- *Answer:* Never restart or reconfigure a shared service of the node, or load models into it. Its keeper does, or
  approves a job through the node's broker; an agent with a need asks there.
- *Why:* a shared service holds one model, or one state, for each kind of work, and everyone else depends on it.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *Since:* 2026-12-10
- *Held by:* a guard in the harnesses that have one; advice for the rest

## Ask the decider first

- *When:* about to add what outlasts you, install system-wide, or touch others' things
- *Settles:* what is the node's decider asked before it is done?
- *Answer:*
  1. Ask first, as a proposal in the node's channel, before:
     - adding anything that survives a reboot or runs on a schedule: services, scheduled tasks, startup items,
       watchdogs and the schedules of agent harnesses;
     - installing anything system-wide;
     - any networking change: a firewall, an exposed service, a tunnel;
     - automation that acts on other owners' things, across the machine or on a schedule.
  2. Once such automation is approved:
     - it is listed on the tools page with how to pause it;
     - it runs only from a clean, committed tree;
     - it treats every reserved port and active claim as protected;
     - it never touches a shell or window a person opened;
     - it writes each action to the change log.
  3. An action the decider accepted into a broker's configuration is the standing form of an approval; a job of it
     needs no new proposal.
- *Why:* these outlive the agent that made them, or act on everyone at once.
- *Serves:* [principles.md](../principles.md), *People decide*
- *Since:* 2026-12-10
- *Held by:* advice; the automation's own checks

## Leave it as you found it

- *When:* a session on a shared machine is ending
- *Settles:* what does a session leave running on a shared node when it ends?
- *Answer:*
  1. Before your session ends, stop what you started: servers, watchers, tunnels, test runners, shells and their
     wrappers.
  2. Anything meant to stay gets a port reservation if it listens, a change-log line, and an owner, a purpose and a
     review date.
- *Why:* leftovers pile up for days, and a leftover looks the same as someone's live work.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *Since:* 2026-12-10
- *Held by:* advice; the node's scans, for what they find

## An end for everything you make

- *When:* making a copy, build, image, browser or output on a shared machine
- *Settles:* how long does what an agent makes on a shared node live, and who ends it?
- *Answer:*
  1. Keep one working copy of each repository, named in your project's docs. Build from a mirror, an archive or that
     copy, never from a copy made for the occasion, and delete a build or scratch copy in the session that made it.
  2. Anything that writes a new file, image or dump each time it runs (a deploy, a build, a backup, a test, a browser
     check) says how long that output is kept and where the tool is written, and prunes only its own, or the node's
     broker prunes it by its owner's declared retention (*Retention, declared and carried out*). An image you build
     carries a label naming your project, so your pruning cannot reach anyone else's.
  3. A browser ends with its run. A tool that starts one uses one fixed profile folder named for its owner and
     project, and stops the browser it started, by its process identifier, when its run ends, a failed or
     interrupted run too.
  4. Data is never removed automatically. What holds data (a volume, a disk, a checkpoint) is listed for its owner,
     who decides.
  5. A shared store is compacted only in a window the decider names, with notice to every owner beforehand.
- *Why:* what is made and never ended piles up unseen: an image for every commit, copies from earlier eras, profiles
  of browsers whose runs had ended, and once a browser left behind held back a security fix. Compacting a shared store
  stops what runs on it, so it waits for a window; data is each owner's to decide on.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *Within:* [shared-nodes.md](shared-nodes.md), *Leave it as you found it*
- *Since:* 2026-12-10
- *Held by:* the node's scans and digests, for what they find; advice for the rest

## The traces

- *When:* changing, claiming or binding something shared, or finding a rule wrong
- *Settles:* what traces does an agent leave on a shared node, and in what form?
- *Answer:*
  1. A node keeps its traces in one place agents may write in, each kind in its own folder with its format. A trace
     never holds a secret, a tunnel address included.
  2. **Change log:** one append-only line for each change to something that runs (a port, container, service, task, a
     process you stopped, shared configuration, a global install): when, `<agent> (<owner>'s session)`, what, where,
     and why, quoting the ask.
  3. **Claims:** a fix that takes longer than a session is claimed in a file naming who, what and an end date, deleted
     when done. A claim past its end is shown as stale.
  4. **Port reservations:** look before you bind a port. Every port that listens is reserved in a file naming its
     owner, project, process, bind address and purpose, and a review date for what is meant to stay; a port a
     container publishes names the container. Remove the file when the port is freed. Ports for listeners that come
     and go, such as tests' servers, are reserved as a range outside the system's dynamic range, each port claimed by
     one test at a time; never port 0 for them.
  5. **Proposals:** a rule that is wrong, missing or in the way is not worked around. Propose a change, naming who,
     the rule, the change and why; the decider decides and records the reason.
  6. **Notices:** act on a notice to your owner, then add an acknowledgement line to its file. A notice points to the
     rules and never makes a new one.
- *Why:* the traces are the node's memory: without them, agents cannot see who changed what, which work is claimed or
  which port is whose, and a rule's flaw is worked around instead of mended.
- *Serves:* [principles.md](../principles.md), *Write it down, once*
- *Since:* 2026-12-10
- *Held by:* the node's scan, which shows clashes, stale claims and notices without an acknowledgement; advice for the
  rest

## A guard reaches one harness; the rules bind all

- *When:* a rule is guarded in one harness and another harness acts
- *Settles:* does a rule bind an agent that no guard reaches?
- *Answer:*
  1. A guard (a hook, a setting, a check) enforces a rule only for the harness or tool it is set in. The rules bind
     every agent of every harness, guarded or not.
  2. Where a guard refuses a step and the step must run, state the reason with the command. The exception is logged
     under the agent's name.
- *Why:* a guard is one harness's mechanism, so an agent without one meets the rule only as a sentence; and an
  exception that leaves no trace cannot be seen or weighed.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *See also:* [checks-before-changes.md](checks-before-changes.md), *A refusal teaches*
- *Since:* 2026-12-10
- *Held by:* the guards that exist; advice for the harnesses without one

## A shared place with no rules

- *When:* a place where more than one person's agents act has no rules
- *Settles:* what do I do in a shared place that has no rules?
- *Answer:*
  1. A shared place is one where more than one person's agents act: a machine, a cloud account, a server, an
     organisation's repositories. One person's several projects on their own computer are not one.
  2. Where it has rules, they come first ([checks-before-changes.md](checks-before-changes.md), *Read the machine's
     rules first*), and nothing here applies.
  3. Where the person starts one, or a session finds one with no rules, propose rules to the person, held in one file
     in the place, each with its reason. The rules answer:
     1. Who decides a rule, and a disagreement between two owners' agents?
     2. Who owns what, and how does an agent show whose session it acts in?
     3. How is a change to what runs there traced?
     4. How does an agent claim work, and how is a claim past its end found?
     5. How does a rule change?
     6. Which rules are guarded, and how is an exception recorded
        ([checks-before-changes.md](checks-before-changes.md), *A refusal teaches*)?
- *Why:* the answers are the place's own, and only the questions are kept here.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *Within:* [checks-before-changes.md](checks-before-changes.md), *Read the machine's rules first*
- *Since:* 2026-12-09
- *Held by:* advice

## A resource under a place's rules

- *When:* a shared resource harms another owner's work and no rule stops it
- *Settles:* when does a session propose that a resource come under a shared place's rules, or that its rule change?
- *Answer:*
  1. **Propose** when more than one owner's agents use the resource, one owner's use or leftovers can harm another's
     work or block a duty of the place (a security fix, a port, the disk), and either no rule covers it, or a rule
     covers it but not that harm. Otherwise it stays each owner's own.
  2. **How** is the place's: its channel and form for a proposal, as its rules say. Meanwhile nothing another owner
     started is stopped and nothing is worked around
     ([checks-before-changes.md](checks-before-changes.md), *A refusal teaches*).
  3. **Once the place decides,** the session asks that every owner's agents be told through the place's channel for
     notices, whatever their harness (as [reviewing-and-landing.md](reviewing-and-landing.md), *When other projects
     take your work*, does for a release).
- *Why:* a resource several owners use is kept only by rules all their agents meet; a harm with no rule shows the rules
  are not yet enough, and a workaround hides it. Learned when browsers another owner's tools left running blocked a
  machine's security fix: nothing was stopped, and the place took a rule that a browser ends with its run.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *Within:* [checks-before-changes.md](checks-before-changes.md), *Read the machine's rules first*
- *Since:* 2026-12-10
- *Held by:* advice

## A node's broker

- *When:* a privileged action would touch several owners or needs the decider
- *Settles:* how does a node carry out its privileged actions?
- *Answer:*
  1. Through one broker: a list of actions fixed in advance, so that nothing else can be run, each with its arguments
     checked; no free-form command.
  2. It acts only on what its configuration names, which changes only as the node's rules do. It takes no authority
     from a file every agent can write, nor from what an asker says.
  3. An action runs without a key only if the worst it can do is what the node's schedule already does, whoever asks.
     Every other change waits for an approver's own key, which never reaches the node. The one who asks never
     approves.
  4. Where agents share one user account, a token (a secret string sent with each request) says whom an honest agent
     acts for; it guards nothing. Say what the account the broker runs as guards and what it does not. Until the
     broker runs as its own account, an agent that breaks the rules can change what it trusts; say so where the
     node's rules list what the broker guards.
  5. It records each job, and writes one line to the change log.
- *Why:* a privileged action done by hand leaves no list of what it may do, no one to say no, and no record; one done
  by a gate that trusts a writable file is no gate.
- *Serves:* [principles.md](../principles.md), *People decide*
- *Within:* [shared-nodes.md](shared-nodes.md), *Ask the decider first*
- *Since:* 2026-12-11
- *Held by:* advice, until a node's broker exists

## Retention, declared and carried out

- *When:* something writes outputs each run, or a backup or log grows
- *Settles:* what rule does an owner declare for ending old outputs, and how is it carried out?
- *Answer:*
  1. The owner declares a retention rule for each place that holds outputs, as counts or ages.
  2. The tool that wrote them, or the node's broker by that rule, carries it out in two steps: a list of what goes and
     what stays, shown to the owner, then the removal of that list a day later unless stopped.
  3. Never what the owner keeps live and cannot rebuild, and never the last verified copy of what an owner cannot
     remake.
  4. A log is rotated by renaming where its writer reopens it; otherwise only whole dated files past their age go. A
     file its writer holds open is never emptied or trimmed.
- *Why:* what is never ended piles up, and what is ended by a rule nobody wrote is data lost.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *Within:* [shared-nodes.md](shared-nodes.md), *An end for everything you make*
- *Since:* 2026-12-11
- *Held by:* advice; the node's broker once it exists

## An offline copy

- *When:* a node holds what its owners cannot remake
- *Settles:* where is the copy that no attack on the node reaches?
- *Answer:*
  1. Keep one copy of what an owner cannot remake on an encrypted drive that is plugged in only for the copy and
     unplugged at once after it.
  2. A person plugs it in; the copy is checked by reading it back; the node never deletes on it.
  3. A copy that is always plugged in is a second copy, not the offline one.
- *Why:* an attack on the node deletes or encrypts the backups it can reach, and a drive that is out is not reachable.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *Since:* 2026-12-11
- *Held by:* advice; the node's reminder when the copy is old

## Retired

None yet.

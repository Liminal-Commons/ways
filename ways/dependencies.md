# Dependencies

When to take a dependency, and how dependencies are kept current. The machine's release waits and fix times are its own
rules, held in its rules file and cited here. How to read a way: [how to read a way](../docs/how-to-read-a-way.md).

*Read when:* adding, researching or updating a dependency, an image or a runtime; setting up a project's environment;
a release or a fix is waiting.

## When to look for a dependency

- *When:* code would parse, speak or follow a standard; a dependency is proposed
- *Settles:* should this be a dependency, and who approves it?
- *Answer:*
  1. Look for one when code would parse an untrusted format, carry an auth or crypto protocol, follow a standard with
     many edge cases (time zones, mail, HTML), speak a vendor's protocol, or re-implement a published spec in more
     than about 200 lines.
  2. Research it on one page per need: what the project used or called before, first; two to four candidates, each
     with its upkeep and security record, its tree, install scripts and native binaries, licence, and how it would
     be held apart (a worker, WebAssembly); a vulnerability scan of the candidate's lockfile (osv-scanner); and the
     cost of writing it ourselves.
  3. The session proposes and the person approves each runtime dependency, in the project's proposals set. An agent
     never adds one ([delegating.md](delegating.md), *The brief*).
- *Why:* each dependency is code we did not write and must keep current, so it must cost less than writing it; the
  person approves what runs.
- *Serves:* [principles.md](../principles.md), *Spend in proportion*
- *Since:* 2026-12-07
- *Held by:* advice; the review of each diff

## Keeping them current

- *When:* the weekly pass is due, or a fix or update is waiting
- *Settles:* how are the dependencies kept current?
- *Answer:*
  1. What counts: every dependency of the project's code, its runtime (Node, Python) where the project runs it, the
     images it builds from, and any service it runs for itself. The machine's own runtime and tools are the
     machine's, upgraded by its own tool and asked for.
  2. When: a pass each week, a dated item in STATE section 5, which a session meets at its start and does, or says
     why not. It reads the machine's alert and ledger first. Out of the pass, a vulnerability fix
     within the machine's times, taken before the release wait ends only by its stated exceptions, named in the
     commit.
  3. How: on a branch, one dependency per commit, merged when the gates pass:
     - the exact version pinned, through the package manager's release wait (an exception sets the wait to 0 on that
       one command and says which exception in the commit); then a clean install from the new lockfile;
     - its release notes read from the version we have to the new one, and what matters said in the commit;
     - the lockfile's diff read, and every package added or removed named;
     - its licence and publisher compared with the version we have; its attestations compared before and after, and
       a lost attestation stops it;
     - the vulnerability scan of the lockfile passes, and the whole check passes. No check changes in the same
       commit: a check the update breaks is fixed on its own first, or the update is held.
  4. Images: pinned by tag and digest; a new digest taken after the machine's release wait, scanned, moved in one
     commit, rebuilt and checked. Built images keep the machine's lifecycle for images.
  5. Who approves. The session, recorded in the pass: a patch or minor of a dependency in the approved set (the set the
     person confirmed), through every gate, including new versions of packages already in the tree. The person, asked
     with the notes' gist: a major; a new dependency (*When to look for a dependency*); a package new to the tree with
     an install script or a native binary, or a change in how a binary is fetched; a change of licence or publisher; a
     lost attestation; the runtime's next long-term line; a database's major version.
  6. No bot for now: the session's pass does the work; a bot that opens updates would be a proposal of its own.
  7. The record: each update's commit, and each pass's page in the project's results (for example
     `results/dependencies/<date>-pass.md`): what was behind, what was taken, what was held and why, and the next
     pass's date.
- *Why:* an update left behind carries known holes, and one taken blind can bring in a new publisher or a lost
  attestation; the gates and the person's word sit where the risk is. Decided 2026-12-07 for one project, here in its
  general form; a project's own list of packages and images stays its own.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *See also:* [checks-before-changes.md](checks-before-changes.md), *A check changes only where a decided design
  replaces it*, for a check an update breaks
- *Since:* 2026-12-07
- *Held by:* the release waits set in each package manager on the machine; the pass's dated item; advice for the rest

## Each project's environment its own

- *When:* a project needs a runtime or packages, or something unattended starts one
- *Settles:* where do a project's runtime and packages live?
- *Answer:*
  1. Each project has its own environment, built from a manifest and a committed lockfile, with the runtime version
     pinned in the project. Nothing is installed globally.
  2. Anything that runs unattended (a service, a scheduled task, a startup item, a watchdog) names its interpreter, or
     the tool that finds it, by absolute path, never by a bare name.
- *Why:* a global install cannot be audited or rolled back, and a bare name resolves to whatever the search path holds
  that day.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *Since:* 2026-12-10
- *Held by:* the project's own check of its environment, where it has one; advice for the rest

## A release waits, and a fix has a due date

- *When:* taking a release, or a fix for a known vulnerability
- *Settles:* how long does a release wait before it is taken, and when is a fix due?
- *Answer:*
  1. A node sets a wait before a release is taken, by where it comes from: registry packages, vendor-signed apps, and
     a distribution's security updates inside images, which may have none. The numbers are the node's own.
  2. These exceptions take the fix at once: the release is malicious, it is known to be exploited, its vendor or an
     advisory says it is exploited, its chance of exploitation passes a threshold the node sets, or the flaw is
     critical in something serving with a public exploit. With an exception, pin the exact version, check that the
     publisher is the usual one and that the project's issues report no compromise, run the vulnerability scan with
     no malicious-package finding, and say which exception in the commit.
  3. A release of one of the person's own projects, those of the person's own organisation, is taken at once, with no
     wait, unless work in progress must be finished before it can be taken.
  4. A node sets due dates for a fix by severity, the same day for what is malicious or exploited. The clock starts on
     the day the fix may be taken, so the wait never uses up the time to fix.
- *Why:* hijacked releases are pulled within hours to days, so waiting avoids them, and the exceptions cover what is
  exploited before the wait ends; known holes are what attackers use, and a clock that began before the fix could be
  taken would punish the wait.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *See also:* *Keeping them current*, for the weekly pass, and for how a fix is taken and approved
- *Since:* 2026-12-10
- *Held by:* the release waits set in each package manager on the machine; the node's scan and ledger; advice for the
  rest

## Retired

None yet.

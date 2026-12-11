# Security

## What runs

Installed as a plugin, this repository runs one thing by itself: at the start of each session, its hook prints
`hooks/core.md` into the session. The hook fetches nothing and runs no other code. Its skills are text the session
reads. The Python tools under `tools/` run only when someone runs them by hand; what they read and fetch is in the
README, *What installing brings into a session*.

## Supported versions

Only the newest release is kept up to date.

## Reporting a problem

Please report a security problem privately, through this repository's **Security** tab (*Report a vulnerability*),
not in a public issue. Say what you found, how to see it, and which release. No response time is promised.

# The tools

The tools are small command-line programs, standard library only, that hold a way where advice alone would not. They
are never run by a harness's package, only by hand or by a project's own hooks. Python is run through uv:
`uv run --project <this repository's clone> python -X utf8 -I <tool>`.

- [prose-check/](prose-check/README.md): Checks writing against [writing.md](../ways/writing.md); per commit. Reads: The
  `.md` files, or text files, named on the command line.
- [rewrap/](rewrap/README.md): Rewraps one Markdown list item or paragraph to 120 characters. Reads: One file.
- [costs/](costs/README.md): Measures what a session and its agents spend, and the week's costs. Reads: The harness's
  own session records on this machine; given a key, the account's spend from OpenRouter.
- [review-pages/](review-pages/README.md): Builds review pages and a desk from a project's `.md` docs. Reads: A
  project's docs and STATE; two fonts from Google Fonts when a page is opened online.
- [state-check/](state-check/README.md): Reports where a project's STATE has left its shape. Reads: A project's
  `STATE.md` and its proposals.
- [cite-check/](cite-check/README.md): Finds citations of a way in a project's docs that do not resolve. Reads: A
  project's `.md` files and the ways' docs.
- [message-time/](message-time/README.md): Gives the UTC time of a person's message. Reads: The harness's session
  records it knows.
- [commons/](commons/README.md): Builds, checks and deploys a node's rules file; checks the pin. Reads: A node's source
  file, the ways' docs and the installs on the node.
- `plugin/build_plugin.py`: Builds the packages' skills, the always-on core and `index.md` from the docs; `--check` says
  whether they are up to date. Reads: The docs in `ways/`.
- `plugin/check_ways.py`: Checks each way's shape and links; `bin/ways-index` checks a project's page. Reads: The docs
  in `ways/`.

"""A 500 px wide capture of one element of a built page, to look at it before publishing.

Usage (playwright is not a dependency of the ways project, so it is brought in for the run, and Chrome must be
installed):
  uv run --no-project --with playwright python -X utf8 tools/review-pages/shot_el.py
      [--profile <folder>] <page.html> "<css selector>" <out.png>

The browser keeps to the machine's rule (a browser ends with its run): one fixed profile folder, not a new one each
run, by default `ways-review-pages-browser` in the system temp folder, and the browser is closed in a `finally`, so a
failed run closes it too.
"""
import argparse
import sys
import tempfile
from pathlib import Path

DEFAULT_PROFILE = Path(tempfile.gettempdir()) / "ways-review-pages-browser"


def shoot(page_file, selector, out, profile, sync_playwright):
    """Capture selector of the page into out, through a persistent context in the profile folder; always closes it."""
    Path(profile).mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            str(profile), channel="chrome", headless=True, viewport={"width": 500, "height": 900})
        try:
            pg = context.pages[0] if context.pages else context.new_page()
            pg.goto(Path(page_file).resolve().as_uri())
            pg.wait_for_timeout(600)
            pg.locator(selector).screenshot(path=out)
        finally:
            context.close()


def main(argv=None):
    parser = argparse.ArgumentParser(prog="shot_el.py", description="Capture one element of a built page.")
    parser.add_argument("--profile", default=str(DEFAULT_PROFILE), metavar="FOLDER",
                        help="the browser's profile folder (default: %(default)s)")
    parser.add_argument("page")
    parser.add_argument("selector")
    parser.add_argument("out")
    args = parser.parse_args(argv)
    from playwright.sync_api import sync_playwright
    shoot(args.page, args.selector, args.out, args.profile, sync_playwright)
    return 0


if __name__ == "__main__":
    sys.exit(main())

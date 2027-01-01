"""Command line entry point."""
from __future__ import annotations

import argparse
import sys
import webbrowser
from pathlib import Path

from .core import convert


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="md2html", description="Markdown to one self-contained HTML file.")
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("-o", "--out", type=Path, help="output file (only with one input)")
    ap.add_argument("--toc", action="store_true", help="add a table of contents")
    ap.add_argument("--title", help="page title (default: the first heading)")
    ap.add_argument("--css", type=Path, help="extra stylesheet, applied last")
    ap.add_argument("--open", action="store_true", help="open the result in your browser")
    a = ap.parse_args(argv)
    if a.out and len(a.files) > 1:
        ap.error("-o works with one input file")

    failed = False
    for src in a.files:
        try:
            missing: list[str] = []
            page = convert(src.read_text(encoding="utf-8"), title=a.title, toc=a.toc, base=src.parent,
                           extra_css=a.css.read_text(encoding="utf-8") if a.css else "", missing=missing)
            out = a.out or src.with_suffix(".html")
            if out.resolve() == src.resolve():
                print(f"md2html: {src}: output would overwrite the input; choose another name with -o", file=sys.stderr)
                failed = True
                continue
            out.write_text(page, encoding="utf-8")
        except (OSError, UnicodeDecodeError) as err:
            print(f"md2html: {src}: {err}", file=sys.stderr)
            failed = True
            continue
        print(f"{src} -> {out} ({len(page.encode()) / 1024:.0f} KB)")
        for name in missing:
            print(f"  warning: image not found: {name}", file=sys.stderr)
        if a.open:
            webbrowser.open(out.resolve().as_uri())
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

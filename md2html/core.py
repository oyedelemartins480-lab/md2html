"""The conversion itself: text in, HTML out."""
from __future__ import annotations

import base64
import html
import mimetypes
import re
from importlib.resources import files
from pathlib import Path
from urllib.parse import unquote

import markdown
from pygments.formatters import HtmlFormatter

_IMG = re.compile(r'(<img\b[^>]*?\bsrc=")([^"]+)(")')


def _embed_images(body: str, base: Path, missing: list[str]) -> str:
    """Inline local images as data URIs so the file can be sent on its own."""
    def swap(m: re.Match) -> str:
        src = html.unescape(m.group(2))
        if re.match(r"[a-z][a-z0-9+.\-]*:|//", src, re.I):
            return m.group(0)
        path = base / unquote(src)
        if not path.is_file():
            missing.append(src)
            return m.group(0)
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        data = base64.b64encode(path.read_bytes()).decode()
        return f"{m.group(1)}data:{mime};base64,{data}{m.group(3)}"
    return _IMG.sub(swap, body)


def _code_css() -> str:
    light = HtmlFormatter(style="friendly").get_style_defs("pre")
    dark = HtmlFormatter(style="github-dark").get_style_defs("pre")
    # The page stylesheet owns the background, so drop Pygments' own.
    strip = lambda css: "\n".join(line for line in css.splitlines() if line.startswith("pre ."))
    return f"{strip(light)}\n@media (prefers-color-scheme: dark) {{\n{strip(dark)}\n}}"


def convert(text: str, *, title: str | None = None, toc: bool = False, base: Path = Path("."),
            extra_css: str = "", missing: list[str] | None = None) -> str:
    """Return a complete HTML document. Names of images not found go in `missing`."""
    md = markdown.Markdown(
        extensions=["extra", "sane_lists", "smarty", "toc", "codehilite"],
        extension_configs={"codehilite": {"guess_lang": False, "css_class": "code"}, "toc": {"toc_depth": "2-3"}},
    )
    body = md.convert(text)
    body = body.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")
    body = _embed_images(body, base, missing if missing is not None else [])

    if title is None:
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S)
        title = html.unescape(re.sub(r"<[^>]+>", "", h1.group(1))) if h1 else "Document"

    if toc and md.toc_tokens:
        nav = md.toc.replace('<div class="toc">', '<nav class="toc" aria-label="Contents">')
        nav = nav[::-1].replace("</div>"[::-1], "</nav>"[::-1], 1)[::-1]
        head, sep, rest = body.partition("</h1>")
        body = head + sep + nav + rest if sep else nav + body

    css = files("md2html").joinpath("style.css").read_text(encoding="utf-8")
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f"<title>{html.escape(title)}</title>\n<style>\n{css}\n{_code_css()}\n{extra_css}\n</style>\n"
            f"</head>\n<body>\n{body}\n</body>\n</html>\n")

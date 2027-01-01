import base64

from md2html import convert
from md2html.cli import main


def test_title_comes_from_heading_and_is_escaped():
    page = convert("# Fish & *Chips* <3")
    assert "<title>Fish &amp; Chips &lt;3</title>" in page


def test_nothing_is_loaded_from_outside():
    page = convert("# Hi\n\n```python\nx = 1\n```\n\n| a |\n| - |\n| 1 |")
    assert "http" not in page and "<link" not in page and "<script" not in page


def test_code_is_highlighted_and_tables_can_scroll():
    page = convert("```python\ndef f(): pass\n```\n\n| a |\n| - |\n| 1 |")
    assert '<span class="k">def</span>' in page
    assert '<div class="scroll"><table>' in page


def test_toc_goes_after_the_title_and_skips_h1():
    page = convert("# T\n\nIntro\n\n## One\n\n### Deep\n\n## Two", toc=True)
    nav = page[page.index("<nav"):page.index("</nav>")]
    assert page.index("</h1>") < page.index("<nav") < page.index("Intro")
    assert [w in nav for w in ("One", "Deep", "Two", ">T<")] == [True, True, True, False]


def test_local_images_are_embedded_remote_ones_are_not(tmp_path):
    (tmp_path / "my pic.png").write_bytes(b"PNG")
    missing = []
    page = convert("![a](my%20pic.png) ![b](https://x.y/z.png) ![c](gone.png)", base=tmp_path, missing=missing)
    assert "data:image/png;base64," + base64.b64encode(b"PNG").decode() in page
    assert 'src="https://x.y/z.png"' in page
    assert missing == ["gone.png"]


def test_cli(tmp_path, capsys):
    src = tmp_path / "a.md"
    src.write_text("# Ẹ káàárọ̀", encoding="utf-8")
    css = tmp_path / "x.css"
    css.write_text("body{--mine:1}")
    assert main([str(src), "--css", str(css)]) == 0
    out = (tmp_path / "a.html").read_text(encoding="utf-8")
    assert "Ẹ káàárọ̀" in out and "--mine:1" in out
    assert main([str(tmp_path / "nope.md")]) == 1


def test_never_overwrites_its_own_input(tmp_path):
    src = tmp_path / "notes.html"
    src.write_text("# Hi", encoding="utf-8")
    assert main([str(src)]) == 1
    assert src.read_text(encoding="utf-8") == "# Hi"

<p align="center"><img src="assets/banner.svg" alt="md2html" width="100%"></p>

[![CI](https://github.com/oyedelemartins480-lab/md2html/actions/workflows/ci.yml/badge.svg)](https://github.com/oyedelemartins480-lab/md2html/actions/workflows/ci.yml) ![Python 3.10+](https://img.shields.io/badge/Python%203.10%2B-5eead4?style=flat&labelColor=0e131b) ![light and dark](https://img.shields.io/badge/light%20and%20dark-5eead4?style=flat&labelColor=0e131b) [![MIT](https://img.shields.io/badge/licence-MIT-8b98a9?style=flat)](LICENSE)

Write in Markdown, send one HTML file that looks designed. Images and styles are packed inside it, so it opens properly from an email, a USB stick or a phone with no data.

```console
$ md2html examples/release-notes.md --toc -o demo.html
examples/release-notes.md -> demo.html (13 KB)
```

<p align="center"><img src="assets/demo.png" alt="The example document rendered, showing a title, contents, table and highlighted code" width="640"></p>

## Install

```bash
pip install git+https://github.com/oyedelemartins480-lab/md2html
```

## Use

```bash
md2html notes.md              # writes notes.html
md2html notes.md --open       # and opens it
md2html *.md --toc            # many files, each with contents
md2html cv.md --css mine.css  # your styles win
```

From Python:

```python
from md2html import convert

page = convert("# Hello", toc=True)
```

## What the page gets

- A readable line length and type sized for phones first
- Light and dark versions, following the reader's system
- Syntax highlighting done ahead of time, with no JavaScript
- Wide tables that scroll on their own instead of breaking the page
- A print stylesheet, so "Save as PDF" in the browser gives a clean document
- Tables, footnotes, definition lists and fenced code

Local images are embedded. Images with a web address are left as links, and missing ones are reported by name.

## A note on trust

Markdown may contain raw HTML, and it is passed through as written. That is what you want for your own documents. If you convert text from strangers and host it, run the result through a sanitiser first.

Parsing is done by [Python-Markdown](https://python-markdown.github.io/) and highlighting by [Pygments](https://pygments.org/). This project is the styling, embedding and command line around them.

## Licence

MIT. See [LICENSE](LICENSE).

---

Built by [Martins Oyedele](https://wmars.live) in Lagos, Nigeria.

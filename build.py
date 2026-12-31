# /// script
# dependencies = ["markdown-it-py"]
# ///
"""Turns posts/*.md into the site in docs/, which GitHub Pages serves. Run it with: uv run build.py"""

import re
import shutil
from datetime import date
from html import escape
from pathlib import Path
from string import Template

from markdown_it import MarkdownIt

from citations import cited
from contents import contents
from months import months

HERE = Path(__file__).parent
SITE = HERE / "docs"
PAGE = Template((HERE / "page.html").read_text())


def squares(text: str) -> str:
    """A figure of test results. The first line names the columns, the next is the caption, and each row is a name with, for each test, how many
    of three runs passed: "Oracle baseline | 3330 3321"."""
    head, caption, *rows = text.strip().splitlines()
    cells = "".join(f'<th scope="col">{escape(name.strip())}</th>' for name in head.split("|"))
    body = ""
    for row in rows:
        name, groups = row.split("|")
        body += f'<tr><th scope="row">{escape(name.strip())}</th>'
        for title, group in zip(head.split("|"), groups.split()):
            passed = f"{sum(map(int, group)) / 3:.1f}".removesuffix(".0")
            marks = "".join(f'<i class="won{runs}"></i>' for runs in group)
            body += f'<td><small>{escape(title.strip())}</small><span class="marks" role="img" aria-label="{passed} of {len(group)} passed">{marks}</span><b>{sum(map(int, group)) / 3 / len(group):.0%}</b></td>'
        body += "</tr>"
    return f'<figure class="squares"><table><thead><tr><td></td>{cells}</tr></thead><tbody>{body}</tbody></table><figcaption>{escape(caption)}</figcaption></figure>'


def fence(self, tokens, at, options, env) -> str:
    token = tokens[at]
    return squares(token.content) if token.info == "squares" else f"<pre><code>{escape(token.content)}</code></pre>"


markdown = MarkdownIt("commonmark", {"typographer": True}).enable(["table", "smartquotes", "replacements"])
markdown.add_render_rule("fence", fence)


def minutes(html: str) -> int:
    """Reading time at 230 words a minute, counting only the prose: no link addresses, tables, figures or list of sources."""
    prose = re.sub(r"<(figure|table|pre).*?</\1>|<[^>]+>", " ", html.split('<h2 id="sources">')[0], flags=re.S)
    return max(1, round(len(prose.split()) / 230))


def read(file: Path) -> dict:
    """A post: "title:", "date:" and "summary:" lines, a blank line, then Markdown."""
    head, body = file.read_text().split("\n\n", 1)
    post = dict(line.split(": ", 1) for line in head.splitlines())
    tokens = markdown.parse(body)
    menu = contents(tokens)
    html = markdown.renderer.render(tokens, markdown.options, {}).replace("<table>", '<div class="wide"><table>').replace("</table>", "</table></div>")
    html = cited(html)
    day = date.fromisoformat(post["date"])
    figure = "".join(re.findall(r'<figure class="squares">.*?</figure>', html, re.S)[-1:])
    opening = "" if figure else re.search(r"<p>.*?</p>", html, re.S)[0]
    return {**post, "slug": file.stem, "html": html, "menu": menu, "figure": figure, "opening": opening, "minutes": minutes(html),
            "day": day, "when": f'<time datetime="{day}">{day:%B} {day.day}, {day.year}</time>'}


def write(path: Path, root: str, title: str, summary: str, body: str, tools: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(PAGE.substitute(root=root, title=escape(title), summary=escape(summary), body=body, tools=tools))


def main() -> None:
    shutil.rmtree(SITE, ignore_errors=True)
    posts = sorted((read(file) for file in (HERE / "posts").glob("*.md")), key=lambda post: post["date"], reverse=True)
    for post in posts:
        write(SITE / post["slug"] / "index.html", "../", post["title"], post["summary"], f"""<link rel="stylesheet" href="../side.css"><link rel="stylesheet" href="../contents.css"><link rel="stylesheet" href="../citations.css">
<div class="split"><article>
<header><h1>{escape(post["title"])}</h1><p class="about">{post["when"]} · {post["minutes"]} min read</p></header>
{post["html"]}</article>
<aside class="contents side" id="contents" popover aria-label="On this page">{post["menu"]}</aside></div>
<script src="../contents.js"></script>""",
              '<button class="opener" type="button" popovertarget="contents">Contents</button>')
    entries = "".join(f"""<li><p class="about">{post["when"]} · {post["minutes"]} min read</p>
<a href="{post["slug"]}/"><h2>{escape(post["title"])}</h2></a>
<div class="brief"><div><p>{escape(post["summary"])}</p>{post["opening"]}
<a class="more" href="{post["slug"]}/" aria-label="Read the post: {escape(post["title"])}">Read the post →</a>{post["figure"]}</div></div></li>""" for post in posts)
    write(SITE / "index.html", "./", "Blog · Krishna Raketla", "Krishna Raketla’s blog.", f"""<link rel="stylesheet" href="side.css"><link rel="stylesheet" href="home.css">
<div class="home split"><h1>Blog</h1><ol class="posts">{entries}</ol>
<aside class="calendar side" id="calendar" popover aria-label="Posts by date">{months(posts)}
<p hidden><button type="button">Older</button><button type="button">Newer</button></p></aside></div>
<script src="calendar.js"></script><script src="fold.js"></script>""",
          '<button class="opener" type="button" popovertarget="calendar">Calendar</button>')
    for file in (*HERE.glob("*.css"), *HERE.glob("*.js")):
        shutil.copy(file, SITE)
    shutil.copytree(HERE / "static", SITE, dirs_exist_ok=True)  # pages made elsewhere, such as the frozen leaderboard
    (SITE / ".nojekyll").touch()
    print(f"{len(posts)} post(s) in {SITE}")


if __name__ == "__main__":
    main()

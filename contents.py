"""The menu of headings beside a post."""

import re
from html import escape

from markdown_it.token import Token


def contents(tokens: list[Token]) -> str:
    """Gives each heading an id to link to, and returns the list of links."""
    links = ""
    for heading, words in zip(tokens, tokens[1:]):
        if heading.type == "heading_open":
            title = "".join(part.content for part in words.children)
            heading.attrs["id"] = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
            links += f'<li class="{heading.tag}"><a href="#{heading.attrs["id"]}">{escape(title)}</a></li>'
    return f"<p>On this page</p><ol>{links}</ol>"

"""How a post's Markdown is read."""

from html import escape

from markdown_it import MarkdownIt

from play import PLAYS
from squares import squares


def fence(self, tokens, at, options, env) -> str:
    kind, text = tokens[at].info, tokens[at].content
    if kind in PLAYS:
        return PLAYS[kind](text, markdown.renderInline)
    return squares(text) if kind == "squares" else f"<pre><code>{escape(text)}</code></pre>"


markdown = MarkdownIt("commonmark", {"typographer": True}).enable(["table", "smartquotes", "replacements"])
markdown.add_render_rule("fence", fence)

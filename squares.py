"""A figure of test results: a square for each test, filled by how many of its three runs passed."""

from html import escape


def squares(text: str) -> str:
    """The first line names the columns, the next is the caption, and each row is a name with, for each test, how many of three runs
    passed: "Oracle baseline | 3330 3321"."""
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

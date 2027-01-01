"""Numbered citations. A link in a post to one of its sources gets that source's number, and each source says where it is used."""

import re

PLACES = re.compile(r'<h[234][^>]*>(?P<title>.*?)</h[234]>|<a href="(?P<url>[^"]+)">(?P<words>.*?)</a>', re.S)
ITEM = re.compile(r"<li>(.*?)</li>", re.S)


def cited(html: str) -> str:
    text, heading, sources = html.partition('<h2 id="sources">')
    items = ITEM.findall(sources)
    urls = [re.search(r'href="([^"]+)"', item)[1] for item in items]
    uses, section = [[] for _ in urls], ""

    def number(place: re.Match) -> str:
        nonlocal section
        section = place["title"] or section
        if place["url"] not in urls:
            return place[0]
        at = urls.index(place["url"])
        claim = "" if place["words"] in items[at] else f', for “{place["words"]}”'  # a link that is only the source's name says nothing more
        uses[at].append(f'<a href="#cite-{at + 1}-{len(uses[at]) + 1}">{section}</a>{claim}')
        return f'{place[0]}<sup id="cite-{at + 1}-{len(uses[at])}"><a href="#source-{at + 1}" aria-label="Source {at + 1}">{at + 1}</a></sup>'

    text, left = PLACES.sub(number, text), iter(enumerate(uses, 1))

    def used(item: re.Match) -> str:
        at, places = next(left)
        return f'<li id="source-{at}">{item[1]}{"<small>Used in " + " and ".join(places) + "</small>" if places else ""}</li>'

    return text + heading + ITEM.sub(used, sources)

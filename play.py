"""The parts of a post a reader can play with. Each is a fence in the Markdown, and play.js brings it to life."""

from collections import defaultdict
from html import escape
from itertools import groupby
from math import comb

from squares import squares


def pairs(lines: str) -> list[list[str]]:
    return [[part.strip() for part in line.split("|", 1)] for line in lines.splitlines()]


def chat(lines: list[str], inline) -> str:
    """A chat, one line for each thing said ("I say | words"). What I say sits on the right."""
    return "".join(f'<div class="{"mine" if who.startswith("I ") else "its"}"><dt>{escape(who)}</dt><dd>{inline(words)}</dd></div>'
                   for who, words in pairs("\n".join(lines)))


def ask(text: str, inline) -> str:
    """A question, any chat it is about ("I say | words"), an empty line, then each answer to pick with what it brings up."""
    asked, answers = text.strip().split("\n\n")
    question, *lines = asked.splitlines()
    said = chat(lines, inline)
    buttons = "".join(f'<button type="button" aria-pressed="false">{escape(answer)}</button>' for answer, _ in pairs(answers))
    replies = "".join(f"<p hidden>{inline(reply)}</p>" for _, reply in pairs(answers))
    return f'<section class="play ask"><p class="question">{inline(question)}</p><dl>{said}</dl><p class="picks">{buttons}</p><div class="reply" aria-live="polite">{replies}</div></section>'


def swap(text: str, inline) -> str:
    """The button's two names, then two figures of results to change between, with an empty line before each."""
    names, before, after = text.strip().split("\n\n")
    there, back = pairs(names)[0]
    return f'<section class="swap">{squares(before)}{squares(after)}<p class="picks"><button type="button" data-back="{escape(back)}">{escape(there)}</button></p></section>'


def gap(text: str, inline) -> str:
    """A button's two names. It picks out, in the figure above, the tests the first row always passes and the second never does."""
    there, back = pairs(text.strip())[0]
    return f'<section class="gap"><button type="button" data-back="{escape(back)}">{escape(there)}</button><output></output></section>'


def search(text: str, inline) -> str:
    """The question, searches to try, what finding it brings up, then the messages to search, with * before the one that answers."""
    question, tries, found, *messages = text.strip().splitlines()
    chips = "".join(f'<button type="button">{escape(words.strip())}</button>' for words in tries.split("|"))
    pile = "".join(f"<li{' data-goal' if line.startswith('*') else ''}>{inline(line.removeprefix('*').strip())}</li>" for line in messages)
    return f"""<section class="play search"><p class="question">{inline(question)}</p><p class="picks">He typed: {chips}</p>
<input type="search" aria-label="Search my messages" placeholder="Now you try" autocomplete="off" spellcheck="false"><p class="reply" aria-live="polite"></p>
<ul>{pile}</ul><p class="found" hidden>{inline(found)}</p></section>"""


def luck(text: str, inline) -> str:
    """The share of tests a made-up agent gets right, then how many tests it can be given: "70 | 9 40 154"."""
    share, sizes = pairs(text.strip())[0]
    picks = "".join(f'<button type="button" aria-pressed="false" value="{size}">{size} tests</button>' for size in sizes.split())
    return f"""<section class="play luck" data-share="{share}"><p class="picks">{picks}</p>
<div class="plot" aria-hidden="true"><span style="left: {share}%">really {share}%</span></div><p class="axis" aria-hidden="true"><span>0%</span><span>Score (simulated)</span><span>100%</span></p>
<p class="picks"><button type="button" class="once">Run it</button><button type="button" class="many">Run it 20 times</button></p><p class="reply" aria-live="polite"></p></section>"""


def laid(lines: list[str], inline) -> str:
    """Lines told apart by how they begin: "# " a heading, "* " one of a list, "+ " and "- " what a judge must find true and false,
    and "who | words" a thing said. Any other line is plain text."""
    def kind(line: str) -> str:
        return {"# ": "heading", "* ": "list", "+ ": "checks", "- ": "checks"}.get(line[:2]) or ("said" if "|" in line else "text")

    def drawn(kind: str, lines: list[str]) -> str:
        if kind == "said":
            return f"<dl>{chat(lines, inline)}</dl>"
        if kind == "list":
            return "<ul>" + "".join(f"<li>{inline(line[2:])}</li>" for line in lines) + "</ul>"
        if kind == "checks":
            return '<ul class="checks">' + "".join(f'<li>{inline(line[2:])} <b>Pass if {"true" if line[0] == "+" else "false"}</b></li>' for line in lines) + "</ul>"
        return "".join(f"<h4>{inline(line[2:])}</h4>" if kind == "heading" else f"<p>{inline(line)}</p>" for line in lines)

    return "".join(drawn(kind, list(lines)) for kind, lines in groupby(lines, kind))


def scenes(text: str, inline) -> str:
    """Short tests, one after another. The first line is the name and what it means. A line with | is something said.
    A line starting with ? is what the judge asks. Any other line is the catch."""
    blocks = []
    for part in text.strip().split("\n\n"):
        lines = part.splitlines()
        name, meaning = (pairs(lines[0])[0] + [""])[:2]
        said, prose, asks = [], [], []
        for line in lines[1:]:
            if line.startswith("? "):
                asks.append(line[2:])
            elif "|" in line:
                said.append(line)
            else:
                prose.append(line)
        title = f"<b>{escape(name)}</b>" + (f" {inline(meaning)}" if meaning else "")
        chat_html = f"<dl>{chat(said, inline)}</dl>" if said else ""
        prose_html = "".join(f"<p>{inline(line)}</p>" for line in prose)
        asks_html = f'<ul class="checks">{"".join(f"<li>{inline(line)}</li>" for line in asks)}</ul>' if asks else ""
        blocks.append(f'<article><p class="job">{title}</p>{chat_html}{prose_html}{asks_html}</article>')
    return f'<section class="scenes">{"".join(blocks)}</section>'


def jobs(text: str, inline) -> str:
    """Things to look through one at a time, with an empty line between: a name and what it means, then the lines that show it.
    Each "# " heading starts one part, and the parts sit side by side."""
    parts = [part.splitlines() for part in text.strip().split("\n\n")]
    tabs = "".join(f'<button type="button" aria-pressed="{str(not at).lower()}">{escape(pairs(top)[0][0])}</button>' for at, (top, *_) in enumerate(parts))

    def panel(top: str, lines: list[str], hidden: bool) -> str:
        columns, current = [], None
        for line in lines:
            if line.startswith("# "):
                current = [line[2:], []]
                columns.append(current)
            elif current:
                current[1].append(line)
        shown = "".join(f'<div class="part"><h4>{inline(title)}</h4>{laid(body, inline)}</div>' for title, body in columns)
        return f'<div{" hidden" if hidden else ""}><p class="question">{inline("**{}.** {}".format(*pairs(top)[0]))}</p><div class="parts">{shown}</div></div>'

    panels = "".join(panel(top, lines, bool(at)) for at, (top, *lines) in enumerate(parts))
    return f'<section class="play jobs"><p class="picks">{tabs}</p>{panels}</section>'


def chances(tests: int, share: int) -> list[float]:
    """How often each score comes up, from 0 out of tests to all of them, when each test is passed that share of the time."""
    p = share / 100
    return [comb(tests, passed) * p**passed * (1 - p)**(tests - passed) for passed in range(tests + 1)]


def upset(tests: int, low: int, high: int) -> float:
    """How often the worse agent ties or beats the better one, when each takes the tests once."""
    worse, better = chances(tests, low), chances(tests, high)
    return sum(worse[old] * better[new] for old in range(tests + 1) for new in range(old + 1))


def spread(text: str, inline) -> str:
    """Two made-up agents and the share of tests each gets right, then how many tests they can be given: "Old Gandalf 50 | New Gandalf 70", "9 40 154".
    Each size is a pair of hills: how often each score comes up. The bars are the scores both of them often get."""
    agents, sizes = text.strip().splitlines()
    (worse, low), (better, high) = (agent.strip().rsplit(" ", 1) for agent in agents.split("|"))
    low, high = int(low), int(high)

    def hill(tests: int, share: int, other: list[float], name: str) -> str:
        own, peak, step = chances(tests, share), max(chances(tests, share)), 100 / tests
        wide = max(0.45, 62 / tests)
        bars = "".join(
            f'<i class="{"both" if prob > 0 and other[passed] >= 0.2 * max(other) else ""}" style="left: {passed * step:.3f}%; width: {wide:.3f}%; height: {100 * prob / peak:.1f}%"></i>'
            for passed, prob in enumerate(own) if prob >= 0.004 * peak)
        return f'<p class="who">{escape(name)} <span>really {share}%</span></p><div class="hill" aria-hidden="true">{bars}<b style="left: {share}%"></b></div>'

    panels = ""
    for size in sizes.split():
        tests, chance = int(size), upset(int(size), low, high)
        times = "almost never" if chance < 0.001 else f"about 1 time in {round(1 / chance)}"
        panels += (f'<div class="chance"><p class="size">{tests} tests</p>'
                   f'{hill(tests, low, chances(tests, high), worse)}{hill(tests, high, chances(tests, low), better)}'
                   f'<p class="axis" aria-hidden="true"><span>0%</span><span>100%</span></p>'
                   f'<p class="odds">The worse one ties or wins {times}.</p></div>')
    return (f'<figure class="spread"><div class="chances">{panels}</div>'
            f'<figcaption>How often each score comes up, if the two Gandalfs took the tests again and again. '
            f'The solid bars are scores both of them often get. The pale bars are scores mostly one of them gets. The tick under each hill is where that Gandalf really sits.</figcaption></figure>')


def overlap(text: str, inline) -> str:
    """Groups of tests, with a blank line between groups. The first line is a title and the fact they share ("title | fact").
    Each later line is a job, the question, and whether that square is filled: "Extract | Did the note keep the camera? | on"."""
    groups = ""
    for block in text.strip().split("\n\n"):
        head, *rows = block.splitlines()
        title, fact = (part.strip() for part in head.split("|", 1))
        items = ""
        for row in rows:
            job, question, mark = (part.strip() for part in row.split("|"))
            on = " on" if mark == "on" else ""
            items += f'<li><b>{escape(job)}</b><span>{inline(question)}</span><i{" class=\"on\"" if on else ""}></i></li>'
        source = f'<p class="fact">{inline(fact)}</p>' if fact else ""
        groups += f'<div class="group{" tied" if fact else ""}"><p class="label">{escape(title)}</p>{source}<ul>{items}</ul></div>'
    return (f'<figure class="overlap">{groups}'
            f'<figcaption>Each square is a test. A filled square passed. Tests under one fact pass and fail together. '
            f'Tests from different points in the chats can go either way.</figcaption></figure>')


def rise(text: str, inline) -> str:
    """Benchmarks and how many tests each has, then the point rise to show: "MoriaBench 154", "MemBench 23166", "20".
    The same newly passing tests are filled on both. The score moves by a different amount on each."""
    *sets, points = text.strip().splitlines()
    points = int(points)
    parsed = [(name, int(tests)) for name, tests in (line.rsplit(" ", 1) for line in sets)]
    small = min(tests for _, tests in parsed)
    need = next(k for k in range(small + 1) if k * 100 >= points * small)
    panels = ""
    for name, tests in parsed:
        gain = need * 100 / tests
        moved = f"{gain:.0f}" if gain >= 1 else f"{gain:.1f}"
        unit = "questions" if tests > 400 else "tests"
        shown = need if tests > 400 else tests
        marks = "".join('<i class="up"></i>' if i < need else "<i></i>" for i in range(shown))
        panels += (f'<div class="set"><p class="name">{escape(name)} <span>{tests:,} {unit}</span></p>'
                   f'<p class="jump">{need:,} {unit} start passing. The score rises by {moved} points.</p>'
                   f'<div class="marks" role="img" aria-label="{need:,} of {tests:,} {unit}, score rises by {moved} points">{marks}</div></div>')
    small_name, large_name = parsed[0][0], parsed[-1][0]
    large = parsed[-1][1]
    return (f'<figure class="rise"><p class="summary">The same {need} tests start passing</p><div class="sets">{panels}</div>'
            f'<figcaption>Each filled square is one of those {need}. On {escape(small_name)} the empty squares are the other tests. '
            f'On {escape(large_name)} the same {need} are shown on their own, out of {large:,}. '
            f'The score rises by {points} points on the small set, and by a tenth of a point on the large set.</figcaption></figure>')


def sources(text: str, inline) -> str:
    """Four jobs. Each job is a name, then a tuning line and a held-out line: "tune | extract-03:1 | extract-04:2,3".
    The numbers are messages, shared across the two sets of that job. A test is a node. A message is a child."""
    lines = text.strip().splitlines()
    jobs = []
    for at in range(0, len(lines), 3):
        sets = []
        for line in lines[at + 1:at + 3]:
            split, rest = line.split("|", 1)
            tests = []
            for part in rest.split("|"):
                name, marks = part.strip().split(":")
                tests.append((name, [int(n) for n in marks.split(",") if n]))
            sets.append((split.strip(), tests))
        jobs.append((lines[at].strip(), sets))

    test_w, test_h, msg_r, row, gap, pad = 82, 20, 4.5, 24, 34, 8

    def groups(tests: list) -> list:
        parent = {}

        def find(item):
            parent.setdefault(item, item)
            while parent[item] != item:
                parent[item] = parent[parent[item]]
                item = parent[item]
            return item

        def union(left, right):
            a, b = find(left), find(right)
            if a != b:
                parent[b] = a

        for name, points in tests:
            find(("t", name))
            for point in points:
                union(("t", name), ("m", point))
        bunches = defaultdict(list)
        for test in tests:
            bunches[find(("t", test[0]))].append(test)
        return sorted(bunches.values(), key=lambda bunch: (-len(bunch), bunch[0][0]))

    def spread(targets: list, lo: float, hi: float, step: float) -> list:
        if not targets:
            return []
        ys = list(targets)
        for i in range(1, len(ys)):
            ys[i] = max(ys[i], ys[i - 1] + step)
        if ys[-1] > hi:
            ys = [y - (ys[-1] - hi) for y in ys]
        for i in range(len(ys) - 2, -1, -1):
            ys[i] = min(ys[i], ys[i + 1] - step)
        if ys[0] < lo:
            ys = [y + (lo - ys[0]) for y in ys]
        return ys

    def walk(tests: list) -> list[str]:
        points = {name: set(marks) for name, marks in tests}
        near = {name: set() for name in points}
        for left, right in ((a, b) for a in points for b in points if a < b):
            if points[left] & points[right]:
                near[left].add(right)
                near[right].add(left)
        start = min(near, key=lambda name: (len(near[name]), name))
        order, unused = [start], set(near) - {start}
        while unused:
            linked = [name for name in unused if name in near[order[-1]]]
            if not linked:
                linked = [name for name in unused if near[name] & set(order)] or list(unused)
            nxt = min(linked, key=lambda name: (len(near[name] - set(order)), name))
            order.append(nxt)
            unused.remove(nxt)
        return order

    def alone(name: str, points: list) -> str:
        width = pad * 2 + test_w + (22 + max(1, len(points)) * 12 if points else 4)
        height = pad * 2 + test_h
        y = height / 2
        bits = [f'<svg class="alone" viewBox="0 0 {width:.1f} {height:.1f}" width="{width:.1f}" height="{height:.1f}" aria-hidden="true">']
        if points:
            start = pad + test_w + 20
            for i in range(len(points)):
                cx = start + i * 12
                bits.append(f'<path class="edge" d="M{pad + test_w:.1f} {y:.1f} H{cx - msg_r:.1f}"/>')
                bits.append(f'<circle class="msg" cx="{cx:.1f}" cy="{y:.1f}" r="{msg_r}"/>')
        bits.append(f'<g class="test"><rect x="{pad}" y="{y - test_h / 2:.1f}" width="{test_w}" height="{test_h}" rx="4"/>'
                    f'<text x="{pad + test_w / 2:.1f}" y="{y + 3.6:.1f}">{escape(name)}</text></g></svg>')
        return "".join(bits)

    def cluster(tests: list) -> str:
        by_name = dict(tests)
        order = walk(tests)
        degree = defaultdict(int)
        for _, points in tests:
            for point in points:
                degree[point] += 1
        owners = defaultdict(list)
        for i, name in enumerate(order):
            for point in by_name[name]:
                owners[point].append(i)
        messages = sorted(owners, key=lambda point: (sum(owners[point]) / len(owners[point]), -len(owners[point]), point))
        height = pad * 2 + max(len(order), len(messages)) * row
        width = pad * 2 + test_w + gap + msg_r * 2 + 4
        test_y = {name: pad + i * row + (height - pad * 2 - len(order) * row) / 2 + row / 2 for i, name in enumerate(order)}
        targets = [sum(test_y[order[i]] for i in owners[point]) / len(owners[point]) for point in messages]
        msg_y = dict(zip(messages, spread(targets, pad + msg_r, height - pad - msg_r, row - 4)))
        msg_x = pad + test_w + gap
        bits = [f'<svg class="tied" viewBox="0 0 {width:.1f} {height:.1f}" width="{width:.1f}" height="{height:.1f}" aria-hidden="true">']
        for name in order:
            for point in by_name[name]:
                shared = " shared" if degree[point] > 1 else ""
                bits.append(f'<path class="edge{shared}" d="M{pad + test_w:.1f} {test_y[name]:.1f} '
                            f'C{pad + test_w + gap / 2:.1f} {test_y[name]:.1f} {msg_x - gap / 2:.1f} {msg_y[point]:.1f} '
                            f'{msg_x:.1f} {msg_y[point]:.1f}"/>')
        for point in messages:
            shared = " shared" if degree[point] > 1 else ""
            bits.append(f'<circle class="msg{shared}" cx="{msg_x + msg_r:.1f}" cy="{msg_y[point]:.1f}" r="{msg_r}"/>')
        for name in order:
            y = test_y[name]
            bits.append(f'<g class="test"><rect x="{pad}" y="{y - test_h / 2:.1f}" width="{test_w}" height="{test_h}" rx="4"/>'
                        f'<text x="{pad + test_w / 2:.1f}" y="{y + 3.6:.1f}">{escape(name)}</text></g>')
        return "".join(bits) + "</svg>"

    tune_tests = [test for _, sets in jobs for split, tests in sets if split == "tune" for test in tests]
    held_tests = [test for _, sets in jobs for split, tests in sets if split == "held" for test in tests]
    shared_across = 0
    panels = ""
    for name, sets in jobs:
        by_split = dict(sets)
        # Message ids restart in each job, so count shared messages job by job.
        shared_across += len({point for _, points in by_split["tune"] for point in points}
                             & {point for _, points in by_split["held"] for point in points})
        blocks = ""
        for split, tests in sets:
            count = defaultdict(int)
            for _, points in tests:
                for point in points:
                    count[point] += 1
            shared_tests = sum(1 for _, points in tests if any(count[point] > 1 for point in points))
            bunches = groups(tests)
            tied = [bunch for bunch in bunches if len(bunch) > 1]
            alone_tests = [bunch[0] for bunch in bunches if len(bunch) == 1]
            examples = alone_tests[:3 if not tied else 2]
            pieces = [cluster(bunch) for bunch in tied] + [alone(*test) for test in examples]
            # Extract has no overlap, so its few graphs stay open. The other jobs start with two.
            open_n = len(pieces) if name == "extract" else min(2, len(pieces))
            graphs, hidden = "".join(pieces[:open_n]), pieces[open_n:]
            rest = len(alone_tests) - len(examples)
            never = sum(1 for _, points in alone_tests[len(examples):] if not points)
            note = ""
            if rest:
                note = f'<p class="rest">The other {rest} tests each rest on their own messages.'
                if never:
                    note += f' {never} of them ask about something I never said.'
                note += "</p>"
            elif not tied:
                note = f'<p class="rest">All {len(tests)} tests rest on their own messages.</p>'
            label = "Tuning" if split == "tune" else "Held out"
            share = "none share a message" if shared_tests == 0 else f"{shared_tests} share a message"
            more = ""
            if hidden:
                word = "graph" if len(hidden) == 1 else "graphs"
                more = (f'<details class="more"><summary>The other {len(hidden)} {word}</summary>'
                        f'<div class="forest">{"".join(hidden)}</div></details>')
            blocks += (f'<div><p class="set">{label} · {len(tests)} tests · {share}</p>'
                       f'<div class="forest" role="img" aria-label="{label} {name}: {shared_tests} of {len(tests)} tests share a message">{graphs}</div>'
                       f'{more}{note}</div>')
        panels += f'<div class="job"><p class="name">{escape(name.title())}</p><div class="pair">{blocks}</div></div>'

    summary = (f"Tuning: {len(tune_tests)} tests. Held out: {len(held_tests)} tests. "
               f"Messages used by both sets: {shared_across}.")
    legend = ('<p class="legend"><span><i class="pill"></i> test</span>'
              '<span><i class="dot"></i> message</span>'
              '<span><i class="dot shared"></i> message two tests share</span></p>')
    tabs = "".join(f'<button type="button" aria-pressed="{str(not at).lower()}">{escape(name.title())}</button>'
                   for at, (name, _) in enumerate(jobs))
    first, *later = panels.split('<div class="job">')[1:]
    shown = f'<div class="job">{first}' + "".join(f'<div class="job" hidden>{part}' for part in later)
    return f'<figure class="sources"><p class="summary">{summary}</p>{legend}<p class="picks">{tabs}</p>{shown}</figure>'


def phones(text: str, inline) -> str:
    """Phone screenshots, one "path | alt" line each. Three sit in a row. One sits beside its caption."""
    shots = pairs(text)
    images = "".join(f'<img src="{escape(src)}" alt="{escape(alt)}">' for src, alt in shots)
    if len(shots) == 1:
        return f'<figure class="phones miss">{images}<figcaption>{inline(shots[0][1])}</figcaption></figure>'
    return f'<figure class="phones">{images}</figure>'


PLAYS = {"ask": ask, "swap": swap, "gap": gap, "search": search, "luck": luck, "jobs": jobs, "scenes": scenes, "spread": spread, "rise": rise, "overlap": overlap, "sources": sources, "phones": phones}

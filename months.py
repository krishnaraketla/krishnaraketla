"""The calendar beside the posts: one table for each month that has a post, newest first. A day with posts opens a card about them."""

from calendar import Calendar
from datetime import date
from html import escape
from itertools import groupby

WEEK = [("Sun", "S"), ("Mon", "M"), ("Tue", "T"), ("Wed", "W"), ("Thu", "T"), ("Fri", "F"), ("Sat", "S")]


def months(posts: list[dict]) -> str:
    days = {day: list(group) for day, group in groupby(posts, lambda post: post["day"])}
    return "".join(month(first, days) for first in dict.fromkeys(day.replace(day=1) for day in days))


def month(first: date, days: dict[date, list[dict]]) -> str:
    head = "".join(f'<th scope="col" abbr="{name}">{letter}</th>' for name, letter in WEEK)
    weeks = "".join(f"<tr>{''.join(cell(first, day, days) for day in week)}</tr>"
                    for week in Calendar(firstweekday=6).monthdayscalendar(first.year, first.month))
    return f"<table><caption>{first:%B %Y}</caption><thead><tr>{head}</tr></thead><tbody>{weeks}</tbody></table>"


def cell(first: date, number: int, days: dict[date, list[dict]]) -> str:
    day = number and first.replace(day=number)
    if day not in days:
        return f"<td>{number or ''}</td>"
    briefs = "".join(f"""<h3>{escape(post["title"])}</h3><p>{escape(post["summary"])}</p>
<a href="{post["slug"]}/" aria-label="Read {escape(post["title"])}">Read the post</a>""" for post in days[day])
    return f"""<td><button type="button" popovertarget="day-{day}" aria-label="{day:%B} {number}, show posts">{number}</button>
<div class="card" id="day-{day}" popover><p class="about">{day:%B} {number}, {day.year}</p>{briefs}</div></td>"""

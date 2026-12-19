#!/usr/bin/env python3
"""Render self-contained SVGs from public GitHub data. No third-party dependencies."""
from __future__ import annotations

from datetime import datetime, timezone
from html import escape
import argparse
import json
import math
import os
from pathlib import Path
import random
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
USER = "Shivam-processing"
JOKES = [
    "My debugging strategy: stare at it until it feels guilty.",
    "Fixed a bug. Unlocked three new ones.",
    "It works on my machine. That's a start.",
    "The cake is a lie. The CI failure is not.",
    "One small change, one surprisingly large diff.",
    "I wrote tests. The tests wrote a plot twist.",
    "Coffee in, stack traces out.",
    "A clean build is my favorite plot twist.",
    "The cat reviewed my code. It requested more naps.",
    "Deleted one line. The build has opinions.",
    "Today's forecast: scattered segmentation faults.",
    "Refactoring: making tomorrow's debugging slightly less dramatic.",
]

def svg_start(width: int, height: int) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
    <defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#10152f"/><stop offset="1" stop-color="#07506a"/></linearGradient></defs>
    <rect x="1" y="1" width="{width-2}" height="{height-2}" rx="16" fill="url(#bg)" stroke="#2a6583" stroke-width="1.5"/>
    '''

def txt(x: float, y: float, value: object, size: int=16, color: str="#e6f1ff", weight: int=400, anchor: str="start") -> str:
    return f'<text x="{x}" y="{y}" fill="{color}" font-family="Arial,Helvetica,sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>'

def write(name: str, body: str) -> None:
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / name).write_text(body + "</svg>\n", encoding="utf-8")

def stats_card(cards: list[tuple[str, int]], title: str, note: str) -> None:
    s = svg_start(960, 180) + txt(28, 34, title, 20, weight=700)
    for i, (label, number) in enumerate(cards):
        left = 28+i*304
        s += f'<rect x="{left}" y="51" width="290" height="89" rx="11" fill="#0c253a" stroke="#30748a"/>'
        s += txt(left+16, 82, label, 15, "#9fcee1")
        s += txt(left+16, 119, number, 32, "#e6f8ff", 700)
    s += txt(28, 161, note, 12, "#a7c9db")
    write("stats.svg", s)

def mood_card(day: datetime) -> None:
    rng = random.Random(day.date().isoformat() + USER)
    joke = rng.choice(JOKES)
    s = svg_start(960, 135)
    s += '<g transform="translate(22 16) scale(4)">'
    # Original low-resolution peach pixel cat, with subtle depth.
    pixels = [
        ("#985c50", [(4,3),(9,3),(3,4),(10,4),(3,5),(10,5),(2,6),(11,6),(2,7),(11,7),(2,8),(11,8),(3,9),(10,9),(4,10),(5,10),(6,10),(7,10),(8,10),(9,10)]),
        ("#ffb781", [(4,4),(5,5),(8,5),(9,4),*[(x,y) for x in range(3,11) for y in range(6,9)],*[(x,9) for x in range(4,10)]]),
        ("#ffd8ad", [(5,8),(6,8),(7,8),(8,8),(5,9),(6,9),(7,9),(8,9)]),
        ("#ed886e", [(4,5),(9,5),(6,8),(7,8)]),
        ("#dc875f", [(5,11),(6,11),(7,11),(8,11),(4,12),(5,12),(6,12),(7,12),(8,12),(9,12),(4,13),(5,13),(6,13),(7,13),(8,13),(9,13),(10,12),(11,12),(12,11),(12,10)]),
        ("#ffd8ad", [(5,13),(8,13),(12,10)]),
    ]
    for color, coords in pixels:
        for x,y in coords:
            s += f'<rect x="{x*1.65}" y="{y*1.65}" width="1.65" height="1.65" fill="{color}"/>'
    for x in (4,9):
        s += f'<rect x="{x*1.65}" y="11.55" width="1.65" height="1.65" fill="#22263d"><animate attributeName="height" values="1.65;1.65;0.25;1.65;1.65" keyTimes="0;0.85;0.88;0.92;1" dur="6s" repeatCount="indefinite"/></rect>'
    s += '</g>'
    s += txt(142, 37, "PIXEL CAT  /  DAILY MOOD", 13, "#77d9f5", 700)
    s += txt(142, 76, joke, 20, "#f0f7ff", 600)
    s += txt(142, 107, day.strftime("%d %b %Y") + "  ·  A small dose of developer humor", 13, "#a4ccdf")
    write("mood.svg", s)

def empty_activity() -> None:
    s = svg_start(960, 100) + txt(28, 34, "3D contribution field", 20, weight=700)
    s += txt(28, 67, "Waiting for the first successful GitHub contribution-calendar refresh.", 15, "#afd5e6")
    write("activity.svg", s)

def graph_card(weeks: list[dict], total: int) -> None:
    s = svg_start(960, 230) + txt(28, 34, "3D contribution field", 20, weight=700)
    s += txt(932,34,f"{total:,} contributions in calendar",14,"#b5eaf5",600,"end")
    # Each bar's height is log-scaled, so zero activity stays visibly zero.
    # Fixed 53-week footprint; bottom rows are drawn last to preserve occlusion.
    cells = []
    for w, week in enumerate(weeks[:54]):
        for day in week["contributionDays"][:7]:
            dt = datetime.strptime(day["date"], "%Y-%m-%d")
            d = (dt.weekday()+1)%7
            cells.append((w,d,int(day["contributionCount"]),day["date"]))
    for w,d,count,date in sorted(cells,key=lambda c:(c[1],c[0])):
        x = 34+w*15+d*6
        y = 132+d*10
        h = min(59,round(9*math.log2(count+1))) if count else 0
        top = "#42b2c6" if count else "#244b5a"
        front = "#197689" if count else "#193742"
        right = "#145365" if count else "#122c36"
        s += f'<g><title>{escape(date)}: {count} contributions</title>'
        s += f'<path d="M{x} {y-h} l9 -4 l8 4 -9 4 z" fill="{top}"/>'
        if h:
            s += f'<path d="M{x} {y-h} l8 4 v{h} l-8 -4 z" fill="{front}"/>'
            s += f'<path d="M{x+8} {y-h+4} l9 -4 v{h} l-9 4 z" fill="{right}"/>'
        s += '</g>'
    s += txt(28,215,"One tile per day • taller bars = more contributions (log-scaled) • GitHub contribution calendar",12,"#a7c9db")
    write("activity.svg",s)

def request(endpoint: str, token: str, payload: dict|None=None) -> dict:
    # Only official GitHub API. Never send the token to another service.
    url = "https://api.github.com/" + endpoint.lstrip("/")
    headers = {"Accept": "application/vnd.github+json", "Authorization": "Bearer "+token, "User-Agent": "profile-pixel-cat", "X-GitHub-Api-Version": "2022-11-28"}
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    if data is not None: headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, headers=headers, data=data)
    with urllib.request.urlopen(req, timeout=25) as res:
        return json.load(res)

def search_count(token: str, qualifier: str) -> int:
    q = f"author:{USER} is:pr is:public {qualifier}".strip()
    result = request("search/issues?" + urllib.parse.urlencode({"q":q,"per_page":1}),token)
    if result.get("incomplete_results") or not isinstance(result.get("total_count"),int):
        raise ValueError("Incomplete GitHub search count")
    return result["total_count"]

def update_stats(token: str, now: datetime) -> bool:
    try:
        cards = [("Public PRs", search_count(token,"")),("Merged PRs",search_count(token,"is:merged")),("Open PRs",search_count(token,"is:open"))]
        if cards[1][1]+cards[2][1] > cards[0][1]:
            raise ValueError("Search results changed while fetching counts")
        stats_card(cards,"GitHub activity",f"Source: GitHub public PR search • Updated {now:%d %b %Y UTC}")
        return True
    except (OSError, ValueError, KeyError, TypeError):
        print("Public PR statistics unavailable; retaining previous valid card.")
        return False

def update_activity(token: str) -> bool:
    try:
        payload = {"query":"""query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}""","variables":{"login":USER}}
        result = request("graphql",token,payload)
        if result.get("errors"): raise ValueError("Calendar query unsuccessful")
        calendar = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        graph_card(calendar["weeks"],int(calendar["totalContributions"]))
        return True
    except (OSError,ValueError,KeyError,TypeError):
        print("Contribution calendar unavailable; retaining previous calendar or placeholder.")
        return False

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--initial",action="store_true",help="Create the checked snapshot and placeholder, without network calls")
    args = ap.parse_args()
    now = datetime.now(timezone.utc)
    if args.initial:
        stats_card([("Inspected PRs",12),("Merged",3),("Open",7)],"Verified pull request snapshot","12 PRs inspected via GitHub • 19 Dec 2026 • Not an account-wide total")
        empty_activity()
    else:
        token = os.environ.get("GH_TOKEN","")
        if token:
            update_stats(token,now)
            update_activity(token)
        else:
            print("No workflow token; only updating the daily mood.")
        if not (ASSETS/"activity.svg").exists(): empty_activity()
    mood_card(now)

if __name__=="__main__":
    main()

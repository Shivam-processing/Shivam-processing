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
    <defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#101127"/><stop offset=".55" stop-color="#222b51"/><stop offset="1" stop-color="#16465c"/></linearGradient><pattern id="dots" width="20" height="20" patternUnits="userSpaceOnUse"><rect width="1.2" height="1.2" fill="#94b5e0" opacity=".14"/></pattern></defs>
    <rect x="1" y="1" width="{width-2}" height="{height-2}" rx="16" fill="url(#bg)" stroke="#537c9b" stroke-width="1.5"/>
    <rect x="8" y="8" width="{width-16}" height="{height-16}" rx="11" fill="url(#dots)"/>
    '''

def txt(x: float, y: float, value: object, size: int=16, color: str="#e6f1ff", weight: int=400, anchor: str="start") -> str:
    return f'<text x="{x}" y="{y}" fill="{color}" font-family="Arial,Helvetica,sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>'

def write(name: str, body: str) -> None:
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / name).write_text(body + "</svg>\n", encoding="utf-8")

def block(x: float,y: float,w: float,h: float,top: str,front: str,side: str) -> str:
    """An original isometric voxel with top, left and right shading."""
    return f'<path d="M{x} {y} l{w} {-w/2} {w} {w/2} {-w} {w/2} z" fill="{top}"/><path d="M{x} {y} l{w} {w/2} v{h} l{-w} {-w/2} z" fill="{front}"/><path d="M{x+w} {y+w/2} l{w} {-w/2} v{h} l{-w} {w/2} z" fill="{side}"/>'

def stats_card(cards: list[tuple[str, int]], title: str, note: str) -> None:
    s = svg_start(960, 214) + txt(24, 30, title, 19, weight=700)
    s += txt(936,30,"PUBLIC PULL REQUESTS",11,"#a6b6cf",600,"end")
    palettes=[("#6be4e2","#267b99","#184c76"),("#b2f2c6","#318f77","#155a54"),("#c7acff","#7054af","#3a3678")]
    for i,(label,number) in enumerate(cards):
        x=24+i*307; top,front,side=palettes[i]
        s += f'<rect x="{x}" y="46" width="298" height="116" rx="10" fill="#111b32" stroke="{front}" stroke-width="1.1"/>'
        s += f'<rect x="{x+12}" y="60" width="3" height="12" rx="1" fill="{top}"/>'
        s += txt(x+23,71,label.upper(),13,"#b4c8dc",600)
        s += txt(x+22,119,f"{number:,}",38,"#f0f8fc",700)
        if i==1 and cards[0][1]:
            s += txt(x+23,144,"Merged into base branch",12,top,600)
        elif i==2:
            s += txt(x+23,144,"Awaiting resolution",12,top,600)
        else:
            s += txt(x+23,144,"Across public repositories",12,top,600)
        # Different voxel shapes echo the three game stations.
        s += block(x+222,115,22,15,front,side,"#121d35")
        s += block(x+227,95,17,25,top,front,side)
        if i==1:
            s += f'<path d="M{x+235} 93l7 7 15 -17" fill="none" stroke="#e1fff0" stroke-width="4" stroke-linecap="square"/>'
        elif i==2:
            s += f'<rect x="{x+239}" y="72" width="8" height="8" fill="{top}"/>'
    s += txt(24,185,note,12,"#b4c8dc")
    s += txt(936,185,"Counts update daily",12,"#8dded7",600,"end")
    write("stats.svg",s)

def mood_card(day: datetime) -> None:
    rng = random.Random(day.date().isoformat() + USER)
    joke = rng.choice(JOKES)
    moods=[("DEBUG MODE","#8ce4ec"),("BUILD MODE","#a9eec8"),("COFFEE MODE","#ffc17a"),("REVIEW MODE","#c1a9ff")]
    mood,accent=rng.choice(moods)
    s=svg_start(960,146)+f'<rect x="19" y="19" width="108" height="108" rx="12" fill="#111b32" stroke="{accent}" opacity=".94"/>'
    # Original voxel companion portrait. The daily mood picks a color and expression.
    s += block(31,99,42,9,"#466b95","#25395e","#182540")
    s += block(52,80,21,18,"#ffbf76","#ca7549","#925238")
    s += block(48,45,25,33,"#ffcc8b","#ed9760","#b76649")
    s += block(48,29,7,12,"#f9b56f","#df885d","#9e5443")+block(73,29,7,12,"#f9b56f","#e88f5d","#9e5443")
    # Front face of cat, eyes and cream muzzle rendered as crisp pixel shapes.
    s += '<path d="M48 57l25 12v19L48 76z" fill="#ffe0a8"/><path d="M53 57l5 2v6l-5 -2zm11 5l5 2v6l-5 -2z" fill="#17213b"/><path d="M59 69l5 2v3l-5 -2z" fill="#c66c70"/>'
    s += txt(150,36,"cat.log  /  "+mood,13,accent,700)
    s += txt(150,79,joke,20,"#f1f7ff",600)
    s += txt(150,112,day.strftime("%d %b %Y")+"  ·  New mode and developer joke every day",13,"#a4ccdf")
    write("mood.svg",s)

def empty_activity() -> None:
    s=svg_start(960,100)+txt(24,34,"Contribution world",20,weight=700)
    s+=txt(24,67,"Waiting for the first successful GitHub contribution-calendar refresh.",15,"#afd5e6")
    write("activity.svg",s)

def graph_card(weeks: list[dict], total: int) -> None:
    s=svg_start(960,248)+txt(24,31,"Contribution world",19,weight=700)
    s+=txt(936,31,f"{total:,} contributions in calendar",15,"#abf0df",700,"end")
    s+=txt(24,53,"A voxel map of the GitHub contribution calendar",12,"#b4c8dc")
    cells=[]; last_month=None
    for w,week in enumerate(weeks[:54]):
        for day in week["contributionDays"][:7]:
            dt=datetime.strptime(day["date"],"%Y-%m-%d");d=(dt.weekday()+1)%7
            cells.append((w,d,int(day["contributionCount"]),day["date"]))
        if week["contributionDays"]:
            dt=datetime.strptime(week["contributionDays"][0]["date"],"%Y-%m-%d")
            if dt.month!=last_month:
                if w<52: s+=txt(27+w*16,77,dt.strftime("%b"),10,"#a6b6cf")
                last_month=dt.month
    for w,d,count,date in sorted(cells,key=lambda c:(c[1],c[0])):
        x=28+w*16+d*5.0;y=148+d*10
        h=min(59,round(9*math.log2(count+1))) if count else 0
        colors=("#3d4c76","#242d4a","#1d2643") if not count else (("#a88cfa","#6750b2","#3b386e") if count<3 else ("#7ee3e3","#2e91b4","#1d5c85") if count<7 else ("#aff8cd","#4dbaa0","#23785d"))
        s+=f'<g><title>{escape(date)}: {count} contributions</title>'+block(x,y-h,7.6,h+1,*colors)+'</g>'
    s+=txt(24,230,"One tile per day • height is log-scaled",12,"#b4c8dc")
    for i,(col,label) in enumerate([("#3d4c76","0"),("#a88cfa","1–2"),("#7ee3e3","3–6"),("#aff8cd","7+")]):
        x=665+i*69;s+=f'<rect x="{x}" y="220" width="11" height="11" rx="2" fill="{col}"/>'+txt(x+16,230,label,12,"#cbd8ee")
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

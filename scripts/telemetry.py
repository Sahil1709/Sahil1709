#!/usr/bin/env python3
"""Render assets/telemetry.svg from live GitHub data.

    GITHUB_TOKEN=... python scripts/telemetry.py

Runs daily in .github/workflows/telemetry.yml. Locally:
    GITHUB_TOKEN=$(gh auth token) python scripts/telemetry.py
Uses only the standard library. On any API error it exits non-zero and leaves
the existing SVG untouched.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import sys
import urllib.request

from svgkit import (
    BG,
    CYAN,
    DIM,
    FAINT,
    INK,
    LIME,
    LINE,
    MAGENTA,
    PANEL,
    SOFT,
    VIOLET,
    brackets,
    document,
    esc,
    mono_width,
    n,
    panel,
    write,
)

LOGIN = os.environ.get("GH_LOGIN", "Sahil1709")
SKIP_LANGUAGES = {"Jupyter Notebook", "HTML"}  # notebook outputs and generated HTML swamp real code

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } }
      }
    }
    allRepos: repositories(ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount }
  }
}
"""


def fetch(token: str) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-readme-telemetry"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if payload.get("errors"):
        raise RuntimeError(payload["errors"])
    return payload["data"]["user"]


def streaks(days: list[tuple[str, int]], today: str) -> tuple[int, int]:
    days = [d for d in days if d[0] <= today]
    longest = run = 0
    for _, c in days:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current = 0
    rev = list(reversed(days))
    if rev and rev[0][1] == 0:  # today not counted yet: the streak can still be alive
        rev = rev[1:]
    for _, c in rev:
        if not c:
            break
        current += 1
    return current, longest


def smooth(points: list[tuple[float, float]], floor: float) -> str:
    d = f"M{n(points[0][0])},{n(points[0][1])}"
    for i in range(len(points) - 1):
        p0 = points[i - 1] if i else points[i]
        p1, p2 = points[i], points[i + 1]
        p3 = points[i + 2] if i + 2 < len(points) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, min(floor, p1[1] + (p2[1] - p0[1]) / 6))
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, min(floor, p2[1] - (p3[1] - p1[1]) / 6))
        d += f" C{n(c1[0])},{n(c1[1])} {n(c2[0])},{n(c2[1])} {n(p2[0])},{n(p2[1])}"
    return d


def render(user: dict, now: dt.datetime) -> str:
    W, H = 1200, 400
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    today = now.date().isoformat()
    current, longest = streaks(days, today)
    weeks = [(w["contributionDays"][0]["date"], sum(d["contributionCount"] for d in w["contributionDays"]))
             for w in cal["weeks"]]

    repos = user["repositories"]["nodes"]
    stars = sum(r["stargazerCount"] for r in repos)
    lang_bytes: dict[str, list] = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            name = e["node"]["name"]
            if name in SKIP_LANGUAGES:
                continue
            entry = lang_bytes.setdefault(name, [0, e["node"]["color"] or DIM])
            entry[0] += e["size"]
    total_bytes = sum(v[0] for v in lang_bytes.values()) or 1
    top = sorted(lang_bytes.items(), key=lambda kv: -kv[1][0])[:7]

    style = """
.draw{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 3.2s cubic-bezier(.3,0,.2,1) .2s forwards}
@keyframes draw{to{stroke-dashoffset:0}}
.fade{opacity:0;animation:fade 1.2s ease-out 1.6s forwards}
@keyframes fade{to{opacity:1}}
.grow{transform-box:fill-box;transform-origin:left;transform:scaleX(0);animation:grow 1.4s cubic-bezier(.3,0,.2,1) forwards}
@keyframes grow{to{transform:scaleX(1)}}
.live{animation:live 1.6s ease-in-out infinite}
@keyframes live{0%,100%{opacity:1}50%{opacity:.2}}
"""
    defs = f"""
<linearGradient id="area" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="{CYAN}" stop-opacity=".35"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>
</linearGradient>
<linearGradient id="stroke" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="{VIOLET}"/><stop offset=".5" stop-color="{CYAN}"/><stop offset="1" stop-color="{MAGENTA}"/>
</linearGradient>
<linearGradient id="big" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{MAGENTA}"/>
</linearGradient>
<clipPath id="langbar"><rect x="30" y="318" width="{W - 60}" height="10" rx="5"/></clipPath>
"""
    b = [panel(W, H), f'<rect width="{W}" height="{H}" rx="18" fill="url(#scanlines)"/>']

    # ── left: headline number and four tiles
    b.append(f'<text x="30" y="52" font-size="12" fill="{DIM}" letter-spacing="2">CONTRIBUTIONS · LAST 365 DAYS</text>')
    b.append(f'<text class="sans b" x="28" y="112" font-size="58" fill="url(#big)">{cal["totalContributions"]:,}</text>')
    tiles = [
        ("CURRENT STREAK", f"{current} day{'s' if current != 1 else ''}", LIME),
        ("LONGEST STREAK", f"{longest} days", CYAN),
        ("PUBLIC REPOS", f"{user['allRepos']['totalCount']}", VIOLET),
        ("STARS EARNED", f"★ {stars}", MAGENTA),
    ]
    for k, (label, value, col) in enumerate(tiles):
        tx, ty = 30 + (k % 2) * 205, 136 + (k // 2) * 76
        b.append(
            f'<rect x="{tx}" y="{ty}" width="190" height="64" rx="10" fill="{PANEL}" stroke="{LINE}"/>'
            f'<rect x="{tx}" y="{ty + 14}" width="3" height="36" rx="1.5" fill="{col}"/>'
            f'<text x="{tx + 16}" y="{ty + 24}" font-size="10.5" fill="{DIM}" letter-spacing="1.5">{label}</text>'
            f'<text class="b" x="{tx + 16}" y="{ty + 50}" font-size="22" fill="{INK}">{esc(value)}</text>'
        )

    # ── right: weekly pulse
    x0, x1, top_y, base = 470, W - 36, 84, 268
    b.append(
        f'<text x="{x0}" y="52" font-size="12" letter-spacing="2"><tspan fill="{DIM}">PULSE // WEEKLY CONTRIBUTIONS</tspan>'
        f'<tspan fill="{FAINT}">  ·  52 weeks</tspan></text>'
    )
    peak = max((c for _, c in weeks), default=0) or 1
    for q in (0.25, 0.5, 0.75, 1.0):
        y = base - (base - top_y) * q
        b.append(f'<line x1="{x0}" y1="{n(y)}" x2="{x1}" y2="{n(y)}" stroke="{LINE}" stroke-dasharray="2 6"/>')
    b.append(f'<line x1="{x0}" y1="{base}" x2="{x1}" y2="{base}" stroke="{FAINT}"/>')
    step = (x1 - x0) / max(len(weeks) - 1, 1)
    pts = [(x0 + i * step, base - (base - top_y) * c / peak) for i, (_, c) in enumerate(weeks)]
    line = smooth(pts, base)
    b.append(f'<path class="fade" d="{line} L{n(pts[-1][0])},{base} L{n(pts[0][0])},{base} Z" fill="url(#area)"/>')
    b.append(f'<path d="{line}" fill="none" stroke="{CYAN}" stroke-width="6" stroke-opacity=".25" filter="url(#bloom)"/>')
    b.append(
        f'<path id="pulse" class="draw" d="{line}" pathLength="1" fill="none" stroke="url(#stroke)" '
        f'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    b.append(
        f'<circle r="5" fill="{INK}" filter="url(#glow)"><animateMotion dur="7s" repeatCount="indefinite" '
        f'begin="3.4s"><mpath href="#pulse"/></animateMotion></circle>'
    )
    i_peak = max(range(len(weeks)), key=lambda i: weeks[i][1]) if weeks else 0
    if weeks:
        px, py = pts[i_peak]
        anchor = "end" if px > x1 - 120 else "start"
        dx = -10 if anchor == "end" else 10
        b.append(
            f'<g class="fade"><circle cx="{n(px)}" cy="{n(py)}" r="4" fill="{MAGENTA}"/>'
            f'<text x="{n(px + dx)}" y="{n(py - 8)}" text-anchor="{anchor}" font-size="11" fill="{MAGENTA}">'
            f"peak {weeks[i_peak][1]}/wk</text></g>"
        )
    last_month = None
    for i, (date, _) in enumerate(weeks):
        month = date[:7]
        if month != last_month and i > 0:
            label = dt.date.fromisoformat(date).strftime("%b").upper()
            b.append(f'<text x="{n(x0 + i * step)}" y="{base + 18}" font-size="10" fill="{FAINT}" text-anchor="middle">{label}</text>')
        last_month = month

    # ── bottom: language mix
    b.append(
        f'<text x="30" y="306" font-size="12" letter-spacing="2"><tspan fill="{DIM}">LANGUAGE MIX</tspan>'
        f'<tspan fill="{FAINT}">  //  bytes across public, non-fork repos</tspan></text>'
    )
    b.append(f'<rect x="30" y="318" width="{W - 60}" height="10" rx="5" fill="{PANEL}"/>')
    bx, shown = 30.0, sum(v[0] for _, v in top)
    segs = []
    for name, (size, color) in top:
        w = (W - 60) * size / shown
        segs.append(f'<rect class="grow" x="{n(bx)}" y="318" width="{n(max(w - 2, 1))}" height="10" fill="{color}"/>')
        bx += w
    b.append(f'<g clip-path="url(#langbar)">{"".join(segs)}</g>')
    lx = 30.0
    for name, (size, color) in top:
        label = f"{name} {100 * size / total_bytes:.1f}%"
        b.append(
            f'<circle cx="{n(lx + 5)}" cy="350" r="4.5" fill="{color}"/>'
            f'<text x="{n(lx + 16)}" y="354" font-size="12" fill="{SOFT}">{esc(label)}</text>'
        )
        lx += mono_width(label, 12) + 40

    sync = f'last sync {now.strftime("%Y-%m-%d %H:%M")} UTC'
    sync_w = mono_width(sync, 11) + len(sync)  # + letter-spacing
    b.append(f'<circle class="live" cx="{n(W - 48 - sync_w - 10)}" cy="377" r="3" fill="{LIME}"/>')
    b.append(
        f'<text x="{W - 48}" y="381" text-anchor="end" font-size="11" fill="{DIM}" letter-spacing="1">{sync}</text>'
    )
    b.append(brackets(W, H, color=CYAN, opacity=0.5))
    title = (
        f"Live GitHub telemetry: {cal['totalContributions']} contributions in the last year, "
        f"current streak {current} days, longest {longest} days, {stars} stars"
    )
    return document(W, H, title, "\n".join(b), style, defs)


def main() -> int:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        print("set GITHUB_TOKEN (locally: GITHUB_TOKEN=$(gh auth token))", file=sys.stderr)
        return 1
    try:
        user = fetch(token)
    except Exception as exc:  # leave the previous SVG in place
        print(f"GitHub API error: {exc}", file=sys.stderr)
        return 1
    path = write("telemetry.svg", render(user, dt.datetime.now(dt.timezone.utc)))
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

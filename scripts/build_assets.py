#!/usr/bin/env python3
"""Generate the hand-built animated SVG panels used by README.md.

    python scripts/build_assets.py

Edit the CONTENT section and re-run to change any text. The live stats panel
(assets/telemetry.svg) is made separately by scripts/telemetry.py.
"""

from __future__ import annotations

import math
import random

from svgkit import (
    ADVANCE,
    AMBER,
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
    css,
    document,
    esc,
    mono_width,
    n,
    panel,
    tspans,
    write,
)

# ══ CONTENT ══════════════════════════════════════════════════════════════════

NAME = "SAHIL GUPTA"
HANDLE = "Sahil1709"

ROLES = [
    "full-stack software engineer",
    "builder of LLM-powered systems",
    "writing a spreadsheet engine in Rust",
    "turning messy data into fast products",
]

HERO_CHIPS = [
    ("ONLINE", LIME),
    ("GA, USA", CYAN),
    ("M.S. CS · USF '25", VIOLET),
    ("FULL-STACK · AI · SYSTEMS", MAGENTA),
]

PROMPT = [("sahil", CYAN), ("@", DIM), ("neo-core", CYAN), (":", DIM), ("~", VIOLET), (" $ ", MAGENTA)]

TERMINAL = [
    ("cmd", "whoami"),
    ("out", [("▸ ", MAGENTA), ("Sahil Gupta", INK, "b"), (" — full-stack software engineer who builds the whole thing:", SOFT)]),
    ("out", [("  APIs that stay up · UIs that feel instant · data + LLM pipelines · the cloud underneath", DIM)]),
    ("gap",),
    ("cmd", "cat ./trajectory.log"),
    ("out", [("  2025  ", CYAN), ("▸ ", MAGENTA), ("M.S. Computer Science", INK), ("  ·  University of San Francisco · GPA 3.75", DIM)]),
    ("out", [("  2024  ", CYAN), ("▸ ", MAGENTA), ("Research Assistant", INK), ("  ·  LLM recommendation systems @ USF", DIM)]),
    ("out", [("  2024  ", CYAN), ("▸ ", MAGENTA), ("Software Engineer Intern", INK), ("  ·  Redis cache + test framework @ Mann Consulting", DIM)]),
    ("out", [("  2023  ", CYAN), ("▸ ", MAGENTA), ("Teaching Assistant", INK), ("  ·  CS 315 Computer Architecture (RISC-V)", DIM)]),
    ("out", [("  2023  ", CYAN), ("▸ ", MAGENTA), ("B.E. Computer Engineering", INK), ("  ·  University of Mumbai · GPA 4.0", DIM)]),
    ("out", [("  2021  ", CYAN), ("▸ ", MAGENTA), ("Web & Full-stack Intern", INK), ("  ·  Next.js, Django REST, React", DIM)]),
    ("gap",),
    ("cmd", "ls ./now"),
    ("out", [("  rxcel/     ", LIME), ("a Rust spreadsheet engine that opens 3M-row CSVs in under 2 seconds", SOFT)]),
    ("out", [("  agents/    ", LIME), ("LLM tooling, RAG pipelines and agentic developer workflows", SOFT)]),
    ("out", [("  prod/      ", LIME), ("APIs, search and data platforms that real users depend on", SOFT)]),
    ("gap",),
    ("cmd", "uptime"),
    ("out", [("  online since 2020 · 70+ public repos · status: ", DIM), ("shipping", LIME, "b")]),
]

ORBITS = [
    # (rx, ry, seconds per lap, reverse, colour, labels)
    (205, 88, 20, False, CYAN, ["Python", "TypeScript", "Rust", "Java"]),
    (360, 128, 30, True, VIOLET, ["FastAPI", "React", "Next.js", "Django", "Svelte", "Node.js", "Flask"]),
    (505, 176, 44, False, MAGENTA,
     ["PostgreSQL", "Redis", "Docker", "AWS", "LLMs · RAG", "OpenSearch", "GitHub Actions", "MongoDB", "Terraform"]),
]
ORBIT_LEGEND = [("languages", CYAN), ("frameworks", VIOLET), ("data · cloud · AI", MAGENTA)]

PROJECTS = [
    dict(slug="rxcel", name="rxcel", lang="RUST", lang_color="#DEA584", accent=AMBER, status=("ACTIVE", LIME),
         art="grid",
         desc="A native spreadsheet engine in Rust that never rewrites your data behind your back. No row limit.",
         metrics=["3M rows < 2s", "lossless CSV", "win · mac · linux"]),
    dict(slug="spotlight", name="spotlight-for-tabs", lang="JAVASCRIPT", lang_color="#F1E05A", accent=CYAN,
         status=("SHIPPED", CYAN), art="search",
         desc="A Raycast-style command palette for Firefox tabs. Fuzzy search across every window, zero dependencies.",
         metrics=["< 16ms / key", "500+ tabs", "manifest v3"]),
    dict(slug="terminal-ai", name="terminal-ai", lang="PYTHON", lang_color="#3572A5", accent=LIME,
         status=("SHIPPED", CYAN), art="terminal",
         desc="Describe what you want in plain English, get the exact shell command back, run it once you confirm.",
         metrics=["groq llm", "pipx install", "confirm → exec"]),
    dict(slug="geoai", name="automating-geoAI", lang="PYTHON", lang_color="#3572A5", accent=MAGENTA,
         status=("RESEARCH", VIOLET), art="globe",
         desc="An LLM agent that routes geospatial questions to IBM × NASA Prithvi foundation models and maps the answer.",
         metrics=["llm agent", "prithvi · hls", "streamlit + docker"]),
]

BUTTONS = [
    ("btn-portfolio", "PORTFOLIO ↗", CYAN),
    ("btn-linkedin", "LINKEDIN ↗", VIOLET),
    ("btn-rxcel", "GET RXCEL ↓", AMBER),
]

SECTIONS = [
    ("section-identity", "01", "IDENTITY", "who is behind the keyboard"),
    ("section-orbit", "02", "TECH ORBIT", "what I build with"),
    ("section-modules", "03", "FEATURED MODULES", "things I've shipped"),
    ("section-telemetry", "04", "LIVE TELEMETRY", "synced daily from the GitHub API"),
]


# ══ HERO ═════════════════════════════════════════════════════════════════════


def typing_timeline(words, cw, type_dt=0.055, del_dt=0.025, hold=1.9, gap=0.35):
    """Return (events [(t, width)], spans [(start, end)], cycle length)."""
    events, spans, t = [], [], 0.0
    for word in words:
        start = t
        for i in range(len(word) + 1):
            events.append((t + i * type_dt, i * cw))
        t += len(word) * type_dt + hold
        for i in range(len(word) - 1, -1, -1):
            t += del_dt
            events.append((t, i * cw))
        spans.append((start, t))
        t += gap
    return events, spans, t


def discrete(attr: str, values, times, total: float, begin: str = "0s", repeat: bool = True) -> str:
    rep = ' repeatCount="indefinite"' if repeat else ' fill="freeze"'
    return (
        f'<animate attributeName="{attr}" calcMode="discrete" dur="{n(total)}s" begin="{begin}"{rep} '
        f'values="{";".join(values)}" keyTimes="{";".join(n(t / total) if t < total else "1" for t in times)}"/>'
    )


def hero() -> str:
    W, H, HZ = 1200, 420, 330
    rnd = random.Random(1709)
    style = css(
        """
.star{animation:tw 4s ease-in-out infinite}
@keyframes tw{0%,100%{opacity:.12}50%{opacity:1}}
.hl{animation:hl 3.6s cubic-bezier(.55,0,.95,.55) infinite}
@keyframes hl{0%{transform:translateY(0);opacity:0}25%{opacity:.8}100%{transform:translateY(${drop}px);opacity:1}}
.scan{animation:scan 7s linear infinite}
@keyframes scan{from{transform:translateY(-140px)}to{transform:translateY(${h}px)}}
.g1,.g2,.main{transform-box:fill-box;transform-origin:center}
.g1{animation:g1 6s steps(1,end) infinite}
.g2{animation:g2 6s steps(1,end) infinite}
.main{animation:jit 6s steps(1,end) infinite}
@keyframes g1{0%,86%,100%{transform:translate(0,0);opacity:0}87%{transform:translate(-8px,-1px);opacity:.9}89%{transform:translate(6px,0);opacity:.9}91%{transform:translate(-3px,1px);opacity:.7}93%{opacity:0}}
@keyframes g2{0%,86%,100%{transform:translate(0,0);opacity:0}87%{transform:translate(7px,1px);opacity:.9}89%{transform:translate(-5px,0);opacity:.9}91%{transform:translate(4px,-1px);opacity:.7}93%{opacity:0}}
@keyframes jit{0%,86%,94%,100%{transform:none}88%{transform:translateX(3px) skewX(-8deg)}90%{transform:translateX(-2px)}92%{transform:skewX(4deg)}}
.cur{animation:blink 1s steps(1,end) infinite}
@keyframes blink{0%,50%{opacity:1}51%,100%{opacity:0}}
.ping{transform-box:fill-box;transform-origin:center;animation:ping 2.4s ease-out infinite}
@keyframes ping{from{transform:scale(.4);opacity:.9}to{transform:scale(3.2);opacity:0}}
.live{animation:live 1.6s ease-in-out infinite}
@keyframes live{0%,100%{opacity:1}50%{opacity:.2}}
.spin{animation:spin 60s linear infinite;transform-origin:${gx}px ${gy}px}
@keyframes spin{to{transform:rotate(360deg)}}
""",
        drop=H - HZ,
        h=H,
        gx=968,
        gy=172,
    )

    gx, gy, gr = 968, 172, 104
    name_x, name_w, name_y = 70, 690, 192

    defs = f"""
<clipPath id="card"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="20"/></clipPath>
<clipPath id="floor"><rect x="0" y="{HZ}" width="{W}" height="{H - HZ}"/></clipPath>
<clipPath id="globeClip"><circle cx="{gx}" cy="{gy}" r="{gr}"/></clipPath>
<clipPath id="bandA"><rect x="0" y="118" width="{W}" height="42"/></clipPath>
<clipPath id="bandB"><rect x="0" y="160" width="{W}" height="44"/></clipPath>
<linearGradient id="nameGrad" gradientUnits="userSpaceOnUse" x1="{name_x}" y1="0" x2="{name_x + name_w}" y2="0" spreadMethod="repeat">
  <stop offset="0" stop-color="{CYAN}"/><stop offset=".35" stop-color="{VIOLET}"/>
  <stop offset=".7" stop-color="{MAGENTA}"/><stop offset="1" stop-color="{CYAN}"/>
  <animateTransform attributeName="gradientTransform" type="translate" values="0 0;{name_w} 0" dur="6s" repeatCount="indefinite"/>
</linearGradient>
<linearGradient id="haze" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="{BG}" stop-opacity="1"/><stop offset=".55" stop-color="{BG}" stop-opacity="0"/>
  <stop offset="1" stop-color="{BG}" stop-opacity=".35"/>
</linearGradient>
<linearGradient id="scanGrad" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".85" stop-color="{CYAN}" stop-opacity=".07"/>
  <stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
</linearGradient>
<radialGradient id="sunrise" cx=".5" cy="1" r=".75">
  <stop offset="0" stop-color="{MAGENTA}" stop-opacity=".38"/><stop offset=".5" stop-color="{VIOLET}" stop-opacity=".12"/>
  <stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>
</radialGradient>
<radialGradient id="globeFill" cx=".35" cy=".3" r=".8">
  <stop offset="0" stop-color="#1B1F4A"/><stop offset="1" stop-color="{BG}"/>
</radialGradient>
"""

    b = [f'<g clip-path="url(#card)">', panel(W, H, r=20)]
    b.append(f'<rect x="0" y="{HZ - 170}" width="{W}" height="170" fill="url(#sunrise)"/>')

    # starfield
    for _ in range(120):
        x, y = rnd.uniform(10, W - 10), rnd.uniform(10, HZ - 8)
        r = rnd.choice([0.5, 0.7, 0.9, 1.2, 1.6])
        col = rnd.choice([INK, INK, INK, CYAN, MAGENTA])
        b.append(
            f'<circle class="star" cx="{n(x)}" cy="{n(y)}" r="{r}" fill="{col}" '
            f'style="animation-delay:-{rnd.uniform(0, 6):.1f}s;animation-duration:{rnd.uniform(2.5, 6.5):.1f}s"/>'
        )

    # perspective floor
    b.append('<g clip-path="url(#floor)">')
    for xb in range(-1700, 2900, 115):
        b.append(f'<line x1="600" y1="{HZ}" x2="{xb}" y2="{H}" stroke="{MAGENTA}" stroke-opacity=".35"/>')
    for i in range(9):
        b.append(
            f'<line class="hl" x1="0" y1="{HZ}" x2="{W}" y2="{HZ}" stroke="{VIOLET}" stroke-width="1.2" '
            f'style="animation-delay:-{i * 0.4:.1f}s"/>'
        )
    b.append(f'<rect x="0" y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#haze)"/></g>')
    b.append(f'<line x1="0" y1="{HZ}" x2="{W}" y2="{HZ}" stroke="{MAGENTA}" stroke-width="2" filter="url(#glow)" opacity=".9"/>')

    # globe, orbit and satellite
    rx, ry, tilt = 170, 34, -16
    orbit = f"M{gx + rx},{gy} A{rx},{ry} 0 1,1 {gx - rx},{gy} A{rx},{ry} 0 1,1 {gx + rx},{gy}"
    b.append(f'<circle cx="{gx}" cy="{gy}" r="{gr + 26}" fill="{VIOLET}" opacity=".18" filter="url(#bloom)"/>')
    b.append(f'<g transform="rotate({tilt} {gx} {gy})"><path d="{orbit}" fill="none" stroke="{CYAN}" stroke-opacity=".35" stroke-dasharray="3 6"/></g>')
    b.append(f'<circle cx="{gx}" cy="{gy}" r="{gr}" fill="url(#globeFill)" fill-opacity=".92"/>')
    b.append(f'<g clip-path="url(#globeClip)" fill="none" stroke="{CYAN}" stroke-opacity=".5" stroke-width="1">')
    for lat in (-60, -35, -12, 12, 35, 60):
        rad = math.radians(lat)
        b.append(
            f'<ellipse cx="{gx}" cy="{n(gy - gr * math.sin(rad))}" rx="{n(gr * math.cos(rad))}" '
            f'ry="{n(gr * math.cos(rad) * 0.18)}"/>'
        )
    for k in range(6):
        phase = k * math.pi / 6
        vals = ";".join(n(gr * abs(math.cos(2 * math.pi * s / 36 + phase))) for s in range(37))
        b.append(
            f'<ellipse cx="{gx}" cy="{gy}" rx="{n(gr * abs(math.cos(phase)))}" ry="{gr}">'
            f'<animate attributeName="rx" values="{vals}" dur="14s" repeatCount="indefinite"/></ellipse>'
        )
    b.append("</g>")
    b.append(f'<circle cx="{gx}" cy="{gy}" r="{gr}" fill="none" stroke="{CYAN}" stroke-width="1.5" filter="url(#glow)"/>')
    front = f"M{gx + rx},{gy} A{rx},{ry} 0 0,1 {gx - rx},{gy}"
    b.append(f'<g transform="rotate({tilt} {gx} {gy})"><path d="{front}" fill="none" stroke="{CYAN}" stroke-width="1.6" opacity=".85"/>')
    b.append(
        f'<circle r="4.5" fill="{INK}" filter="url(#glow)"><animateMotion dur="9s" repeatCount="indefinite" path="{orbit}"/></circle></g>'
    )
    # location pin
    px, py = 935, 140
    b.append(f'<circle class="ping" cx="{px}" cy="{py}" r="5" fill="none" stroke="{LIME}" stroke-width="1.5"/>')
    b.append(f'<circle cx="{px}" cy="{py}" r="3.5" fill="{LIME}" filter="url(#glow)"/>')
    b.append(f'<path d="M{px},{py} L{px - 32},{py - 36} H{px - 62}" fill="none" stroke="{LIME}" stroke-opacity=".7"/>')
    b.append(f'<text x="{px - 68}" y="{py - 32}" text-anchor="end" font-size="12" fill="{LIME}" letter-spacing="1">GA, USA</text>')

    # header line
    b.append(
        f'<text x="72" y="100" font-size="13" letter-spacing="1">'
        + tspans([("// IDENTITY.RESOLVED ", DIM), ("▸ ", MAGENTA), (f"github.com/{HANDLE}", CYAN), ("  ·  node: earth/us-east", DIM)])
        + "</text>"
    )
    b.append(
        f'<text x="{W - 40}" y="46" text-anchor="end" font-size="11" fill="{FAINT}" letter-spacing="2">'
        f"SYS.2026.12 // PROFILE.v3 // UPLINK STABLE</text>"
    )

    # name with glitch layers
    common = f'x="{name_x}" y="{name_y}" font-size="86" textLength="{name_w}" lengthAdjust="spacingAndGlyphs"'
    b.append(f'<g clip-path="url(#bandA)"><text class="sans b g1" {common} fill="{CYAN}">{NAME}</text></g>')
    b.append(f'<g clip-path="url(#bandB)"><text class="sans b g2" {common} fill="{MAGENTA}">{NAME}</text></g>')
    b.append(f'<text class="sans b" {common} fill="{VIOLET}" opacity=".55" filter="url(#bloom)">{NAME}</text>')
    b.append(f'<text class="sans b main" {common} fill="url(#nameGrad)">{NAME}</text>')

    # typed role line
    size, ty = 24, 240
    cw = size * ADVANCE
    x0 = 72 + 2 * cw
    events, spans, total = typing_timeline(ROLES, cw)
    times = [t for t, _ in events]
    b.append(f'<text x="72" y="{ty}" font-size="{size}" fill="{MAGENTA}" class="b">&gt;</text>')
    defs += (
        f'<clipPath id="typeClip"><rect x="{n(x0)}" y="{ty - 28}" height="38" width="0">'
        + discrete("width", [n(w) for _, w in events], times, total)
        + "</rect></clipPath>"
    )
    b.append('<g clip-path="url(#typeClip)">')
    for word, (s, e) in zip(ROLES, spans):
        if s == 0:
            vis = discrete("opacity", ["1", "0"], [0, e], total)
        else:
            vis = discrete("opacity", ["0", "1", "0"], [0, s, e], total)
        b.append(
            f'<text x="{n(x0)}" y="{ty}" font-size="{size}" fill="{INK}" opacity="{1 if s == 0 else 0}" '
            f'textLength="{n(len(word) * cw)}" lengthAdjust="spacing">{esc(word)}{vis}</text>'
        )
    b.append("</g>")
    b.append(
        f'<rect class="cur" x="{n(x0 + 2)}" y="{ty - 21}" width="12" height="25" fill="{CYAN}">'
        + discrete("x", [n(x0 + 2 + w) for _, w in events], times, total)
        + "</rect>"
    )

    # chips
    cx, cy, fs = 72, 266, 13
    for label, col in HERO_CHIPS:
        is_live = label == "ONLINE"
        w = mono_width(label, fs) + 26 + (14 if is_live else 0)
        b.append(f'<rect x="{n(cx)}" y="{cy}" width="{n(w)}" height="28" rx="14" fill="{col}" fill-opacity=".08" stroke="{col}" stroke-opacity=".6"/>')
        tx = cx + 13
        if is_live:
            b.append(f'<circle class="live" cx="{n(cx + 16)}" cy="{cy + 14}" r="4" fill="{col}" filter="url(#glow)"/>')
            tx += 14
        b.append(f'<text x="{n(tx)}" y="{cy + 18.5}" font-size="{fs}" fill="{col}" letter-spacing=".5">{esc(label)}</text>')
        cx += w + 12

    b.append(
        f'<text x="{W - 40}" y="{H - 26}" text-anchor="end" font-size="11" fill="{DIM}" letter-spacing="2">'
        f'SIGNAL <tspan fill="{CYAN}">▮▮▮▮</tspan><tspan fill="{FAINT}">▮</tspan></text>'
    )
    b.append(f'<rect class="scan" x="0" y="0" width="{W}" height="140" fill="url(#scanGrad)"/>')
    b.append(f'<rect width="{W}" height="{H}" fill="url(#scanlines)"/>')
    b.append(brackets(W, H))
    b.append("</g>")
    title = f"{NAME.title()} — " + " · ".join(ROLES)
    return document(W, H, title, "\n".join(b), style, defs)


# ══ TERMINAL ═════════════════════════════════════════════════════════════════


def terminal() -> str:
    W, X, size, LH, GAP = 1200, 36, 16, 28, 14
    cw = size * ADVANCE
    prompt_len = sum(len(s) for s, _ in PROMPT)
    style = """
.cur{animation:blink 1s steps(1,end) infinite}
@keyframes blink{0%,50%{opacity:1}51%,100%{opacity:0}}
"""
    defs, body = [], []
    y, t, i = 92, 0.6, 0
    type_dt = 0.05
    after_out = False

    def prompt_text(y_: float, begin: float) -> str:
        return (
            f'<text x="{X}" y="{y_}" font-size="{size}" opacity="0">{tspans(PROMPT)}'
            f'<set attributeName="opacity" to="1" begin="{n(begin)}s" fill="freeze"/></text>'
        )

    for step in TERMINAL:
        kind = step[0]
        if kind == "gap":
            y += GAP
            continue
        if kind == "cmd":
            if after_out:
                t += 0.45
            cmd = step[1]
            cx = X + prompt_len * cw
            start = t + 0.25
            dur = max(len(cmd), 1) * type_dt
            widths = [n(k * cw) for k in range(len(cmd) + 1)]
            times = [k * type_dt for k in range(len(cmd) + 1)]
            body.append(prompt_text(y, t))
            defs.append(
                f'<clipPath id="c{i}"><rect x="{n(cx)}" y="{y - 20}" height="28" width="0">'
                + discrete("width", widths, times, dur, begin=f"{n(start)}s", repeat=False)
                + "</rect></clipPath>"
            )
            body.append(
                f'<text x="{n(cx)}" y="{y}" font-size="{size}" fill="{INK}" clip-path="url(#c{i})" '
                f'textLength="{n(len(cmd) * cw)}" lengthAdjust="spacing">{esc(cmd)}</text>'
            )
            body.append(
                f'<rect x="{n(cx + 1)}" y="{y - 15}" width="9" height="19" fill="{CYAN}" opacity="0">'
                f'<set attributeName="opacity" to="1" begin="{n(t)}s"/>'
                + discrete("x", [n(cx + 1 + k * cw) for k in range(len(cmd) + 1)], times, dur,
                           begin=f"{n(start)}s", repeat=False)
                + f'<set attributeName="opacity" to="0" begin="{n(start + dur + 0.3)}s" fill="freeze"/></rect>'
            )
            t = start + dur + 0.35
            after_out = False
            i += 1
        else:
            body.append(
                f'<text x="{X}" y="{y}" font-size="{size}" opacity="0">{tspans(step[1])}'
                f'<set attributeName="opacity" to="1" begin="{n(t)}s" fill="freeze"/></text>'
            )
            t += 0.09
            after_out = True
        y += LH

    t += 0.45
    body.append(prompt_text(y, t))
    body.append(
        f'<rect x="{n(X + prompt_len * cw + 1)}" y="{y - 15}" width="9" height="19" fill="{CYAN}" opacity="0">'
        f'<set attributeName="opacity" to="1" begin="{n(t)}s" fill="freeze"/></rect>'
    )
    # keep blinking once it is visible: wrap in a blinking group
    body[-1] = f'<g class="cur">{body[-1]}</g>'

    H = int(y + 34)
    chrome = [
        panel(W, H, r=16, fill="#070914"),
        f'<path d="M1,44 H{W - 1}" stroke="{LINE}"/>',
        f'<path d="M17,1 H{W - 17} A16,16 0 0 1 {W - 1},17 V44 H1 V17 A16,16 0 0 1 17,1 Z" fill="{PANEL}"/>',
        '<circle cx="26" cy="22" r="6.5" fill="#FF5F57"/><circle cx="48" cy="22" r="6.5" fill="#FEBC2E"/>'
        '<circle cx="70" cy="22" r="6.5" fill="#28C840"/>',
        f'<text x="{W / 2}" y="27" text-anchor="middle" font-size="13" fill="{DIM}">'
        f"sahil@neo-core: ~ — zsh — 120×{len(TERMINAL) + 4}</text>",
        f'<text x="{W - 24}" y="27" text-anchor="end" font-size="11" fill="{FAINT}" letter-spacing="1">● REC</text>',
    ]
    title = "Terminal: whoami — Sahil Gupta, full-stack software engineer; trajectory and current work"
    out = "\n".join(chrome + body + [f'<rect width="{W}" height="{H}" rx="16" fill="url(#scanlines)"/>'])
    return document(W, H, title, out, style, "".join(defs))


# ══ TECH ORBIT ═══════════════════════════════════════════════════════════════


def orbit() -> str:
    W, H = 1200, 560
    cx, cy = 600, 280
    style = css(
        """
.ring{animation:dash 30s linear infinite}
@keyframes dash{to{stroke-dashoffset:-400}}
.pulse{transform-box:fill-box;transform-origin:center;animation:pulse 3.2s ease-out infinite}
@keyframes pulse{from{transform:scale(1);opacity:.55}to{transform:scale(2.6);opacity:0}}
.core{animation:breathe 4s ease-in-out infinite}
@keyframes breathe{0%,100%{opacity:.75}50%{opacity:1}}
"""
    )
    defs = f"""
<radialGradient id="coreFill" cx=".4" cy=".35" r=".7">
  <stop offset="0" stop-color="{VIOLET}"/><stop offset=".55" stop-color="#2A1B6B"/><stop offset="1" stop-color="{BG}"/>
</radialGradient>
<radialGradient id="nebula" cx=".5" cy=".5" r=".5">
  <stop offset="0" stop-color="{VIOLET}" stop-opacity=".28"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>
</radialGradient>
<linearGradient id="coreText" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{MAGENTA}"/>
</linearGradient>
"""
    b = [panel(W, H), f'<ellipse cx="{cx}" cy="{cy}" rx="420" ry="230" fill="url(#nebula)"/>']
    rnd = random.Random(42)
    for _ in range(70):
        b.append(
            f'<circle cx="{n(rnd.uniform(20, W - 20))}" cy="{n(rnd.uniform(20, H - 60))}" '
            f'r="{rnd.choice([0.5, 0.8, 1.1])}" fill="{INK}" opacity="{rnd.uniform(0.15, 0.6):.2f}"/>'
        )

    chips = []
    for rx, ry, dur, reverse, col, labels in ORBITS:
        path = f"M{cx},{cy + ry} A{rx},{ry} 0 1,1 {cx},{cy - ry} A{rx},{ry} 0 1,1 {cx},{cy + ry}"
        b.append(
            f'<ellipse class="ring" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{col}" '
            f'stroke-opacity=".35" stroke-dasharray="2 7"/>'
        )
        for k, label in enumerate(labels):
            begin = f"-{n(dur * k / len(labels))}s"
            motion = (
                f'keyPoints="1;0" keyTimes="0;1" calcMode="linear"' if reverse else 'calcMode="paced"'
            )
            w = mono_width(label, 14) + 30
            depth = 'values="1;.35;1" keyTimes="0;.5;1"'
            chips.append(
                f'<g><animateMotion dur="{dur}s" begin="{begin}" repeatCount="indefinite" {motion} path="{path}"/>'
                f'<animate attributeName="opacity" dur="{dur}s" begin="{begin}" repeatCount="indefinite" {depth}/>'
                f'<g><animateTransform attributeName="transform" type="scale" dur="{dur}s" begin="{begin}" '
                f'repeatCount="indefinite" values="1;.78;1" keyTimes="0;.5;1"/>'
                f'<rect x="{n(-w / 2)}" y="-15" width="{n(w)}" height="30" rx="15" fill="{PANEL}" '
                f'stroke="{col}" stroke-opacity=".85"/>'
                f'<circle cx="{n(-w / 2 + 13)}" cy="0" r="3" fill="{col}"/>'
                f'<text x="{n(7)}" y="5" text-anchor="middle" font-size="14" fill="{INK}">{esc(label)}</text></g></g>'
            )

    # core
    b.append(f'<circle class="pulse" cx="{cx}" cy="{cy}" r="52" fill="none" stroke="{CYAN}" stroke-width="1.5"/>')
    b.append(
        f'<circle class="pulse" cx="{cx}" cy="{cy}" r="52" fill="none" stroke="{MAGENTA}" '
        f'stroke-width="1.5" style="animation-delay:-1.6s"/>'
    )
    b.append(f'<circle cx="{cx}" cy="{cy}" r="70" fill="{VIOLET}" opacity=".35" filter="url(#bloom)"/>')
    b.append(f'<circle class="core" cx="{cx}" cy="{cy}" r="52" fill="url(#coreFill)" stroke="{CYAN}" stroke-width="1.5"/>')
    b.append(f'<text class="sans b" x="{cx}" y="{cy + 11}" text-anchor="middle" font-size="32" fill="url(#coreText)">SG</text>')
    b.extend(chips)

    # legend
    items = [(f"● {label}", col) for label, col in ORBIT_LEGEND]
    total = sum(mono_width(s, 13) for s, _ in items) + 40 * (len(items) - 1)
    x = cx - total / 2
    for s, col in items:
        b.append(f'<text x="{n(x)}" y="{H - 24}" font-size="13" fill="{col}" letter-spacing=".5">{esc(s)}</text>')
        x += mono_width(s, 13) + 40
    b.append(brackets(W, H, color=VIOLET, opacity=0.6))
    labels = ", ".join(lbl for *_, ls in ORBITS for lbl in ls)
    return document(W, H, f"Tech orbit: {labels}", "\n".join(b), style, defs)


# ══ PROJECT CARDS ════════════════════════════════════════════════════════════


def wrap(text: str, width: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    if cur:
        lines.append(cur)
    return lines


def card_art(kind: str, col: str) -> str:
    ox, oy = 440, 64
    if kind == "grid":
        cells = []
        for r in range(5):
            for c in range(4):
                cells.append(f'<rect x="{ox + c * 30}" y="{oy + r * 24}" width="30" height="24"/>')
        path = [(1, 1), (2, 1), (2, 2), (2, 3), (1, 3), (0, 3), (0, 2), (1, 2), (3, 2), (3, 0), (1, 0)]
        xs = ";".join(str(ox + c * 30) for c, _ in path)
        ys = ";".join(str(oy + r * 24) for _, r in path)
        return (
            f'<g fill="none" stroke="{col}" stroke-opacity=".28">{"".join(cells)}</g>'
            f'<rect x="{ox + 30}" y="{oy + 24}" width="30" height="24" fill="{col}" fill-opacity=".25" '
            f'stroke="{col}" stroke-width="2">'
            f'<animate attributeName="x" values="{xs}" dur="{len(path) * 0.7}s" calcMode="discrete" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{ys}" dur="{len(path) * 0.7}s" calcMode="discrete" repeatCount="indefinite"/></rect>'
        )
    if kind == "search":
        rows = "".join(
            f'<rect x="{ox}" y="{oy + 8 + k * 22}" width="{90 - k * 9}" height="8" rx="4" fill="{col}" fill-opacity=".22"/>'
            for k in range(5)
        )
        return (
            f"{rows}"
            f'<rect x="{ox - 6}" y="{oy}" width="104" height="24" rx="6" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".6">'
            f'<animate attributeName="y" values="{oy};{oy + 22};{oy + 44};{oy + 66};{oy + 88};{oy}" dur="4s" calcMode="discrete" repeatCount="indefinite"/></rect>'
            f'<circle cx="{ox + 92}" cy="{oy + 50}" r="26" fill="none" stroke="{col}" stroke-width="3" stroke-opacity=".7"/>'
            f'<path d="M{ox + 111},{oy + 69} l20,20" stroke="{col}" stroke-width="5" stroke-linecap="round" stroke-opacity=".7"/>'
        )
    if kind == "terminal":
        return (
            f'<rect x="{ox - 4}" y="{oy}" width="128" height="96" rx="10" fill="{col}" fill-opacity=".05" stroke="{col}" stroke-opacity=".5"/>'
            f'<path d="M{ox - 4},{oy + 20} h128" stroke="{col}" stroke-opacity=".35"/>'
            f'<text x="{ox + 12}" y="{oy + 62}" font-size="30" fill="{col}" fill-opacity=".8" class="b">&gt;</text>'
            f'<rect class="cur" x="{ox + 36}" y="{oy + 58}" width="22" height="5" fill="{col}"/>'
        )
    # globe
    gx, gy, r = ox + 62, oy + 50, 46
    return (
        f'<circle cx="{gx}" cy="{gy}" r="{r}" fill="none" stroke="{col}" stroke-opacity=".6" stroke-width="1.5"/>'
        f'<ellipse cx="{gx}" cy="{gy}" rx="{r}" ry="14" fill="none" stroke="{col}" stroke-opacity=".35"/>'
        f'<ellipse cx="{gx}" cy="{gy}" rx="18" ry="{r}" fill="none" stroke="{col}" stroke-opacity=".35">'
        f'<animate attributeName="rx" values="2;{r};2" dur="6s" repeatCount="indefinite"/></ellipse>'
        f'<circle r="4" fill="{col}"><animateMotion dur="5s" repeatCount="indefinite" '
        f'path="M{gx + 66},{gy} A66,20 0 1,1 {gx - 66},{gy} A66,20 0 1,1 {gx + 66},{gy}"/></circle>'
    )


def project_card(idx: int, p: dict) -> str:
    W, H, X = 600, 300, 32
    col = p["accent"]
    style = css(
        """
.run{animation:run 7s linear infinite}
@keyframes run{from{stroke-dashoffset:1000}to{stroke-dashoffset:0}}
.cur{animation:blink 1s steps(1,end) infinite}
@keyframes blink{0%,50%{opacity:1}51%,100%{opacity:0}}
.live{animation:live 1.6s ease-in-out infinite}
@keyframes live{0%,100%{opacity:1}50%{opacity:.25}}
"""
    )
    defs = f"""
<radialGradient id="aura" cx=".1" cy=".1" r=".7">
  <stop offset="0" stop-color="{col}" stop-opacity=".2"/><stop offset="1" stop-color="{col}" stop-opacity="0"/>
</radialGradient>
"""
    status, scol = p["status"]
    b = [
        panel(W, H),
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="url(#aura)"/>',
        f'<rect class="run" x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="none" stroke="{col}" '
        f'stroke-width="2" pathLength="1000" stroke-dasharray="110 890" filter="url(#glow)"/>',
        card_art(p["art"], col),
        f'<circle class="live" cx="{X + 4}" cy="40" r="4" fill="{scol}"/>',
        f'<text x="{X + 16}" y="44" font-size="12" letter-spacing="1.5">'
        + tspans([(f"MODULE_0{idx}", DIM), ("  //  ", FAINT), (status, scol)])
        + "</text>",
    ]
    lw = mono_width(p["lang"], 11) + 22
    b.append(
        f'<rect x="{n(W - X - lw)}" y="26" width="{n(lw)}" height="24" rx="12" fill="{p["lang_color"]}" '
        f'fill-opacity=".12" stroke="{p["lang_color"]}" stroke-opacity=".7"/>'
        f'<text x="{n(W - X - lw / 2)}" y="42" text-anchor="middle" font-size="11" fill="{p["lang_color"]}" '
        f'letter-spacing="1">{p["lang"]}</text>'
    )
    title_size = 34 if len(p["name"]) <= 14 else 28
    b.append(f'<text class="b" x="{X}" y="100" font-size="{title_size}" fill="{INK}">{esc(p["name"])}</text>')
    b.append(f'<rect x="{X}" y="114" width="46" height="3" rx="1.5" fill="{col}" filter="url(#glow)"/>')
    for k, line in enumerate(wrap(p["desc"], 43)[:4]):
        b.append(f'<text x="{X}" y="{150 + k * 23}" font-size="15" fill="{SOFT}">{esc(line)}</text>')
    mx = X
    for m in p["metrics"]:
        w = mono_width(m, 12) + 24
        b.append(
            f'<rect x="{n(mx)}" y="{H - 58}" width="{n(w)}" height="26" rx="6" fill="{col}" fill-opacity=".08" '
            f'stroke="{col}" stroke-opacity=".5"/>'
            f'<text x="{n(mx + 12)}" y="{H - 40.5}" font-size="12" fill="{col}">{esc(m)}</text>'
        )
        mx += w + 10
    b.append(f'<text x="{W - X}" y="{H - 40}" text-anchor="end" font-size="13" fill="{DIM}" letter-spacing="1">OPEN ↗</text>')
    b.append(brackets(W, H, m=10, length=14, color=col, opacity=0.5))
    title = f"{p['name']} — {p['desc']}"
    return document(W, H, title, "\n".join(b), style, defs)


# ══ BUTTONS, SECTION HEADERS, FOOTER ═════════════════════════════════════════


def button(label: str, col: str) -> str:
    W, H = 260, 56
    style = """
.shine{animation:shine 4.5s ease-in-out infinite}
@keyframes shine{0%,55%{transform:translateX(-120px)}100%{transform:translateX(400px)}}
"""
    defs = f"""
<clipPath id="btn"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12"/></clipPath>
<linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#FFFFFF" stop-opacity="0"/><stop offset=".5" stop-color="#FFFFFF" stop-opacity=".22"/>
  <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>
</linearGradient>
"""
    b = [
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{PANEL}" stroke="{col}" stroke-width="1.5"/>',
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{col}" fill-opacity=".07"/>',
        f'<g clip-path="url(#btn)"><rect class="shine" x="0" y="0" width="80" height="{H}" fill="url(#sheen)" '
        f'transform="skewX(-20)"/></g>',
        f'<text class="b" x="{W / 2}" y="{H / 2 + 6}" text-anchor="middle" font-size="16" fill="{col}" '
        f'letter-spacing="2.5">{esc(label)}</text>',
    ]
    return document(W, H, label.replace("↗", "").replace("↓", "").strip(), "\n".join(b), style, defs)


def section(num: str, label: str, sub: str) -> str:
    W, H = 1200, 64
    head = f"▸ {num}"
    main = f" // {label}"
    tail = f"   {sub}"
    x_end = 8 + mono_width(head + main, 22) + mono_width(tail, 13) + 24
    span = W - 30 - x_end
    style = css(
        """
.dot{animation:travel 5s cubic-bezier(.6,0,.4,1) infinite}
@keyframes travel{from{transform:translateX(0);opacity:0}10%{opacity:1}90%{opacity:1}to{transform:translateX(${span}px);opacity:0}}
""",
        span=n(span),
    )
    defs = f"""
<linearGradient id="rule" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="{MAGENTA}" stop-opacity=".9"/><stop offset=".5" stop-color="{VIOLET}" stop-opacity=".5"/>
  <stop offset="1" stop-color="{CYAN}" stop-opacity=".15"/>
</linearGradient>
"""
    b = [
        f'<text x="8" y="40" font-size="22" class="b">'
        + tspans([(head, MAGENTA), (main, INK)])
        + f'<tspan font-size="13" font-weight="400" fill="{DIM}">{esc(tail)}</tspan></text>',
        f'<rect x="{n(x_end)}" y="32" width="{n(span)}" height="1.5" fill="url(#rule)"/>',
        f'<circle class="dot" cx="{n(x_end)}" cy="32.75" r="3" fill="{CYAN}" filter="url(#glow)"/>',
        f'<path d="M{W - 22},26 l7,7 l-7,7 l-7,-7 Z" fill="none" stroke="{CYAN}" stroke-width="1.5"/>',
    ]
    return document(W, H, f"{num} {label} — {sub}", "\n".join(b), style, defs)


def footer() -> str:
    W, H = 1200, 150
    style = """
.w1{animation:wave 9s linear infinite}
.w2{animation:wave 13s linear infinite reverse}
.w3{animation:wave 17s linear infinite}
@keyframes wave{to{transform:translateX(-300px)}}
"""

    def sine(amp: float, y0: float, period: int = 300) -> str:
        pts = []
        for x in range(-10, W + period + 20, 10):
            pts.append(f"{x},{n(y0 + amp * math.sin(2 * math.pi * x / period))}")
        return "M" + " L".join(pts)

    b = [
        f'<path class="w1" d="{sine(14, 52)}" fill="none" stroke="{CYAN}" stroke-opacity=".55" stroke-width="1.5"/>',
        f'<path class="w2" d="{sine(10, 56)}" fill="none" stroke="{MAGENTA}" stroke-opacity=".45" stroke-width="1.2"/>',
        f'<path class="w3" d="{sine(18, 54)}" fill="none" stroke="{VIOLET}" stroke-opacity=".35" stroke-width="1"/>',
        f'<text x="{W / 2}" y="112" text-anchor="middle" font-size="15" letter-spacing="4" class="b">'
        + tspans([("◆ ", MAGENTA), ("END OF TRANSMISSION", INK), (" ◆", MAGENTA)])
        + "</text>",
        f'<text x="{W / 2}" y="136" text-anchor="middle" font-size="12" fill="{DIM}" letter-spacing="1">'
        "hand-built SVG · no templates · telemetry re-synced every day</text>",
    ]
    return document(W, H, "End of transmission", "\n".join(b), style)


# ══ MAIN ═════════════════════════════════════════════════════════════════════


def main() -> None:
    written = [
        write("hero.svg", hero()),
        write("terminal.svg", terminal()),
        write("orbit.svg", orbit()),
        write("footer.svg", footer()),
    ]
    for i, p in enumerate(PROJECTS, 1):
        written.append(write(f"project-{p['slug']}.svg", project_card(i, p)))
    for slug, label, col in BUTTONS:
        written.append(write(f"{slug}.svg", button(label, col)))
    for slug, num, label, sub in SECTIONS:
        written.append(write(f"{slug}.svg", section(num, label, sub)))
    for path in written:
        print(f"wrote {path.relative_to(path.parent.parent)}  ({path.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()

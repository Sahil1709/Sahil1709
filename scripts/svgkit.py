"""Shared palette and helpers for the README's SVG panels.

GitHub shows README images as sandboxed <img> elements: no JavaScript, no
external fonts, no external images. Everything here is therefore plain SVG with
CSS keyframes and SMIL animation, using system font stacks.
"""

from __future__ import annotations

from pathlib import Path
from string import Template
from xml.sax.saxutils import escape as _escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# ── palette ────────────────────────────────────────────────────────────────
BG = "#05060F"
PANEL = "#0B0F24"
LINE = "#1C2347"
INK = "#E6F1FF"
SOFT = "#B4C0DC"
DIM = "#7F8BA8"
FAINT = "#3A4466"
CYAN = "#00F0FF"
MAGENTA = "#FF2BD6"
VIOLET = "#8B5CF6"
LIME = "#B6FF3B"
AMBER = "#FF8A3D"

# ── type ───────────────────────────────────────────────────────────────────
MONO = (
    "'JetBrains Mono','Fira Code','SF Mono','Cascadia Code',Menlo,Consolas,"
    "'Liberation Mono',monospace"
)
SANS = "'Segoe UI','Inter','Helvetica Neue',Helvetica,Arial,sans-serif"
ADVANCE = 0.6  # monospace glyph advance, in em; text uses textLength to pin it


def esc(text: object) -> str:
    return _escape(str(text), {'"': "&quot;"})


def n(x: float) -> str:
    """Compact number for SVG attributes."""
    s = f"{x:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def mono_width(text: str, size: float) -> float:
    return len(text) * size * ADVANCE


def css(template: str, **values: object) -> str:
    """CSS is full of braces, so substitute with $names instead of f-strings."""
    return Template(template).substitute(**values)


BASE_CSS = css(
    """
text{font-family:$mono;white-space:pre}
.sans{font-family:$sans}
.b{font-weight:700}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
""",
    mono=MONO,
    sans=SANS,
)

BASE_DEFS = """
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
  <feGaussianBlur stdDeviation="3.5" result="b"/>
  <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="bloom" x="-50%" y="-50%" width="200%" height="200%">
  <feGaussianBlur stdDeviation="9"/>
</filter>
<pattern id="scanlines" width="4" height="3" patternUnits="userSpaceOnUse">
  <rect width="4" height="1" fill="#FFFFFF" opacity="0.025"/>
</pattern>
"""


def document(w: int, h: int, title: str, body: str, style: str = "", defs: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">\n'
        f"<title>{esc(title)}</title>\n"
        f"<style>{BASE_CSS}{style}</style>\n"
        f"<defs>{BASE_DEFS}{defs}</defs>\n"
        f"{body}\n</svg>\n"
    )


def panel(w: int, h: int, r: int = 18, fill: str = BG, stroke: str = LINE) -> str:
    return (
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{r}" fill="{fill}" '
        f'stroke="{stroke}" stroke-width="1.5"/>'
    )


def brackets(w: int, h: int, m: int = 14, length: int = 22, color: str = CYAN, opacity: float = 0.75) -> str:
    """HUD corner brackets."""
    a, L = m, length
    paths = [
        f"M{a},{a + L} V{a} H{a + L}",
        f"M{w - a - L},{a} H{w - a} V{a + L}",
        f"M{a},{h - a - L} V{h - a} H{a + L}",
        f"M{w - a - L},{h - a} H{w - a} V{h - a - L}",
    ]
    return "".join(
        f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2" opacity="{opacity}"/>' for d in paths
    )


def tspans(segments) -> str:
    """segments: iterable of (text, color) or (text, color, 'b')."""
    out = []
    for seg in segments:
        text, color = seg[0], seg[1]
        bold = ' class="b"' if len(seg) > 2 and seg[2] == "b" else ""
        out.append(f'<tspan fill="{color}"{bold}>{esc(text)}</tspan>')
    return "".join(out)


def write(name: str, content: str) -> Path:
    ASSETS.mkdir(exist_ok=True)
    path = ASSETS / name
    path.write_text(content, encoding="utf-8", newline="\n")
    return path

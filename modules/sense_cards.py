"""Illustrations for the "how it works" cards (static/cards/c1..c5.svg).

Run ``python -m modules.sense_cards`` to regenerate. Pure SVG, no assets;
CSS animations inside the images still run when used as CSS backgrounds.
"""

from __future__ import annotations

import math
from pathlib import Path

from modules.sense_art import to_light

W, H = 320, 200
MONO = "ui-monospace,Consolas,monospace"


def _frame(body: str, accent: str = "#27e1ff") -> str:
    grid = "".join(
        f'<line x1="{x}" y1="0" x2="{x}" y2="{H}"/>' for x in range(0, W + 1, 32)
    ) + "".join(
        f'<line x1="0" y1="{y}" x2="{W}" y2="{y}"/>' for y in range(0, H + 1, 32)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#101d36"/><stop offset="1" stop-color="#070c18"/></linearGradient>
<radialGradient id="glow" cx="50%" cy="50%" r="55%"><stop offset="0" stop-color="{accent}" stop-opacity=".26"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>
<linearGradient id="vc" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8f7bff"/><stop offset="1" stop-color="#27e1ff"/></linearGradient>
<linearGradient id="mc" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#27e1ff"/><stop offset="1" stop-color="#2af5c0"/></linearGradient>
<filter id="g"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<style>
.pl{{animation:pl 2.4s ease-in-out infinite}}
@keyframes pl{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
.fl{{animation:fl 3.2s ease-in-out infinite}}
@keyframes fl{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-4px)}}}}
.dash{{stroke-dasharray:4 5;animation:dm 1.6s linear infinite}}
@keyframes dm{{to{{stroke-dashoffset:-18}}}}
</style>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<g stroke="#6ebeff" stroke-opacity=".07" stroke-width="1">{grid}</g>
<rect width="{W}" height="{H}" fill="url(#glow)"/>
{body}
</svg>"""


def c1_companion() -> str:
    arcs = "".join(
        f'<path d="M{150 + i * 11} {100 - 18 - i * 8} Q{166 + i * 11} 100 {150 + i * 11} {100 + 18 + i * 8}" '
        f'fill="none" stroke="#27e1ff" stroke-width="2.2" stroke-linecap="round" opacity="{0.9 - i * 0.25}" class="pl" '
        f'style="animation-delay:{i * 0.25}s"/>'
        for i in range(3)
    )
    body = f"""
<g filter="url(#g)">
<circle cx="86" cy="100" r="46" fill="url(#vc)" opacity=".92"/>
<ellipse cx="70" cy="92" rx="5.5" ry="7" fill="#fff"/><ellipse cx="102" cy="92" rx="5.5" ry="7" fill="#fff"/>
<circle cx="71" cy="93" r="2.6" fill="#0b1626"/><circle cx="103" cy="93" r="2.6" fill="#0b1626"/>
<path d="M68 114 Q86 132 104 114" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round"/>
</g>
{arcs}
<g class="fl">
<rect x="196" y="44" width="96" height="40" rx="14" fill="#27e1ff" fill-opacity=".16" stroke="#27e1ff" stroke-opacity=".7"/>
<rect x="208" y="56" width="58" height="5" rx="2.5" fill="#bfefff"/><rect x="208" y="67" width="38" height="5" rx="2.5" fill="#bfefff" opacity=".6"/>
</g>
<g class="fl" style="animation-delay:.8s">
<rect x="176" y="100" width="116" height="40" rx="14" fill="#8f7bff" fill-opacity=".18" stroke="#8f7bff" stroke-opacity=".75"/>
<rect x="188" y="112" width="70" height="5" rx="2.5" fill="#d9d2ff"/><rect x="188" y="123" width="44" height="5" rx="2.5" fill="#d9d2ff" opacity=".6"/>
</g>
<g fill="#2af5c0"><circle class="pl" cx="248" cy="164" r="4"/><circle class="pl" cx="262" cy="164" r="4" style="animation-delay:.3s"/><circle class="pl" cx="276" cy="164" r="4" style="animation-delay:.6s"/></g>
"""
    return _frame(body)


def c2_consent() -> str:
    body = f"""
<g filter="url(#g)">
<path d="M160 34 L214 54 V102 C214 138 190 160 160 172 C130 160 106 138 106 102 V54 Z" fill="#2af5c0" fill-opacity=".10" stroke="url(#mc)" stroke-width="2.6"/>
<polyline points="132,102 153,124 190,80" fill="none" stroke="#2af5c0" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>
</g>
<g>
<rect x="30" y="86" width="58" height="30" rx="15" fill="#2af5c0" fill-opacity=".25" stroke="#2af5c0"/>
<circle cx="73" cy="101" r="11" fill="#2af5c0"/>
<text x="38" y="138" font-family="{MONO}" font-size="9" letter-spacing="1.6" fill="#9fe9ff">YOU CHOOSE</text>
</g>
<g class="fl">
<rect x="226" y="80" width="62" height="30" rx="9" fill="#ff5c7a" fill-opacity=".14" stroke="#ff5c7a" stroke-opacity=".8"/>
<path d="M240 95 H260 M253 88 L261 95 L253 102" fill="none" stroke="#ff8aa0" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
<text x="214" y="128" font-family="{MONO}" font-size="8.5" letter-spacing="1.2" fill="#ffc2cd">LEAVE ANYTIME</text>
</g>
"""
    return _frame(body, "#2af5c0")


def c3_device() -> str:
    dots = ""
    for i in range(20):
        a = i / 20 * 2 * math.pi
        dots += f'<circle cx="{110 + 22 * math.cos(a):.1f}" cy="{84 + 28 * math.sin(a):.1f}" r="1.5" fill="#8ff3ff"/>'
    body = f"""
<g filter="url(#g)">
<rect x="48" y="46" width="124" height="82" rx="8" fill="#0b1626" stroke="#27e1ff" stroke-width="2"/>
<path d="M30 140 H190 L180 128 H40 Z" fill="#27e1ff" fill-opacity=".18" stroke="#27e1ff" stroke-width="1.6"/>
<ellipse cx="110" cy="84" rx="22" ry="28" fill="none" stroke="#27e1ff" stroke-opacity=".8"/>
{dots}
<circle cx="102" cy="78" r="2.4" fill="#2af5c0"/><circle cx="118" cy="78" r="2.4" fill="#2af5c0"/>
<path d="M102 96 Q110 102 118 96" fill="none" stroke="#2af5c0" stroke-width="1.8" stroke-linecap="round"/>
<rect x="80" y="36" width="60" height="11" rx="4" fill="#2af5c0" fill-opacity=".9"/>
</g>
<text x="86" y="44.5" font-family="{MONO}" font-size="7" letter-spacing="1.2" fill="#04121c">ON-DEVICE</text>
<path d="M176 88 C206 88 206 62 232 62" fill="none" stroke="#27e1ff" stroke-width="1.6" class="dash"/>
<g font-family="{MONO}" font-size="8.5" fill="#bfefff">
<rect x="186" y="96" width="34" height="14" rx="5" fill="#27e1ff" fill-opacity=".15" stroke="#27e1ff" stroke-opacity=".6"/><text x="192" y="106">0.42</text>
<rect x="200" y="116" width="34" height="14" rx="5" fill="#27e1ff" fill-opacity=".15" stroke="#27e1ff" stroke-opacity=".6"/><text x="206" y="126">-3°</text>
</g>
<path d="M240 70 a16 16 0 0 1 4 -31 a20 20 0 0 1 38 4 a14 14 0 0 1 2 27 Z" fill="#8f7bff" fill-opacity=".18" stroke="#8f7bff" stroke-opacity=".8" stroke-width="1.6"/>
<g transform="translate(176 140)">
<rect x="0" y="0" width="34" height="24" rx="5" fill="#ff5c7a" fill-opacity=".12" stroke="#ff5c7a" stroke-opacity=".85"/>
<path d="M24 12 L36 5 V19 Z" fill="#ff8aa0" opacity=".8"/><circle cx="12" cy="12" r="5" fill="none" stroke="#ff8aa0" stroke-width="1.6"/>
<line x1="-4" y1="-4" x2="40" y2="28" stroke="#ff5c7a" stroke-width="3" stroke-linecap="round"/>
</g>
"""
    return _frame(body)


def c4_baseline() -> str:
    pts = [(30, 118), (62, 108), (94, 120), (126, 104), (158, 116), (190, 106), (222, 114), (254, 70), (290, 56)]
    path = "M" + " L".join(f"{x} {y}" for x, y in pts)
    body = f"""
<rect x="24" y="94" width="272" height="36" rx="10" fill="#27e1ff" fill-opacity=".07" stroke="#27e1ff" stroke-opacity=".5" stroke-dasharray="4 5"/>
<text x="30" y="148" font-family="{MONO}" font-size="9" letter-spacing="1.6" fill="#7fdcff">YOUR BASELINE</text>
<g filter="url(#g)">
<path d="{path}" fill="none" stroke="url(#mc)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
</g>
<g fill="#8ff3ff">{"".join(f'<circle cx="{x}" cy="{y}" r="2.8"/>' for x, y in pts[:-2])}</g>
<circle cx="254" cy="70" r="5" fill="#ffb84d"/><circle cx="290" cy="56" r="7" fill="none" stroke="#ffb84d" stroke-width="2" class="pl"/>
<circle cx="290" cy="56" r="3.4" fill="#ffb84d"/>
<text x="196" y="44" font-family="{MONO}" font-size="9" letter-spacing="1.6" fill="#ffd27f">CHANGE vs YOU</text>
<line x1="24" y1="170" x2="296" y2="170" stroke="#6ebeff" stroke-opacity=".25"/>
<text x="24" y="186" font-family="{MONO}" font-size="8.5" letter-spacing="1.4" fill="#5d718f">WEEK 1</text>
<text x="262" y="186" font-family="{MONO}" font-size="8.5" letter-spacing="1.4" fill="#5d718f">NOW</text>
"""
    return _frame(body)


def c5_note() -> str:
    def poly(r: float, vals: list[float] | None = None) -> str:
        pts = []
        for i in range(8):
            a = -math.pi / 2 + i * math.pi / 4
            k = r if vals is None else r * vals[i]
            pts.append(f"{236 + k * math.cos(a):.1f},{98 + k * math.sin(a):.1f}")
        return " ".join(pts)

    rings = "".join(
        f'<polygon points="{poly(r)}" fill="none" stroke="#6ebeff" stroke-opacity="{0.35 - i * 0.07}"/>'
        for i, r in enumerate((24, 40, 56))
    )
    vals = [0.5, 0.7, 0.45, 0.8, 0.55, 0.65, 0.4, 0.6]
    lines = "".join(
        f'<rect x="76" y="{70 + i * 16}" width="{66 - (i % 3) * 14}" height="5" rx="2.5" fill="#d9d2ff" opacity="{0.9 - i * 0.1:.2f}"/>'
        for i in range(5)
    )
    body = f"""
<g filter="url(#g)">
<rect x="58" y="34" width="102" height="132" rx="10" fill="#0b1626" stroke="url(#vc)" stroke-width="2"/>
<rect x="72" y="48" width="38" height="8" rx="4" fill="#27e1ff"/>
{lines}
<circle cx="140" cy="148" r="9" fill="#2af5c0" fill-opacity=".25" stroke="#2af5c0"/>
<polyline points="135,148 139,152 146,144" fill="none" stroke="#2af5c0" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
</g>
{rings}
<polygon points="{poly(56, vals)}" fill="#27e1ff" fill-opacity=".22" stroke="#27e1ff" stroke-width="2"/>
<g stroke="#6ebeff" stroke-opacity=".3">{"".join(f'<line x1="236" y1="98" x2="{236 + 56 * math.cos(-math.pi / 2 + i * math.pi / 4):.1f}" y2="{98 + 56 * math.sin(-math.pi / 2 + i * math.pi / 4):.1f}"/>' for i in range(8))}</g>
<g fill="#8f7bff"><circle cx="192" cy="168" r="6"/><path d="M182 184 a10 10 0 0 1 20 0 Z"/></g>
<g fill="#2af5c0"><circle cx="222" cy="168" r="6"/><path d="M212 184 a10 10 0 0 1 20 0 Z"/></g>
<text x="240" y="178" font-family="{MONO}" font-size="7.5" letter-spacing="1" fill="#9fe9ff">NO DIAGNOSIS</text>
"""
    return _frame(body, "#8f7bff")


CARDS = {
    "c1": c1_companion,
    "c2": c2_consent,
    "c3": c3_device,
    "c4": c4_baseline,
    "c5": c5_note,
}

if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent.parent / "static" / "cards"
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, fn in CARDS.items():
        (out_dir / f"{name}.svg").write_text(to_light(fn()), encoding="utf-8")
        print("wrote", out_dir / f"{name}.svg")

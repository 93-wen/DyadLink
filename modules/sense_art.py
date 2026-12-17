"""Procedurally generated hero artwork: a wireframe face mesh + voice waveform.

Pure Python, no assets. Run ``python -m modules.sense_art`` to regenerate
``static/sense_hero.svg`` (served at ``app/static/`` and used as a CSS
background, where the embedded CSS animations still run).
"""

from __future__ import annotations

import math
import random

_CX, _CY = 200.0, 196.0


def _face_points() -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    """Return (all points, key points)."""
    pts: list[tuple[float, float]] = []
    key: list[tuple[float, float]] = []

    # face oval
    for i in range(34):
        t = 2 * math.pi * i / 34
        s, c = math.sin(t), math.cos(t)
        narrow = 1.0 - 0.30 * (max(0.0, -c) ** 2)
        pts.append((_CX + 104 * s * narrow, _CY - 8 - 138 * c))

    # brows
    for side in (-1, 1):
        for i in range(6):
            u = i / 5
            x = _CX + side * (26 + 52 * u)
            y = _CY - 46 - 12 * math.sin(math.pi * (0.15 + 0.7 * u))
            pts.append((x, y))

    # eyes (outline + pupil)
    for side in (-1, 1):
        ex, ey = _CX + side * 44, _CY - 20
        for i in range(10):
            t = 2 * math.pi * i / 10
            p = (ex + 21 * math.cos(t), ey + 8 * math.sin(t))
            pts.append(p)
            key.append(p)
        pts.append((ex, ey))
        key.append((ex, ey))

    # nose
    for i in range(6):
        pts.append((_CX + (i % 2) * 1.2, _CY - 18 + i * 9.5))
    for dx, dy in ((-16, 38), (-8, 44), (0, 46), (8, 44), (16, 38)):
        pts.append((_CX + dx, _CY + dy))

    # lips
    for i in range(16):
        t = 2 * math.pi * i / 16
        p = (_CX + 38 * math.cos(t), _CY + 80 + 14 * math.sin(t))
        pts.append(p)
        key.append(p)
    for i in range(10):
        t = 2 * math.pi * i / 10
        pts.append((_CX + 27 * math.cos(t), _CY + 80 + 4.5 * math.sin(t)))

    # interior fill (jittered grid inside the face ellipse)
    rnd = random.Random(7)
    for gy in range(-130, 150, 20):
        for gx in range(-96, 100, 20):
            x = _CX + gx + rnd.uniform(-5, 5)
            y = _CY - 8 + gy + rnd.uniform(-5, 5)
            nx, ny = (x - _CX) / 98.0, (y - (_CY - 8)) / 128.0
            if nx * nx + ny * ny > 0.78:
                continue
            if any(math.hypot(x - px, y - py) < 13 for px, py in pts):
                continue
            pts.append((x, y))
    return pts, key


def _edges(pts: list[tuple[float, float]]) -> list[tuple[int, int]]:
    seen: set[tuple[int, int]] = set()
    for i, (x, y) in enumerate(pts):
        near = sorted(
            (math.hypot(x - qx, y - qy), j)
            for j, (qx, qy) in enumerate(pts)
            if j != i
        )[:3]
        for d, j in near:
            if d < 46:
                seen.add((min(i, j), max(i, j)))
    return sorted(seen)


_LIGHT_MAP = [('#101d36', '#ffffff'), ('#070c18', '#e3edff'), ('#27e1ff', '#2563ff'), ('#bfefff', '#2563ff'), ('#8ff3ff', '#2563ff'), ('#9fe9ff', '#1d4ed8'), ('#7fdcff', '#1d4ed8'), ('#2af5c0', '#10b981'), ('#04121c', '#ffffff'), ('#8f7bff', '#7c5cff'), ('#d9d2ff', '#7c5cff'), ('#0b1626', '#ffffff'), ('#ff5c7a', '#ef4455'), ('#ff8aa0', '#ef4455'), ('#ffc2cd', '#b3202f'), ('#ffb84d', '#f59e0b'), ('#ffd27f', '#b45309'), ('#5d718f', '#7c8aa5'), ('#6ebeff', '#2563ff')]

def to_light(svg: str) -> str:
    """Recolour dark-theme artwork for the light UI."""
    for old, new in _LIGHT_MAP:
        svg = svg.replace(old, new)
    return svg


def _build_svg() -> str:
    pts, key = _face_points()
    edges = _edges(pts)
    lines = "".join(
        f'<line x1="{pts[a][0]:.1f}" y1="{pts[a][1]:.1f}" '
        f'x2="{pts[b][0]:.1f}" y2="{pts[b][1]:.1f}"/>'
        for a, b in edges
    )
    dots = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.5"/>' for x, y in pts
    )
    keys = "".join(
        f'<circle class="k" cx="{x:.1f}" cy="{y:.1f}" r="1.9" '
        f'style="animation-delay:{(i % 9) * 0.22:.2f}s"/>'
        for i, (x, y) in enumerate(key)
    )
    bars = ""
    for i in range(44):
        x = 52 + i * 7.1
        amp = 5 + 24 * abs(math.sin(i * 0.43) * math.cos(i * 0.17))
        bars += (
            f'<rect class="b" x="{x:.1f}" y="{360 - amp / 2:.1f}" width="3.6" '
            f'height="{amp:.1f}" rx="1.8" '
            f'style="animation-delay:{(i % 13) * 0.09:.2f}s;'
            f'transform-origin:{x + 1.8:.1f}px 360px"/>'
        )
    corners = ""
    for sx, sy, dx, dy in ((70, 34, 1, 1), (330, 34, -1, 1), (70, 322, 1, -1), (330, 322, -1, -1)):
        corners += (
            f'<path d="M{sx} {sy + 18 * dy} V{sy} H{sx + 18 * dx}" '
            f'fill="none" stroke="#27e1ff" stroke-width="1.6" opacity=".85"/>'
        )

    def label(x, y, text, ax, ay):
        return (
            f'<line x1="{ax}" y1="{ay}" x2="{x}" y2="{y}" stroke="#27e1ff" '
            f'stroke-width=".7" opacity=".55" stroke-dasharray="2 3"/>'
            f'<text x="{x + (4 if x > 200 else -4)}" y="{y + 3}" '
            f'text-anchor="{"start" if x > 200 else "end"}" '
            f'font-family="ui-monospace,Consolas,monospace" font-size="8.5" '
            f'letter-spacing="1.2" fill="#9fe9ff">{text}</text>'
        )

    labels = (
        label(318, 78, "FACE MESH 478", 292, 100)
        + label(332, 150, "GAZE · BLINK", 262, 176)
        + label(82, 136, "HEAD POSE", 136, 150)
        + label(330, 256, "JAW · MOUTH", 244, 276)
        + label(86, 262, "EXPRESSION", 150, 276)
        + label(296, 384, "VOICE RHYTHM", 290, 372)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
<defs>
<radialGradient id="g" cx="50%" cy="46%" r="55%">
<stop offset="0" stop-color="#27e1ff" stop-opacity=".14"/>
<stop offset=".6" stop-color="#8f7bff" stop-opacity=".07"/>
<stop offset="1" stop-color="#000" stop-opacity="0"/>
</radialGradient>
<linearGradient id="scan" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#27e1ff" stop-opacity="0"/>
<stop offset=".5" stop-color="#27e1ff" stop-opacity=".30"/>
<stop offset="1" stop-color="#27e1ff" stop-opacity="0"/>
</linearGradient>
<clipPath id="face"><ellipse cx="{_CX}" cy="{_CY - 8}" rx="112" ry="150"/></clipPath>
<filter id="glow"><feGaussianBlur stdDeviation="2.2" result="b"/>
<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<style>
.m line{{stroke:#27e1ff;stroke-width:.55;opacity:.34}}
.d circle{{fill:#8ff3ff;opacity:.8}}
.k{{fill:#2af5c0;animation:p 2.4s ease-in-out infinite}}
@keyframes p{{0%,100%{{opacity:.95;r:1.9}}50%{{opacity:.3;r:2.8}}}}
.b{{fill:url(#bar);animation:w 1.3s ease-in-out infinite;transform-box:fill-box}}
@keyframes w{{0%,100%{{transform:scaleY(.35)}}50%{{transform:scaleY(1.25)}}}}
.s{{animation:sc 3.6s linear infinite}}
@keyframes sc{{0%{{transform:translateY(-170px)}}100%{{transform:translateY(190px)}}}}
.ring{{transform-origin:200px 196px;animation:rot 26s linear infinite}}
@keyframes rot{{to{{transform:rotate(360deg)}}}}
</style>
<linearGradient id="bar" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#2af5c0"/><stop offset="1" stop-color="#27e1ff"/>
</linearGradient>
<rect width="400" height="400" fill="url(#g)"/>
<g class="ring" opacity=".5" fill="none" stroke="#27e1ff" stroke-width=".8">
<circle cx="{_CX}" cy="{_CY}" r="178" stroke-dasharray="3 9"/>
<circle cx="{_CX}" cy="{_CY}" r="164" stroke="#8f7bff" stroke-dasharray="40 14" opacity=".7"/>
</g>
<g filter="url(#glow)">
<g class="m">{lines}</g>
<g class="d">{dots}</g>
<g>{keys}</g>
</g>
<g clip-path="url(#face)"><rect class="s" x="80" y="196" width="240" height="18" fill="url(#scan)"/></g>
{corners}
{labels}
{bars}
</svg>"""


SVG = to_light(_build_svg())

if __name__ == "__main__":
    from pathlib import Path

    out = Path(__file__).resolve().parent.parent / "static" / "sense_hero.svg"
    out.write_text(SVG, encoding="utf-8")
    print(f"wrote {out} ({len(SVG) // 1024} KB)")

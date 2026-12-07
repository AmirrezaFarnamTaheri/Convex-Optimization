#!/usr/bin/env python3
"""Generate lightweight, semantically specific SVG teaching figures."""
from __future__ import annotations

import argparse
import html
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data" / "generated-figures.json"
OUT = ROOT / "static" / "assets" / "generated"

BG = "#0d1117"
PANEL = "#151b23"
GRID = "#30363d"
TEXT = "#e6edf3"
MUTED = "#9da7b3"
BLUE = "#58a6ff"
MAGENTA = "#d2a8ff"
GREEN = "#56d364"
AMBER = "#e3b341"
RED = "#ff7b72"


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def wrap(text: str, width: int = 68) -> list[str]:
    words = text.replace("$", "").split()
    lines: list[str] = []
    current: list[str] = []
    length = 0
    for word in words:
        if current and length + len(word) + 1 > width:
            lines.append(" ".join(current))
            current, length = [word], len(word)
        else:
            current.append(word)
            length += len(word) + (1 if length else 0)
    if current:
        lines.append(" ".join(current))
    return lines[:3]


def axes() -> str:
    return (
        '<line x1="90" y1="350" x2="730" y2="350" stroke="#6e7681" stroke-width="1.5" marker-end="url(#arrow-muted)"/>'
        '<line x1="150" y1="385" x2="150" y2="90" stroke="#6e7681" stroke-width="1.5" marker-end="url(#arrow-muted)"/>'
        '<text x="735" y="370" fill="#8b949e" font-size="14">x</text>'
        '<text x="132" y="86" fill="#8b949e" font-size="14">y</text>'
    )


def arrow(x1, y1, x2, y2, color=BLUE, label="") -> str:
    out = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="3" marker-end="url(#arrow)"/>'
    if label:
        out += f'<text x="{(x1+x2)/2}" y="{(y1+y2)/2-8}" fill="{color}" font-size="15" text-anchor="middle">{esc(label)}</text>'
    return out


def label(x, y, value, color=TEXT, size=14, anchor="middle", weight=None) -> str:
    bold = f' font-weight="{weight}"' if weight else ""
    return (
        f'<text x="{x:.0f}" y="{y:.0f}" fill="{color}" font-size="{size}" '
        f'text-anchor="{anchor}"{bold}>{esc(value)}</text>'
    )


def marker(x, y, color=GREEN, r=7, hollow=False) -> str:
    fill = BG if hollow else color
    return (
        f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{fill}" '
        f'stroke="{color}" stroke-width="2.5"/>'
    )


def segment(x1, y1, x2, y2, color=BLUE, width=3, dash=None, head=False, opacity=None) -> str:
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    if opacity is not None:
        extra += f' opacity="{opacity}"'
    head_attr = ' marker-end="url(#arrow)"' if head else ""
    return (
        f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{color}" '
        f'stroke-width="{width}"{extra}{head_attr}/>'
    )


def polygon(points, fill="none", stroke=BLUE, width=3, dash=None, opacity=None) -> str:
    pts = " ".join(f"{x:.0f},{y:.0f}" for x, y in points)
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    if opacity is not None:
        extra += f' opacity="{opacity}"'
    return f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"{extra}/>'


def curve(points, color=BLUE, width=3, dash=None, head=False, fill="none") -> str:
    pts = " ".join(f"{x:.0f},{y:.0f}" for x, y in points)
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    head_attr = ' marker-end="url(#arrow)"' if head else ""
    return f'<polyline points="{pts}" fill="{fill}" stroke="{color}" stroke-width="{width}"{extra}{head_attr}/>'


def frame(x, y, w, h, caption="", caption_color=MUTED) -> str:
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{BG}" stroke="{GRID}" stroke-width="1.5"/>'
    if caption:
        out += label(x + w / 2, y + 24, caption, caption_color, 14)
    return out


def graph(fn, x0, x1, y0, y1, box, steps=64):
    """Sample fn on the interval [x0, x1] and map it into the pixel box (left, top, right, bottom)."""
    left, top, right, bottom = box
    points = []
    for i in range(steps + 1):
        x = x0 + (x1 - x0) * i / steps
        py = bottom - (fn(x) - y0) / (y1 - y0) * (bottom - top)
        points.append((left + (x - x0) / (x1 - x0) * (right - left), py))
    return points


def project_onto_line(px, py, ox, oy, dx, dy):
    """Project the pixel point (px, py) onto the line through (ox, oy) with direction (dx, dy)."""
    t = ((px - ox) * dx + (py - oy) * dy) / (dx * dx + dy * dy)
    return ox + t * dx, oy + t * dy


def right_angle(cx, cy, ax, ay, bx, by, color=TEXT, size=15) -> str:
    """Right-angle tick at (cx, cy) between the unit directions (ax, ay) and (bx, by)."""
    p1 = (cx + size * ax, cy + size * ay)
    p2 = (cx + size * (ax + bx), cy + size * (ay + by))
    p3 = (cx + size * bx, cy + size * by)
    return curve([p1, p2, p3], color, 2)
def four_subspaces() -> str:
    return """
    <rect x="90" y="105" width="270" height="255" rx="12" fill="#58a6ff10" stroke="#58a6ff" stroke-width="2"/>
    <rect x="460" y="105" width="270" height="255" rx="12" fill="#d2a8ff10" stroke="#d2a8ff" stroke-width="2"/>
    <text x="225" y="135" fill="#58a6ff" font-size="17" text-anchor="middle">domain R^n</text>
    <text x="595" y="135" fill="#d2a8ff" font-size="17" text-anchor="middle">codomain R^m</text>
    <rect x="115" y="160" width="220" height="72" rx="9" fill="#56d36420" stroke="#56d364" stroke-width="2"/>
    <rect x="115" y="260" width="220" height="72" rx="9" fill="#e3b34120" stroke="#e3b341" stroke-width="2"/>
    <text x="225" y="190" fill="#56d364" font-size="17" text-anchor="middle">R(A^T)</text>
    <text x="225" y="214" fill="#9da7b3" font-size="13" text-anchor="middle">= N(A)^perp</text>
    <text x="225" y="303" fill="#e3b341" font-size="17" text-anchor="middle">N(A)</text>
    <rect x="485" y="160" width="220" height="72" rx="9" fill="#56d36420" stroke="#56d364" stroke-width="2"/>
    <rect x="485" y="260" width="220" height="72" rx="9" fill="#e3b34120" stroke="#e3b341" stroke-width="2"/>
    <text x="595" y="190" fill="#56d364" font-size="17" text-anchor="middle">R(A)</text>
    <text x="595" y="214" fill="#9da7b3" font-size="13" text-anchor="middle">= N(A^T)^perp</text>
    <text x="595" y="303" fill="#e3b341" font-size="17" text-anchor="middle">N(A^T)</text>
    <line x1="335" y1="188" x2="485" y2="188" stroke="#58a6ff" stroke-width="3" marker-end="url(#arrow)"/>
    <text x="410" y="174" fill="#58a6ff" font-size="15" text-anchor="middle">A</text>
    <line x1="485" y1="218" x2="335" y2="218" stroke="#d2a8ff" stroke-width="3" marker-end="url(#arrow)"/>
    <text x="410" y="242" fill="#d2a8ff" font-size="15" text-anchor="middle">A^T</text>
    <line x1="335" y1="296" x2="405" y2="296" stroke="#e3b341" stroke-width="2" marker-end="url(#arrow-muted)"/>
    <text x="410" y="318" fill="#9da7b3" font-size="13" text-anchor="middle">A maps N(A) to 0</text>
    <text x="225" y="390" fill="#9da7b3" font-size="14" text-anchor="middle">R(A^T) orthogonal to N(A)</text>
    <text x="595" y="390" fill="#9da7b3" font-size="14" text-anchor="middle">R(A) orthogonal to N(A^T)</text>
    """



def determinant_scene(kind: str) -> str:
    if "column-dependence" in kind:
        return axes() + """
        <polygon points="245,305 430,305 535,205 350,205" fill="#58a6ff22" stroke="#58a6ff" stroke-width="3"/>
        <polygon points="245,305 515,305 555,285 285,285" fill="#ff7b7222" stroke="#ff7b72" stroke-width="3"/>
        <text x="390" y="180" fill="#58a6ff" font-size="16" text-anchor="middle">independent columns: area > 0</text>
        <text x="400" y="340" fill="#ff7b72" font-size="16" text-anchor="middle">columns align: area -> 0, det(A) -> 0</text>
        """
    if "area-orientation" in kind:
        return determinant_orientation_scene()
    return determinant_scaling_scene()


def eigen_scene(kind: str) -> str:
    if "trace" in kind:
        return """
        <line x1="150" y1="340" x2="700" y2="340" stroke="#6e7681" stroke-width="2"/>
        <rect x="220" y="180" width="95" height="160" fill="#58a6ff33" stroke="#58a6ff" stroke-width="3"/>
        <rect x="350" y="245" width="95" height="95" fill="#d2a8ff33" stroke="#d2a8ff" stroke-width="3"/>
        <text x="267" y="168" fill="#58a6ff" font-size="16" text-anchor="middle">lambda1=3</text>
        <text x="397" y="233" fill="#d2a8ff" font-size="16" text-anchor="middle">lambda2=2</text>
        <path d="M205 145 H460" stroke="#56d364" stroke-width="3"/><path d="M205 140 v10 M460 140 v10" stroke="#56d364" stroke-width="3"/>
        <text x="332" y="125" fill="#56d364" font-size="17" text-anchor="middle">trace = lambda1 + lambda2 = 5</text>
        <ellipse cx="610" cy="260" rx="105" ry="46" transform="rotate(-18 610 260)" fill="#e3b34118" stroke="#e3b341" stroke-width="3"/>
        <line x1="510" y1="292" x2="710" y2="228" stroke="#58a6ff" stroke-width="2"/><line x1="595" y1="218" x2="625" y2="302" stroke="#d2a8ff" stroke-width="2"/>
        """
    if kind == "diagonalization-eigenbasis":
        return eigenbasis_scene()
    if kind == "operator-norm-geometry":
        return operator_norm_scene()
    if kind == "conditioning-geometry":
        return conditioning_scene()
    if kind == "zig-zag-ill-conditioning":
        return zigzag_scene()
    return axes() + '<circle cx="300" cy="260" r="72" fill="#58a6ff18" stroke="#58a6ff" stroke-width="3"/>' + arrow(390, 260, 470, 260, GREEN, "A") + '<ellipse cx="585" cy="260" rx="120" ry="48" fill="#d2a8ff18" stroke="#d2a8ff" stroke-width="3" transform="rotate(-18 585 260)"/>' + arrow(585, 260, 688, 226, AMBER, "sigma1") + arrow(585, 260, 565, 311, RED, "sigma2")


def norm_balls() -> str:
    return axes() + """
    <polygon points="260,275 330,205 400,275 330,345" fill="#d2a8ff18" stroke="#d2a8ff" stroke-width="3"/>
    <circle cx="515" cy="275" r="70" fill="#58a6ff18" stroke="#58a6ff" stroke-width="3"/>
    <rect x="620" y="205" width="140" height="140" fill="#56d36418" stroke="#56d364" stroke-width="3"/>
    <text x="330" y="380" fill="#d2a8ff" font-size="16" text-anchor="middle">l1</text><text x="515" y="380" fill="#58a6ff" font-size="16" text-anchor="middle">l2</text><text x="690" y="380" fill="#56d364" font-size="16" text-anchor="middle">l-infinity</text>
    """


def support_norms() -> str:
    return """
    <text x="410" y="95" fill="#9da7b3" font-size="15" text-anchor="middle">max_{||x||&lt;=1} u^T x = ||u||_*</text>
    <g transform="translate(85,125)"><polygon points="120,0 240,120 120,240 0,120" fill="#58a6ff18" stroke="#58a6ff" stroke-width="3"/><line x1="185" y1="65" x2="295" y2="175" stroke="#e3b341" stroke-width="3" stroke-dasharray="8 5"/><circle cx="240" cy="120" r="6" fill="#56d364"/><text x="120" y="275" fill="#58a6ff" font-size="15" text-anchor="middle">l1 ball, l-infinity dual</text></g>
    <g transform="translate(470,125)"><rect x="0" y="0" width="240" height="240" fill="#d2a8ff18" stroke="#d2a8ff" stroke-width="3"/><line x1="205" y1="-35" x2="285" y2="45" stroke="#e3b341" stroke-width="3" stroke-dasharray="8 5"/><circle cx="240" cy="0" r="6" fill="#56d364"/><text x="120" y="275" fill="#d2a8ff" font-size="15" text-anchor="middle">l-infinity ball, l1 dual</text></g>
    """


def gram_schmidt() -> str:
    return axes() + """
    <line x1="220" y1="330" x2="600" y2="330" stroke="#6e7681" stroke-width="2"/>
    <line x1="220" y1="330" x2="515" y2="185" stroke="#d2a8ff" stroke-width="4" marker-end="url(#arrow)"/>
    <text x="510" y="170" fill="#d2a8ff" font-size="16">v2</text>
    <line x1="220" y1="330" x2="560" y2="330" stroke="#58a6ff" stroke-width="4" marker-end="url(#arrow)"/>
    <text x="555" y="352" fill="#58a6ff" font-size="16">q1</text>
    <line x1="220" y1="330" x2="515" y2="330" stroke="#56d364" stroke-width="5"/><text x="390" y="315" fill="#56d364" font-size="14">proj_q1(v2)</text>
    <line x1="515" y1="330" x2="515" y2="185" stroke="#e3b341" stroke-width="4" marker-end="url(#arrow)"/><text x="530" y="255" fill="#e3b341" font-size="15">u2 = v2 - projection</text>
    <path d="M495 330 v-20 h20" fill="none" stroke="#e6edf3" stroke-width="2"/>
    """


def projection_scene(kind: str) -> str:
    if kind == "least-squares-orthogonal-projection":
        return least_squares_projection_scene()
    if kind == "projection-onto-affine-set":
        return affine_projection_scene()
    return orthonormal_coordinates_scene()


def schur_scene() -> str:
    return """
    <g transform="translate(150,130)"><rect width="500" height="230" rx="10" fill="#151b23" stroke="#6e7681" stroke-width="3"/>
    <rect x="20" y="20" width="205" height="85" fill="#58a6ff22" stroke="#58a6ff" stroke-width="2"/><text x="122" y="70" fill="#58a6ff" font-size="26" text-anchor="middle">A</text>
    <rect x="275" y="20" width="205" height="85" fill="#d2a8ff22" stroke="#d2a8ff" stroke-width="2"/><text x="377" y="70" fill="#d2a8ff" font-size="26" text-anchor="middle">B</text>
    <rect x="20" y="125" width="205" height="85" fill="#d2a8ff22" stroke="#d2a8ff" stroke-width="2"/><text x="122" y="175" fill="#d2a8ff" font-size="26" text-anchor="middle">B^T</text>
    <rect x="275" y="125" width="205" height="85" fill="#56d36422" stroke="#56d364" stroke-width="2"/><text x="377" y="175" fill="#56d364" font-size="19" text-anchor="middle">C - B^T A^-1 B</text></g>
    <text x="400" y="405" fill="#9da7b3" font-size="14" text-anchor="middle">eliminating the A block leaves the Schur complement</text>
    """


def set_scene(kind: str) -> str:
    if kind == "convex-vs-nonconvex":
        return """
        <path d="M120 300 C120 170 300 120 340 240 C300 210 250 250 280 330 C200 370 130 355 120 300Z" fill="#ff7b7220" stroke="#ff7b72" stroke-width="3"/><circle cx="160" cy="250" r="6" fill="#e6edf3"/><circle cx="300" cy="290" r="6" fill="#e6edf3"/><line x1="160" y1="250" x2="300" y2="290" stroke="#ff7b72" stroke-width="3"/>
        <ellipse cx="610" cy="260" rx="120" ry="95" fill="#56d36420" stroke="#56d364" stroke-width="3"/><circle cx="555" cy="215" r="6" fill="#e6edf3"/><circle cx="665" cy="305" r="6" fill="#e6edf3"/><line x1="555" y1="215" x2="665" y2="305" stroke="#56d364" stroke-width="3"/><text x="230" y="395" fill="#ff7b72" font-size="15" text-anchor="middle">segment exits the set</text><text x="610" y="395" fill="#56d364" font-size="15" text-anchor="middle">every segment stays inside</text>
        """
    if kind == "convex-intersection":
        return """
        <circle cx="355" cy="250" r="135" fill="#58a6ff24" stroke="#58a6ff" stroke-width="3"/><circle cx="485" cy="250" r="135" fill="#e3b34124" stroke="#e3b341" stroke-width="3"/>
        <path d="M420 130 A135 135 0 0 1 420 370 A135 135 0 0 1 420 130 Z" fill="#56d36455" stroke="#56d364" stroke-width="3"/>
        <circle cx="390" cy="205" r="6" fill="#e6edf3"/><circle cx="450" cy="295" r="6" fill="#e6edf3"/><line x1="390" y1="205" x2="450" y2="295" stroke="#e6edf3" stroke-width="2"/>
        <text x="420" y="405" fill="#56d364" font-size="15" text-anchor="middle">the segment stays in both sets, so it stays in their intersection</text>
        """
    if kind == "caratheodory":
        pts = [(220,290),(280,170),(355,330),(430,145),(520,260),(610,190),(650,330)]
        circles = ''.join(f'<circle cx="{x}" cy="{y}" r="6" fill="#9da7b3"/>' for x,y in pts)
        return f'<polygon points="280,170 520,260 355,330" fill="#d2a8ff30" stroke="#d2a8ff" stroke-width="3"/>{circles}<circle cx="392" cy="255" r="8" fill="#56d364"/><text x="392" y="240" fill="#56d364" font-size="15" text-anchor="middle">x</text><text x="410" y="395" fill="#9da7b3" font-size="15" text-anchor="middle">R^2: three source points suffice for one convex combination</text>'
    if kind == "affine-subspace":
        return axes() + '<line x1="200" y1="335" x2="690" y2="190" stroke="#6e7681" stroke-width="3"/><line x1="200" y1="275" x2="690" y2="130" stroke="#ff7b72" stroke-width="5"/><circle cx="150" cy="350" r="5" fill="#e6edf3"/>' + arrow(300,305,300,245,GREEN,"x0") + '<text x="620" y="210" fill="#9da7b3" font-size="14">V through origin</text><text x="620" y="125" fill="#ff7b72" font-size="14">x0+V</text>'
    if kind == "convex-hull":
        return convex_hull_scene()
    if kind == "polyhedron-construction":
        return polyhedron_halfspaces_scene()
    if kind == "trig-poly-intersection":
        return trig_polynomial_set_scene()
    if kind == "gonzo-shape":
        return infinite_halfspaces_scene()
    # generic convex-set fallback for names without their own scene
    scene = axes() + '<polygon points="230,315 270,190 390,155 465,230 425,335 310,355" fill="#58a6ff22" stroke="#58a6ff" stroke-width="3"/>'
    scene += '<g fill="#e6edf3">' + ''.join(f'<circle cx="{x}" cy="{y}" r="5"/>' for x, y in [(250, 305), (290, 225), (342, 275), (390, 174), (420, 270), (365, 330)]) + '</g>'
    if "hull-nonconvex" in kind:
        scene += '<path d="M520 190 C650 130 720 250 610 300 C560 325 545 275 595 250 C635 230 620 195 570 215Z" fill="#ff7b7220" stroke="#ff7b72" stroke-width="3"/><path d="M520 190 C650 130 720 250 610 300 C560 325 520 275 520 190Z" fill="#56d36420" stroke="#56d364" stroke-width="2" stroke-dasharray="5 4"/>'
    return scene


def ellipsoid_axes() -> str:
    return axes() + """
    <ellipse cx="475" cy="245" rx="190" ry="78" transform="rotate(-25 475 245)" fill="#58a6ff18" stroke="#58a6ff" stroke-width="3"/>
    <line x1="300" y1="327" x2="650" y2="163" stroke="#56d364" stroke-width="3" marker-end="url(#arrow)"/><line x1="442" y1="174" x2="508" y2="316" stroke="#d2a8ff" stroke-width="3" marker-end="url(#arrow)"/>
    <text x="637" y="150" fill="#56d364" font-size="14">e1, sqrt(lambda1)</text><text x="520" y="315" fill="#d2a8ff" font-size="14">e2, sqrt(lambda2)</text>
    <text x="475" y="110" fill="#9da7b3" font-size="14" text-anchor="middle">{x : x^T P^-1 x &lt;= 1},  P e_i = lambda_i e_i</text>
    """


def psd_cone() -> str:
    return """
    <text x="410" y="105" fill="#9da7b3" font-size="14" text-anchor="middle">2x2 PSD matrices are linearly isomorphic to a Lorentz cone</text>
    <path d="M410 140 L245 345 Q410 405 575 345 Z" fill="#58a6ff20" stroke="#58a6ff" stroke-width="3"/><ellipse cx="410" cy="345" rx="165" ry="38" fill="#58a6ff16" stroke="#58a6ff" stroke-width="2"/>
    <line x1="410" y1="345" x2="410" y2="135" stroke="#56d364" stroke-width="3" marker-end="url(#arrow)"/><text x="425" y="160" fill="#56d364" font-size="14">t=(a+c)/sqrt(2)</text>
    <line x1="410" y1="345" x2="610" y2="345" stroke="#d2a8ff" stroke-width="2" marker-end="url(#arrow)"/><text x="615" y="365" fill="#d2a8ff" font-size="13">x=(a-c)/sqrt(2)</text>
    <line x1="410" y1="345" x2="300" y2="385" stroke="#e3b341" stroke-width="2" marker-end="url(#arrow)"/><text x="240" y="410" fill="#e3b341" font-size="13">y=sqrt(2)b</text>
    <text x="410" y="430" fill="#e6edf3" font-size="15" text-anchor="middle">[[a,b],[b,c]] PSD iff t &gt;= sqrt(x^2+y^2)</text>
    """


def spectrahedron() -> str:
    return """
    <path d="M190 355 L380 120 L570 355 Z" fill="#58a6ff14" stroke="#58a6ff" stroke-width="3"/><ellipse cx="380" cy="355" rx="190" ry="34" fill="none" stroke="#58a6ff" stroke-width="2"/>
    <polygon points="250,285 520,215 625,300 355,370" fill="#d2a8ff18" stroke="#d2a8ff" stroke-width="3"/>
    <path d="M302 272 C355 248 443 235 522 244 C548 253 554 275 524 294 C450 319 354 323 298 304 Z" fill="#56d36433" stroke="#56d364" stroke-width="4"/>
    <text x="610" y="205" fill="#d2a8ff" font-size="14">affine matrix slice</text><text x="470" y="340" fill="#56d364" font-size="14">F(x) PSD</text>
    <text x="380" y="100" fill="#9da7b3" font-size="14" text-anchor="middle">spectrahedron = affine preimage of the PSD cone</text>
    """


def indicator() -> str:
    return """
    <ellipse cx="410" cy="285" rx="155" ry="70" fill="#58a6ff25" stroke="#58a6ff" stroke-width="3"/><text x="410" y="290" fill="#e6edf3" font-size="18" text-anchor="middle">C : delta_C(x)=0</text>
    <line x1="250" y1="215" x2="250" y2="105" stroke="#ff7b72" stroke-width="4" marker-end="url(#arrow)"/><line x1="570" y1="215" x2="570" y2="105" stroke="#ff7b72" stroke-width="4" marker-end="url(#arrow)"/>
    <text x="410" y="105" fill="#ff7b72" font-size="17" text-anchor="middle">outside C: delta_C(x)=+infinity</text><text x="410" y="385" fill="#9da7b3" font-size="14" text-anchor="middle">epi(delta_C) is the vertical cylinder C x [0,+infinity)</text>
    """


def hyperplane_scene(kind: str) -> str:
    scene = axes() + '<path d="M245 300 C225 205 330 145 430 180 C505 205 500 315 400 335 C320 350 260 340 245 300Z" fill="#58a6ff25" stroke="#58a6ff" stroke-width="3"/><line x1="475" y1="110" x2="610" y2="360" stroke="#ff7b72" stroke-width="4"/>' + arrow(535,235,650,175,AMBER,"normal")
    if "tangent" in kind:
        scene += '<circle cx="516" cy="185" r="7" fill="#56d364"/><text x="490" y="165" fill="#56d364" font-size="14">support point</text>'
    return scene


def cone_scene(kind: str) -> str:
    if kind == "psd-cone-3d":
        return psd_cone()
    if kind == "second-order-cone":
        return second_order_cone_scene()
    if kind == "hyperbolic-cone":
        return hyperbolic_cone_scene()
    if kind == "cone-zoo":
        return cone_zoo_scene()
    if kind == "dual-cone-geometry":
        return dual_cone_scene()
    if kind == "self-dual-cones":
        return self_dual_cone_scene()
    if kind == "dual-norm-cones":
        return dual_norm_cone_scene()
    scene = axes() + '<path d="M360 350 L500 135 L640 350 Z" fill="#58a6ff20" stroke="#58a6ff" stroke-width="3"/><ellipse cx="500" cy="350" rx="140" ry="28" fill="#58a6ff18" stroke="#58a6ff" stroke-width="2"/>'
    if "generalized-inequality" in kind:
        scene += '<circle cx="465" cy="260" r="7" fill="#e6edf3"/><circle cx="560" cy="220" r="7" fill="#e6edf3"/>' + arrow(465, 260, 560, 220, GREEN, "y-x in K")
    return scene


def affine_map_scene(kind: str) -> str:
    if kind == "affine-image-projection":
        return '<g transform="translate(95,120)"><polygon points="20,200 70,45 200,25 245,115 185,220 75,240" fill="#58a6ff25" stroke="#58a6ff" stroke-width="3"/><text x="130" y="270" fill="#58a6ff" font-size="15" text-anchor="middle">source convex set</text></g>' + arrow(375,235,470,235,GREEN,"P") + '<g transform="translate(500,145)"><polygon points="20,160 65,45 180,65 220,145 155,220 55,210" fill="#d2a8ff25" stroke="#d2a8ff" stroke-width="3"/><text x="120" y="255" fill="#d2a8ff" font-size="15" text-anchor="middle">affine image</text></g>'
    if kind == "affine-preimage-cone":
        return '<path d="M505 120 L350 350 L660 350 Z" fill="#58a6ff18" stroke="#58a6ff" stroke-width="3"/><polygon points="210,255 610,185 675,245 275,315" fill="#d2a8ff18" stroke="#d2a8ff" stroke-width="3"/><ellipse cx="472" cy="250" rx="120" ry="28" transform="rotate(-10 472 250)" fill="#56d36440" stroke="#56d364" stroke-width="4"/><text x="490" y="390" fill="#56d364" font-size="15" text-anchor="middle">preimage = affine slice satisfying Ax+b in K</text>'
    if kind == "pinhole-camera":
        return pinhole_camera_scene()
    if kind == "perspective-domain":
        return perspective_domain_scene()
    if kind == "composition-maps":
        return composition_block_scene()
    if kind == "division-counterexample":
        return division_counterexample_scene()
    if kind == "image-vs-preimage-ball":
        return image_preimage_ball_scene()
    if kind == "warping-grid":
        return warping_grid_scene()
    # generic affine/linear-fractional map: show domain and image but keep the mechanism explicit
    return '<rect x="150" y="170" width="140" height="140" fill="#58a6ff20" stroke="#58a6ff" stroke-width="3"/>' + arrow(315,240,455,240,GREEN,"map") + '<polygon points="500,320 680,320 635,160 455,160" fill="#d2a8ff20" stroke="#d2a8ff" stroke-width="3"/>'


def minkowski_scene() -> str:
    return axes() + '<polygon points="220,315 250,230 335,205 380,280 325,340" fill="#58a6ff25" stroke="#58a6ff" stroke-width="3"/><circle cx="480" cy="265" r="55" fill="#d2a8ff20" stroke="#d2a8ff" stroke-width="3"/>' + arrow(400,270,455,270,GREEN,"+") + '<polygon points="560,330 600,205 715,175 770,285 690,365" fill="#56d36425" stroke="#56d364" stroke-width="3"/><text x="660" y="395" fill="#56d364" font-size="14" text-anchor="middle">A+B: translate A by every point of B</text>'


def matrix_order_scene() -> str:
    out = '<g transform="translate(115,155)"><rect width="170" height="150" rx="10" fill="#58a6ff18" stroke="#58a6ff" stroke-width="3"/><text x="85" y="70" fill="#58a6ff" font-size="28" text-anchor="middle">A</text></g><text x="330" y="240" fill="#e6edf3" font-size="28">preceq</text><g transform="translate(390,155)"><rect width="170" height="150" rx="10" fill="#d2a8ff18" stroke="#d2a8ff" stroke-width="3"/><text x="85" y="70" fill="#d2a8ff" font-size="28" text-anchor="middle">B</text></g>'
    out += f'<ellipse cx="200" cy="230" rx="44" ry="11" fill="#58a6ff33" stroke="{BLUE}" stroke-width="2"/>'
    out += f'<ellipse cx="475" cy="230" rx="58" ry="16" fill="#d2a8ff33" stroke="{MAGENTA}" stroke-width="2"/>'
    out += arrow(585, 230, 680, 230, GREEN, "subtract")
    out += '<text x="635" y="275" fill="#56d364" font-size="17" text-anchor="middle">B-A PSD</text>'
    out += label(410, 400, "the ellipses stand for the eigenvalue spread of each matrix", MUTED, 13)
    return out


def minimal_scene() -> str:
    return axes() + '<g fill="#58a6ff"><circle cx="270" cy="275" r="7"/><circle cx="335" cy="225" r="7"/><circle cx="415" cy="205" r="7"/><circle cx="485" cy="160" r="7"/></g><g fill="#56d364"><circle cx="250" cy="330" r="8"/><circle cx="315" cy="280" r="8"/><circle cx="400" cy="250" r="8"/><circle cx="500" cy="215" r="8"/></g><path d="M250 330 L315 280 L400 250 L500 215" fill="none" stroke="#56d364" stroke-width="3"/><text x="520" y="205" fill="#56d364" font-size="14">minimal frontier</text><text x="410" y="395" fill="#9da7b3" font-size="14" text-anchor="middle">partial orders can have many incomparable minimal elements and no minimum</text>'


def function_scene(kind: str) -> str:
    if kind == "indicator-function":
        return indicator()
    scene = axes()
    pts=[]
    for i in range(101):
        px=180+i*5; u=(i-50)/18; py=335-12*u*u; pts.append(f"{px:.1f},{py:.1f}")
    scene += f'<polyline points="{" ".join(pts)}" fill="none" stroke="#58a6ff" stroke-width="4"/>'
    if "epigraph" in kind:
        scene += '<path d="M180 335 Q430 60 680 335 L680 90 Q430 -10 180 90 Z" fill="#58a6ff12"/><line x1="285" y1="265" x2="625" y2="175" stroke="#d2a8ff" stroke-width="3"/><text x="500" y="145" fill="#d2a8ff" font-size="14">supporting line slope y</text>'
    elif "composition" in kind:
        return composition_panels_scene(kind)
    return scene



def supplemental_scene(kind: str) -> str:
    """Object-specific diagrams used to replace provenance-unknown legacy media."""
    if kind == "vector-parallelogram":
        return vector_parallelogram_scene()
    if kind == "linear-combination-span":
        return axes() + arrow(225,330,420,245,BLUE,"v1") + arrow(225,330,315,145,MAGENTA,"v2") + '<polygon points="175,380 360,20 675,165 490,430" fill="#58a6ff0d" stroke="#58a6ff" stroke-width="2"/><g fill="#56d364">' + ''.join(f'<circle cx="{225+70*i+28*j}" cy="{330-30*i-58*j}" r="4"/>' for i in range(-1,4) for j in range(-1,4)) + '</g><text x="590" y="395" fill="#9da7b3" font-size="14">alpha v1 + beta v2 sweeps the span</text>'
    if kind == "vector-projection":
        return axes() + arrow(210,335,630,255,BLUE,"u") + arrow(210,335,515,135,MAGENTA,"v") + '<line x1="515" y1="135" x2="535" y2="273" stroke="#ff7b72" stroke-width="3" stroke-dasharray="6 4"/><circle cx="535" cy="273" r="6" fill="#56d364"/><path d="M518 276 l15 4 l4 -15" fill="none" stroke="#e6edf3" stroke-width="2"/><text x="450" y="310" fill="#56d364" font-size="14">proj_u(v)</text><text x="535" y="120" fill="#d2a8ff" font-size="13">residual is perpendicular to u</text>'
    if kind == "convex-function-chord":
        pts=[]
        for i in range(101):
            px=170+i*5; x=(i-50)/24; py=345-24*x*x; pts.append(f"{px:.1f},{py:.1f}")
        return axes() + f'<polyline points="{" ".join(pts)}" fill="none" stroke="#58a6ff" stroke-width="4"/><circle cx="270" cy="278" r="6" fill="#e3b341"/><circle cx="570" cy="278" r="6" fill="#e3b341"/><line x1="270" y1="278" x2="570" y2="278" stroke="#e3b341" stroke-width="3"/><text x="420" y="255" fill="#e3b341" font-size="14" text-anchor="middle">chord lies above f(theta x+(1-theta)y)</text>'
    if kind == "optimization-hierarchy":
        boxes=[("general convex",115,680,285,RED),("SDP",155,590,220,AMBER),("SOCP",195,500,155,GREEN),("QP",235,410,90,MAGENTA),("LP",275,320,45,BLUE)]
        out=''
        for label,y,w,h,color in boxes:
            x=410-w/2
            out += f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="{h}" rx="18" fill="{color}0b" stroke="{color}" stroke-width="2"/>'
            out += f'<text x="{x+14:.0f}" y="{y+23}" fill="{color}" font-size="14">{label}</text>'
        return out + '<text x="410" y="425" fill="#9da7b3" font-size="14" text-anchor="middle">standard conic embeddings give LP ⊆ QP ⊆ SOCP ⊆ SDP ⊆ convex optimization</text>'
    if kind == "least-squares-fit":
        pts=[(210,315),(260,285),(315,300),(370,235),(430,250),(485,195),(550,205),(615,145)]
        return axes() + ''.join(f'<circle cx="{x}" cy="{y}" r="6" fill="#e6edf3"/>' for x,y in pts) + '<line x1="190" y1="330" x2="650" y2="130" stroke="#58a6ff" stroke-width="4"/>' + ''.join(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{round(330-(x-190)*200/460)}" stroke="#ff7b72" stroke-width="2"/>' for x,y in pts) + '<text x="520" y="370" fill="#9da7b3" font-size="14">minimize the sum of squared residual lengths</text>'
    if kind == "least-squares-qr":
        return '<rect x="90" y="180" width="145" height="90" rx="10" fill="#58a6ff18" stroke="#58a6ff" stroke-width="2"/><text x="162" y="220" fill="#58a6ff" font-size="18" text-anchor="middle">A = Q R</text><text x="162" y="246" fill="#9da7b3" font-size="13" text-anchor="middle">Q^T Q = I</text>' + arrow(250,225,350,225,GREEN,"Q^T b") + '<rect x="370" y="180" width="150" height="90" rx="10" fill="#d2a8ff18" stroke="#d2a8ff" stroke-width="2"/><text x="445" y="220" fill="#d2a8ff" font-size="17" text-anchor="middle">R x = Q^T b</text><text x="445" y="246" fill="#9da7b3" font-size="13" text-anchor="middle">triangular solve</text>' + arrow(535,225,625,225,AMBER,"solve") + '<circle cx="680" cy="225" r="42" fill="#56d36418" stroke="#56d364" stroke-width="3"/><text x="680" y="231" fill="#56d364" font-size="18" text-anchor="middle">x*</text><text x="410" y="345" fill="#9da7b3" font-size="14" text-anchor="middle">QR avoids forming A^T A and its squared condition number</text>'
    if kind == "span-affine-convex":
        return '<polygon points="105,360 260,100 700,220 545,430" fill="#58a6ff0c" stroke="#58a6ff" stroke-width="2"/><polygon points="210,330 350,135 670,220 530,415" fill="#56d36410" stroke="#56d364" stroke-width="3"/><polygon points="330,325 390,205 520,235 465,350" fill="#e3b34125" stroke="#e3b341" stroke-width="4"/><text x="150" y="390" fill="#58a6ff" font-size="14">linear span</text><text x="580" y="410" fill="#56d364" font-size="14">affine hull</text><text x="440" y="285" fill="#e3b341" font-size="14" text-anchor="middle">convex hull</text>'
    if kind == "strict-separation":
        return '<ellipse cx="280" cy="255" rx="110" ry="78" fill="#58a6ff20" stroke="#58a6ff" stroke-width="3"/><ellipse cx="575" cy="235" rx="100" ry="82" fill="#d2a8ff20" stroke="#d2a8ff" stroke-width="3"/><line x1="430" y1="90" x2="430" y2="390" stroke="#e3b341" stroke-width="4"/>' + arrow(430,240,500,240,AMBER,"a") + '<text x="430" y="420" fill="#9da7b3" font-size="14" text-anchor="middle">sup_C a^T x &lt; inf_D a^T x</text>'
    if kind == "lp-feasible-region":
        return axes() + '<polygon points="245,335 245,235 360,155 560,230 505,335" fill="#56d36430" stroke="#56d364" stroke-width="3"/><line x1="190" y1="165" x2="610" y2="355" stroke="#e3b341" stroke-width="3"/><line x1="235" y1="145" x2="655" y2="335" stroke="#e3b341" stroke-width="2" stroke-dasharray="6 4"/>' + arrow(610,355,675,385,RED,"-c") + '<circle cx="505" cy="335" r="8" fill="#ff7b72"/><text x="435" y="405" fill="#9da7b3" font-size="14">move an objective level line until it supports the feasible polyhedron</text>'
    if kind == "duality-lagrangian":
        return axes() + '<polyline points="180,150 250,220 330,275 420,305 510,275 590,220 660,150" fill="none" stroke="#58a6ff" stroke-width="4"/><line x1="170" y1="350" x2="670" y2="350" stroke="#d2a8ff" stroke-width="3"/><circle cx="420" cy="305" r="7" fill="#56d364"/><text x="420" y="290" fill="#56d364" font-size="14" text-anchor="middle">p*</text><text x="585" y="338" fill="#d2a8ff" font-size="14">g(lambda,nu) ≤ p*</text>'
    if kind == "duality-farkas":
        return '<polygon points="145,335 300,175 355,335" fill="#58a6ff20" stroke="#58a6ff" stroke-width="3"/><circle cx="590" cy="210" r="9" fill="#ff7b72"/><line x1="445" y1="95" x2="445" y2="385" stroke="#e3b341" stroke-width="4"/>' + arrow(445,230,520,230,AMBER,"y") + '<text x="255" y="390" fill="#58a6ff" font-size="14" text-anchor="middle">cone / feasible alternatives</text><text x="590" y="390" fill="#ff7b72" font-size="14" text-anchor="middle">certificate separates the impossible target</text>'
    if kind == "duality-gap":
        return duality_gap_scene()
    if kind == "duality-kkt":
        return '<circle cx="410" cy="245" r="115" fill="#58a6ff14" stroke="#58a6ff" stroke-width="3"/><line x1="410" y1="130" x2="410" y2="360" stroke="#e3b341" stroke-width="3"/><circle cx="410" cy="130" r="8" fill="#56d364"/>' + arrow(410,130,510,75,RED,"grad f0") + arrow(410,130,310,185,MAGENTA,"sum lambda_i grad f_i") + '<text x="410" y="405" fill="#9da7b3" font-size="14" text-anchor="middle">stationarity balances the objective gradient with active constraint normals</text>'
    if kind == "complementary-slackness":
        return '<rect x="150" y="155" width="210" height="160" rx="16" fill="#58a6ff15" stroke="#58a6ff" stroke-width="3"/><rect x="460" y="155" width="210" height="160" rx="16" fill="#d2a8ff15" stroke="#d2a8ff" stroke-width="3"/><text x="255" y="205" fill="#58a6ff" font-size="17" text-anchor="middle">inactive constraint</text><text x="255" y="245" fill="#e6edf3" font-size="16" text-anchor="middle">f_i(x*) &lt; 0</text><text x="255" y="280" fill="#56d364" font-size="16" text-anchor="middle">lambda_i* = 0</text><text x="565" y="205" fill="#d2a8ff" font-size="17" text-anchor="middle">positive multiplier</text><text x="565" y="245" fill="#e6edf3" font-size="16" text-anchor="middle">lambda_i* &gt; 0</text><text x="565" y="280" fill="#56d364" font-size="16" text-anchor="middle">f_i(x*) = 0</text><text x="410" y="375" fill="#9da7b3" font-size="15" text-anchor="middle">lambda_i* f_i(x*) = 0</text>'
    if kind == "duality-saddle":
        return axes() + '<path d="M185 310 C300 105 535 105 650 310" fill="none" stroke="#58a6ff" stroke-width="4"/><path d="M185 175 C300 365 535 365 650 175" fill="none" stroke="#d2a8ff" stroke-width="4"/><circle cx="418" cy="225" r="9" fill="#56d364"/><text x="435" y="212" fill="#56d364" font-size="14">saddle</text><text x="420" y="395" fill="#9da7b3" font-size="14" text-anchor="middle">minimize in primal x, maximize in dual multipliers</text>'
    if kind == "duality-sensitivity":
        return axes() + '<path d="M185 335 Q370 125 650 230" fill="none" stroke="#58a6ff" stroke-width="4"/><line x1="335" y1="255" x2="590" y2="175" stroke="#e3b341" stroke-width="3"/><circle cx="430" cy="225" r="7" fill="#56d364"/><text x="575" y="160" fill="#e3b341" font-size="14">support slope = -lambda*</text><text x="420" y="395" fill="#9da7b3" font-size="14" text-anchor="middle">optimal multipliers are subgradients of the perturbed value function</text>'
    if kind == "armijo-line-search":
        return axes() + '<path d="M175 165 Q335 390 680 215" fill="none" stroke="#58a6ff" stroke-width="4"/><line x1="255" y1="245" x2="650" y2="345" stroke="#e3b341" stroke-width="3"/><circle cx="255" cy="245" r="7" fill="#56d364"/><circle cx="490" cy="295" r="7" fill="#ff7b72"/><text x="540" y="330" fill="#e3b341" font-size="14">Armijo sufficient-decrease line</text>'
    if kind == "coordinate-descent-l1":
        return axes() + '<polygon points="410,120 570,270 410,420 250,270" fill="#58a6ff12" stroke="#58a6ff" stroke-width="3"/><polyline points="650,150 520,150 520,215 445,215 445,270 410,270" fill="none" stroke="#ff7b72" stroke-width="4" marker-end="url(#arrow)"/><text x="540" y="390" fill="#9da7b3" font-size="14">coordinate updates can land exactly on l1 corners (zeros)</text>'
    if kind == "newton-quadratic-model":
        return axes() + '<path d="M180 330 Q365 120 680 285" fill="none" stroke="#58a6ff" stroke-width="4"/><path d="M235 330 Q420 80 645 330" fill="none" stroke="#d2a8ff" stroke-width="3" stroke-dasharray="7 4"/><circle cx="315" cy="205" r="7" fill="#e3b341"/><circle cx="447" cy="161" r="7" fill="#56d364"/>' + arrow(315,205,447,161,GREEN,"Newton step") + '<text x="505" y="365" fill="#9da7b3" font-size="14">minimize the local quadratic Taylor model</text>'
    if kind == "preconditioning-geometry":
        return axes() + '<ellipse cx="315" cy="255" rx="150" ry="45" transform="rotate(-22 315 255)" fill="none" stroke="#ff7b72" stroke-width="4"/><circle cx="605" cy="255" r="90" fill="none" stroke="#56d364" stroke-width="4"/>' + arrow(445,255,500,255,BLUE,"P") + '<text x="315" y="390" fill="#ff7b72" font-size="14" text-anchor="middle">ill-conditioned metric</text><text x="605" y="390" fill="#56d364" font-size="14" text-anchor="middle">preconditioned coordinates</text>'
    return set_scene(kind)

def ellipse_frame(cx, cy, rx, ry, rot_deg, phi_deg):
    """Return the point and the unit tangent of a rotated ellipse at parameter phi."""
    rot, phi = math.radians(rot_deg), math.radians(phi_deg)
    ca, sa = math.cos(rot), math.sin(rot)
    x, y = rx * math.cos(phi), ry * math.sin(phi)
    dx, dy = -rx * math.sin(phi), ry * math.cos(phi)
    point = (cx + x * ca - y * sa, cy + x * sa + y * ca)
    tangent = (dx * ca - dy * sa, dx * sa + dy * ca)
    length = math.hypot(*tangent)
    return point, (tangent[0] / length, tangent[1] / length)

def determinant_orientation_scene() -> str:
    out = frame(55, 100, 335, 305, "edges turn left: det = +1")
    out += polygon([(140, 330), (250, 330), (250, 220), (140, 220)], "#58a6ff22", BLUE, 3)
    out += segment(140, 330, 250, 330, BLUE, 3, head=True)
    out += segment(250, 330, 250, 220, BLUE, 3, head=True)
    out += curve([(212, 302), (184, 302), (172, 286)], GREEN, 2.5, head=True)
    out += label(196, 352, "A e1", BLUE, 14)
    out += label(268, 272, "A e2", BLUE, 14, "start")
    out += label(196, 202, "det = +1", GREEN, 17, weight="700")
    out += label(196, 262, "e1 then e2 turns left", MUTED, 13, "end")
    out += label(196, 380, "area 1", MUTED, 13)
    out += frame(440, 100, 335, 305, "edges turn right: det = -1")
    out += polygon([(505, 330), (615, 330), (615, 220), (505, 220)], "#d2a8ff22", MAGENTA, 3)
    out += segment(615, 330, 505, 330, MAGENTA, 3, head=True)
    out += segment(505, 330, 505, 220, MAGENTA, 3, head=True)
    out += curve([(543, 302), (571, 302), (583, 286)], RED, 2.5, dash="5 3", head=True)
    out += label(560, 352, "A e1", MAGENTA, 14)
    out += label(492, 272, "A e2", MAGENTA, 14, "end")
    out += label(560, 202, "det = -1", RED, 17, weight="700")
    out += label(560, 262, "e1 then e2 turns right", MUTED, 13, "start")
    out += label(560, 380, "area 1", MUTED, 13)
    out += label(410, 430, "the sign of the determinant records orientation; its magnitude records area", MUTED, 14)
    return out


def determinant_scaling_scene() -> str:
    ox, oy = 240, 372
    a1, a2 = (160, 0), (80, -240)
    out = polygon([(ox, oy), (ox + 80, oy), (ox + 80, oy - 80), (ox, oy - 80)], "#58a6ff22", BLUE, 3)
    out += label(ox + 40, oy - 92, "unit square, area 1", BLUE, 13)
    out += polygon([(ox, oy), (ox + a1[0], oy + a1[1]), (ox + a1[0] + a2[0], oy + a1[1] + a2[1]), (ox + a2[0], oy + a2[1])], "#d2a8ff18", MAGENTA, 3)
    for i in range(3):
        for j in range(2):
            bx = ox + a1[0] * i / 3 + a2[0] * j / 2
            by = oy + a1[1] * i / 3 + a2[1] * j / 2
            cell = [(bx, by), (bx + a1[0] / 3, by + a1[1] / 3), (bx + a1[0] / 3 + a2[0] / 2, by + a1[1] / 3 + a2[1] / 2), (bx + a2[0] / 2, by + a2[1] / 2)]
            out += polygon(cell, "none", "#8b949e", 1.5)
    out += segment(ox, oy, ox + a1[0], oy + a1[1], BLUE, 3, head=True)
    out += segment(ox, oy, ox + a2[0], oy + a2[1], MAGENTA, 3, head=True)
    out += label(ox + 88, oy + 20, "A e1", BLUE, 13, "start")
    out += label(ox + a2[0] + 8, oy + a2[1] + 22, "A e2", MAGENTA, 13, "start")
    out += segment(340, 250, 400, 250, GREEN, 3, head=True)
    out += label(370, 236, "A", GREEN, 15)
    out += label(500, 195, "six unit-area cells tile the image", MUTED, 13, "start")
    out += label(410, 430, "det A = 6, so the image of the unit square has area six", MUTED, 14)
    return out


def eigenbasis_scene() -> str:
    out = frame(55, 100, 375, 300, "standard coordinates")
    out += f'<circle cx="245" cy="262" r="70" fill="none" stroke="{BLUE}" stroke-width="2.5" stroke-dasharray="6 4"/>'
    out += f'<ellipse cx="245" cy="262" rx="140" ry="45" transform="rotate(-25 245 262)" fill="#d2a8ff18" stroke="{MAGENTA}" stroke-width="3"/>'
    out += segment(245, 262, 372, 203, GREEN, 3, head=True)
    out += segment(245, 262, 264, 303, GREEN, 3, head=True)
    out += label(300, 190, "e1, lambda1 = 4", GREEN, 13)
    out += label(300, 318, "e2, lambda2 = 1", GREEN, 13)
    out += label(245, 352, "unit circle becomes a tilted ellipse", MUTED, 13)
    out += frame(455, 100, 310, 300, "eigenvector coordinates")
    out += f'<ellipse cx="610" cy="245" rx="120" ry="30" fill="#d2a8ff18" stroke="{MAGENTA}" stroke-width="3"/>'
    out += segment(610, 245, 730, 245, GREEN, 3, head=True)
    out += segment(610, 245, 610, 215, GREEN, 3, head=True)
    out += label(664, 268, "stretch 4", GREEN, 13)
    out += label(628, 210, "stretch 1", GREEN, 13, "start")
    out += label(610, 330, "no rotation: the map is diagonal", MUTED, 13)
    out += label(410, 430, "the same map only scales the eigenvector axes once the basis is diagonal", MUTED, 14)
    return out


def operator_norm_scene() -> str:
    out = axes()
    out += f'<circle cx="380" cy="270" r="80" fill="none" stroke="{BLUE}" stroke-width="2.5" stroke-dasharray="6 4"/>'
    out += f'<ellipse cx="380" cy="270" rx="150" ry="60" transform="rotate(-20 380 270)" fill="#d2a8ff14" stroke="{MAGENTA}" stroke-width="3"/>'
    out += segment(380, 270, 455, 243, BLUE, 3, head=True)
    out += label(452, 262, "x", BLUE, 14, "end")
    out += segment(380, 270, 521, 219, MAGENTA, 3, head=True)
    out += label(540, 212, "sigma_max = norm of A", MAGENTA, 14, "start")
    out += segment(380, 270, 400, 326, MAGENTA, 2.5, dash="6 4", head=True)
    out += label(414, 340, "sigma_min", MAGENTA, 13, "start")
    out += segment(436, 250, 606, 188, AMBER, 2.5, dash="8 5")
    out += segment(424, 158, 486, 328, AMBER, 2.5, dash="8 5")
    out += label(600, 160, "tangents are parallel at the maximum stretch", AMBER, 13, "end")
    out += label(410, 430, "the spectral norm is the largest stretch of the unit circle", MUTED, 14)
    return out


def conditioning_scene() -> str:
    out = frame(55, 100, 335, 300, "well conditioned")
    out += f'<circle cx="150" cy="270" r="30" fill="none" stroke="{AMBER}" stroke-width="2.5" stroke-dasharray="6 4"/>'
    out += label(150, 322, "error in b", AMBER, 13)
    out += segment(188, 270, 268, 270, GREEN, 3, head=True)
    out += label(228, 258, "A inverse", GREEN, 13)
    out += f'<circle cx="310" cy="270" r="30" fill="none" stroke="{GREEN}" stroke-width="2.5"/>'
    out += label(310, 322, "error in x: same size", GREEN, 13)
    out += label(228, 372, "kappa = 1", MUTED, 13)
    out += frame(440, 100, 335, 300, "ill conditioned")
    out += f'<circle cx="520" cy="270" r="30" fill="none" stroke="{AMBER}" stroke-width="2.5" stroke-dasharray="6 4"/>'
    out += label(520, 322, "same error in b", AMBER, 13)
    out += segment(558, 270, 590, 270, RED, 3, head=True)
    out += f'<ellipse cx="668" cy="270" rx="72" ry="11" fill="none" stroke="{RED}" stroke-width="2.5"/>'
    out += label(668, 322, "error in x: 100x longer", RED, 13)
    out += label(668, 350, "kappa = 100", MUTED, 13)
    out += label(410, 430, "the condition number bounds the worst-case ratio of relative errors", MUTED, 14)
    return out


def zigzag_scene() -> str:
    ox, oy = 430, 265
    out = axes()
    for scale in (1.0, 0.62, 0.3):
        out += f'<ellipse cx="{ox}" cy="{oy}" rx="{150 * scale:.0f}" ry="{20 * scale:.0f}" fill="none" stroke="{MUTED}" stroke-width="2" stroke-dasharray="5 4"/>'
    out += segment(210, oy, 660, oy, MUTED, 2, dash="2 6")
    x1, x2 = 1.0, -0.55
    track = []
    for _ in range(7):
        track.append((ox + 150 * x1, oy - 200 * x2))
        x1, x2 = 0.981 * x1, -0.9 * x2
    out += curve(track, RED, 3, dash="7 4")
    for px, py in track:
        out += marker(px, py, RED, 5)
    out += label(track[0][0] + 16, track[0][1] + 22, "start", RED, 13, "start")
    out += label(652, 190, "iterates alternate", RED, 13, "end")
    out += label(652, 208, "across the valley", RED, 13, "end")
    out += label(220, oy - 12, "flat direction", MUTED, 13, "start")
    out += label(410, 430, "eigenvalue ratio 100: each step overshoots the thin valley and comes back", MUTED, 14)
    return out


def least_squares_projection_scene() -> str:
    out = axes()
    ox, oy, dx, dy = 170, 368, 490, -180
    out += segment(ox, oy, ox + dx, oy + dy, BLUE, 4)
    out += label(636, 176, "column space of A", BLUE, 14, "end")
    bx, by = 520, 110
    px, py = project_onto_line(bx, by, ox, oy, dx, dy)
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux
    if (bx - px) * nx + (by - py) * ny > 0:
        nx, ny = -nx, -ny
    out += segment(ox, oy, bx, by, AMBER, 3, head=True)
    out += label(bx + 14, by - 8, "b", AMBER, 15, "start")
    out += segment(ox, oy, px, py, GREEN, 3, head=True)
    out += label(px - 16, py + 24, "p = A x*", GREEN, 14, "end")
    out += marker(px, py, GREEN, 6)
    out += marker(bx, by, AMBER, 6)
    out += segment(px, py, bx, by, RED, 3, dash="7 4", head=True)
    out += label(bx - 18, by + 30, "r = b - p", RED, 14, "end")
    out += right_angle(px, py, -ux, -uy, -nx, -ny, MUTED, 15)
    out += label(410, 428, "the residual meets the column space at a right angle: x* solves the normal equations", MUTED, 14)
    return out


def affine_projection_scene() -> str:
    out = axes()
    out += segment(150, 395, 680, 255, MUTED, 2, dash="6 4")
    out += label(688, 264, "V through the origin", MUTED, 13, "end")
    out += segment(150, 335, 680, 195, BLUE, 4)
    out += label(688, 190, "C = x0 + V", BLUE, 14, "end")
    out += segment(230, 374, 230, 314, MAGENTA, 3, head=True)
    out += label(216, 348, "x0", MAGENTA, 14, "end")
    x, y = 560, 120
    px, py = project_onto_line(x, y, 150, 335, 530, -140)
    out += segment(x, y, px, py, RED, 3, dash="7 4", head=True)
    out += marker(x, y, AMBER, 7)
    out += label(x + 14, y - 4, "x", AMBER, 15, "start")
    out += marker(px, py, GREEN, 7)
    out += label(px + 14, py + 20, "P_C(x)", GREEN, 14, "start")
    out += right_angle(px, py, 0.967, -0.255, -0.255, -0.967, MUTED, 15)
    ty = y + 60
    out += marker(x, ty, BLUE, 6, hollow=True)
    out += label(x - 14, ty + 4, "x - x0", BLUE, 13, "end")
    qx, qy = project_onto_line(x, ty, 150, 395, 530, -140)
    out += marker(qx, qy, MAGENTA, 6, hollow=True)
    out += label(qx - 14, qy + 20, "P_V(x - x0)", MAGENTA, 13, "end")
    out += segment(qx, qy, px, py, MAGENTA, 2, dash="5 4")
    out += label(410, 430, "translate by minus x0, project onto V, translate back by x0", MUTED, 14)
    return out


def orthonormal_coordinates_scene() -> str:
    out = axes()
    ox, oy, unit = 150, 350, 90
    out += f'<circle cx="{ox}" cy="{oy}" r="{unit}" fill="none" stroke="{BLUE}" stroke-width="2" stroke-dasharray="6 4"/>'
    out += label(ox + 62, oy - 68, "unit circle", MUTED, 13)
    out += segment(ox, oy, ox + unit, oy, BLUE, 3, head=True)
    out += label(ox + 96, oy + 22, "q1", BLUE, 15)
    out += segment(ox, oy, ox, oy - unit, BLUE, 3, head=True)
    out += label(ox - 22, oy - 96, "q2", BLUE, 15)
    out += right_angle(ox, oy, 1, 0, 0, -1, MUTED, 14)
    c1, c2 = 1.6, 1.2
    vx, vy = ox + c1 * unit, oy - c2 * unit
    out += segment(ox, oy, vx, vy, MAGENTA, 3, head=True)
    out += label(vx + 14, vy - 4, "v", MAGENTA, 15, "start")
    out += segment(vx, vy, vx, oy, MUTED, 2, dash="5 4")
    out += segment(vx, vy, ox, vy, MUTED, 2, dash="5 4")
    out += label(vx, oy + 46, "q1 dot v = 1.6", BLUE, 14)
    out += label(ox + 16, vy - 16, "q2 dot v = 1.2", BLUE, 14, "start")
    out += label(410, 428, "in an orthonormal basis each coordinate is an inner product, with no matrix inversion", MUTED, 14)
    return out


def convex_hull_scene() -> str:
    hull = [(190, 320), (215, 215), (300, 160), (420, 180), (500, 255), (455, 345), (345, 385), (225, 370)]
    cx = sum(p[0] for p in hull) / len(hull)
    cy = sum(p[1] for p in hull) / len(hull)
    band = [(cx + 1.07 * (p[0] - cx), cy + 1.07 * (p[1] - cy)) for p in hull]
    out = polygon(band, "none", GREEN, 2.5, dash="7 5")
    out += polygon(hull, "#58a6ff22", BLUE, 3)
    for px, py in hull:
        out += marker(px, py, BLUE, 5)
    for px, py in ((285, 285), (355, 250), (380, 320)):
        out += marker(px, py, MUTED, 5, hollow=True)
    out += segment(300, 160, 500, 255, AMBER, 2.5, dash="6 4")
    out += label(268, 250, "segment stays inside", AMBER, 13, "end")
    out += label(300, 306, "interior point", MUTED, 13)
    out += label(410, 428, "the band is the smallest convex set containing every point; only the extreme points are vertices", MUTED, 14)
    return out


def polyhedron_halfspaces_scene() -> str:
    vertices = [(250, 335), (255, 205), (380, 145), (520, 225), (455, 360)]
    cx = sum(p[0] for p in vertices) / len(vertices)
    cy = sum(p[1] for p in vertices) / len(vertices)
    out = polygon(vertices, "#56d36422", GREEN, 3)
    for i, start in enumerate(vertices):
        end = vertices[(i + 1) % len(vertices)]
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = math.hypot(dx, dy)
        ux, uy = dx / length, dy / length
        out += segment(start[0] - 34 * ux, start[1] - 34 * uy, end[0] + 34 * ux, end[1] + 34 * uy, AMBER, 2.5, dash="9 5")
        nx, ny = -uy, ux
        mx, my = (start[0] + end[0]) / 2, (start[1] + end[1]) / 2
        if (mx - cx) * nx + (my - cy) * ny < 0:
            nx, ny = -nx, -ny
        out += segment(mx, my, mx + 44 * nx, my + 44 * ny, AMBER, 2, head=True)
        label_y = min(412.0, max(120.0, my + 76 * ny + 4))
        out += label(mx + 76 * nx, label_y, f"a{i + 1} . x <= b{i + 1}", AMBER, 13)
    out += label(410, 102, "five dashed lines carry five halfspaces", MUTED, 14)
    out += label(410, 430, "the shaded polygon keeps the side each normal points away from", MUTED, 14)
    return out


def trig_polynomial_set_scene() -> str:
    cx, cy, radius = 400, 262, 104
    n = 12
    outer = radius / math.cos(math.radians(180 / n))
    verts = []
    lines = ""
    for k in range(n):
        angle = math.radians(360 / n * k)
        mx, my = cx + radius * math.cos(angle), cy + radius * math.sin(angle)
        dx, dy = -math.sin(angle), math.cos(angle)
        lines += segment(mx - 150 * dx, my - 150 * dy, mx + 150 * dx, my + 150 * dy, AMBER, 2, dash="8 5")
        verts.append((cx + outer * math.cos(angle + math.radians(180 / n)), cy + outer * math.sin(angle + math.radians(180 / n))))
    out = polygon(verts, "#56d36418", GREEN, 3)
    out += lines
    out += f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="#58a6ff14" stroke="{BLUE}" stroke-width="3" stroke-dasharray="7 5"/>'
    out += label(cx, cy + 8, "S", BLUE, 18, weight="700")
    out += label(cx, 132, "one halfspace per phase t: a1 cos t + b1 sin t <= 1", MUTED, 13)
    out += label(cx, 418, "twelve of the infinitely many constraints are drawn; all of them together give S", MUTED, 14)
    return out


def infinite_halfspaces_scene() -> str:
    cx, cy, rx, ry, rot = 400, 255, 148, 98, -14
    out = f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" transform="rotate({rot} {cx} {cy})" fill="#58a6ff12" stroke="{BLUE}" stroke-width="3"/>'
    for phi in (10, 70, 130, 190, 250, 310):
        (px, py), (tx, ty) = ellipse_frame(cx, cy, rx, ry, rot, phi)
        out += segment(px - 92 * tx, py - 92 * ty, px + 92 * tx, py + 92 * ty, AMBER, 2.5, dash="8 5")
        out += marker(px, py, AMBER, 5)
    out += label(cx, cy + 8, "safe zone", BLUE, 16, weight="700")
    out += label(cx, 132, "each tangent line is one halfspace c . x <= 1", MUTED, 13)
    out += label(cx, 424, "the safe zone is the intersection of all of them; every tangent touches it exactly once", MUTED, 14)
    return out


def composition_panels_scene(kind: str) -> str:
    boxes = ((55, 100), (293, 100), (531, 100))
    if kind == "convex-composition-case1":
        inner = lambda x: x * x
        outer_fn = lambda u: 0.35 * u * u + u + 0.9
        comp = lambda x: 0.35 * x ** 4 + x * x + 0.9
        captions = ("inner h: convex", "outer g: convex, increasing", "composite: convex")
        domains = ((-1.2, 1.2), (0.3, 1.6), (-1.05, 1.05))
        ranges = ((0.0, 1.5), (1.1, 3.5), (0.85, 2.7))
        last = "still curves up"
    else:
        inner = lambda x: 1 - 0.7 * x * x
        outer_fn = lambda u: 0.6 / u + 0.4
        comp = lambda x: 0.6 / (1 - 0.7 * x * x) + 0.4
        captions = ("inner h: concave", "outer g: convex, decreasing", "composite: convex again")
        domains = ((-1.05, 1.05), (0.25, 2.0), (-1.05, 1.05))
        ranges = ((0.2, 1.1), (0.6, 3.3), (0.9, 3.1))
        last = "curvature flips up"
    out = ""
    for (bx, by), caption in zip(boxes, captions):
        out += frame(bx, by, 234, 300, caption)
    out += curve(graph(inner, domains[0][0], domains[0][1], ranges[0][0], ranges[0][1], (77, 165, 267, 375)), BLUE, 4)
    out += curve(graph(outer_fn, domains[1][0], domains[1][1], ranges[1][0], ranges[1][1], (315, 165, 505, 375)), MAGENTA, 4)
    out += curve(graph(comp, domains[2][0], domains[2][1], ranges[2][0], ranges[2][1], (553, 165, 743, 375)), GREEN, 4)
    out += label(172, 396, "curves up" if kind.endswith("case1") else "curves down", BLUE, 13)
    out += label(410, 396, "increasing and convex" if kind.endswith("case1") else "decreasing and convex", MAGENTA, 13)
    out += label(648, 396, last, GREEN, 13)
    out += label(410, 428, "each stage is drawn on its own axes; the composite keeps the upward curvature", MUTED, 14)
    return out


def second_order_cone_scene() -> str:
    out = polygon([(330, 385), (140, 215), (520, 215)], "#58a6ff16", BLUE, 3)
    out += f'<ellipse cx="330" cy="300" rx="95" ry="22" fill="#58a6ff20" stroke="{BLUE}" stroke-width="2.5"/>'
    out += f'<ellipse cx="330" cy="215" rx="190" ry="44" fill="none" stroke="{BLUE}" stroke-width="2" stroke-dasharray="6 4"/>'
    out += segment(330, 385, 330, 108, MUTED, 2, head=True)
    out += label(352, 120, "t", MUTED, 16)
    out += segment(330, 300, 452, 318, BLUE, 2, head=True)
    out += label(470, 326, "x", BLUE, 14, "start")
    out += marker(330, 242, GREEN, 6)
    out += label(346, 238, "interior: norm of x below t", GREEN, 13, "start")
    out += marker(235, 300, GREEN, 6)
    out += label(228, 318, "boundary: norm of x equals t", GREEN, 13, "end")
    out += label(662, 288, "cross-section at", MUTED, 13)
    out += label(662, 306, "t = 1 is a circle", MUTED, 13)
    out += label(662, 324, "of radius t", MUTED, 13)
    out += label(410, 428, "doubling (x, t) stays in K: the set is closed under positive scaling", MUTED, 14)
    return out


def hyperbolic_cone_scene() -> str:
    out = '<path d="M410 385 L145 118 L675 118 Z" fill="#58a6ff10" stroke="none"/>'
    out += '<path d="M410 385 C 340 330 300 280 250 235 C 200 195 170 155 145 118" fill="none" stroke="#58a6ff" stroke-width="3"/>'
    out += '<path d="M410 385 C 480 330 520 280 570 235 C 620 195 650 155 675 118" fill="none" stroke="#58a6ff" stroke-width="3"/>'
    out += '<path d="M145 118 Q 410 215 675 118" fill="none" stroke="#d2a8ff" stroke-width="3" stroke-dasharray="7 5"/>'
    out += segment(410, 385, 410, 108, MUTED, 2, head=True)
    out += label(430, 120, "t", MUTED, 16)
    out += label(430, 182, "cross-section: a hyperbola", MAGENTA, 13, "start")
    out += marker(250, 235, GREEN, 6)
    out += label(238, 222, "boundary point", GREEN, 13, "end")
    out += label(600, 300, "the walls are curved, not straight", AMBER, 13, "end")
    out += label(410, 428, "the walls satisfy x1 squared minus x2 squared equals t squared, and the set is still closed under scaling", MUTED, 13)
    return out


def cone_zoo_scene() -> str:
    out = frame(55, 100, 225, 315, "proper cone")
    out += polygon([(167, 368), (109, 215), (225, 215)], "#58a6ff18", BLUE, 3)
    out += f'<ellipse cx="167" cy="215" rx="58" ry="15" fill="#58a6ff20" stroke="{BLUE}" stroke-width="2.5"/>'
    out += label(167, 392, "closed, pointed, solid", MUTED, 12)
    out += frame(297, 100, 225, 315, "halfspace cone")
    out += polygon([(410, 350), (322, 410), (582, 200), (582, 130), (322, 130)], "#d2a8ff18", MAGENTA, 2)
    out += segment(322, 410, 582, 200, MAGENTA, 3)
    out += label(452, 330, "its boundary line lies inside", MAGENTA, 12, "start")
    out += label(410, 392, "contains a line: not pointed", MUTED, 12)
    out += frame(539, 100, 225, 315, "plane slice")
    out += polygon([(612, 240), (700, 285), (690, 355), (600, 310)], "#58a6ff18", BLUE, 3)
    out += label(652, 392, "empty interior: not solid", MUTED, 12)
    out += label(410, 428, "only the left cone is proper; the middle fails pointedness and the right fails solidity", MUTED, 14)
    return out


def dual_cone_scene() -> str:
    apex = (410, 362)
    out = polygon([apex, (310, 187), (510, 187)], "#58a6ff16", BLUE, 3)
    out += segment(apex[0], apex[1], 228, 250, MAGENTA, 3, dash="9 5")
    out += segment(apex[0], apex[1], 592, 250, MAGENTA, 3, dash="9 5")
    out += label(410, 300, "K", BLUE, 18, weight="700")
    out += label(566, 196, "K*", MAGENTA, 18, weight="700")
    out += label(700, 292, "K: solid blue", BLUE, 13, "end")
    out += label(700, 312, "K*: dashed violet", MAGENTA, 13, "end")
    out += segment(apex[0], apex[1], 512, 187, BLUE, 3, head=True)
    out += label(520, 178, "v", BLUE, 15, "start")
    out += segment(apex[0], apex[1], 528, 222, MAGENTA, 3, head=True)
    out += label(542, 234, "u", MAGENTA, 15, "start")
    out += segment(apex[0], apex[1], 263, 278, MUTED, 2, dash="4 5", head=True)
    out += label(256, 268, "u . v = 0 here", MUTED, 13, "end")
    out += label(410, 428, "K* holds every vector that makes an angle of at most ninety degrees with every vector of K", MUTED, 14)
    return out


def self_dual_cone_scene() -> str:
    out = frame(55, 100, 225, 315, "Lorentz cone")
    out += polygon([(167, 378), (115, 228), (219, 228)], "#58a6ff18", BLUE, 3)
    out += f'<ellipse cx="167" cy="228" rx="52" ry="13" fill="#58a6ff20" stroke="{BLUE}" stroke-width="2.5"/>'
    out += label(167, 405, "K = K*", GREEN, 15, weight="700")
    out += frame(297, 100, 225, 315, "PSD 2x2 slice")
    out += '<path d="M410 378 L355 228 L465 228 Z" fill="#d2a8ff16" stroke="none"/>'
    out += '<path d="M410 378 C 386 325 370 275 355 228" fill="none" stroke="#d2a8ff" stroke-width="3"/>'
    out += '<path d="M410 378 C 434 325 450 275 465 228" fill="none" stroke="#d2a8ff" stroke-width="3"/>'
    out += f'<ellipse cx="410" cy="228" rx="55" ry="14" fill="#d2a8ff20" stroke="{MAGENTA}" stroke-width="2.5"/>'
    out += label(410, 405, "K = K*", GREEN, 15, weight="700")
    out += frame(539, 100, 225, 315, "nonnegative orthant")
    out += polygon([(575, 375), (700, 375), (700, 245), (575, 245)], "#58a6ff14", BLUE, 2)
    out += segment(575, 375, 712, 375, MUTED, 2, head=True)
    out += segment(575, 375, 575, 232, MUTED, 2, head=True)
    out += label(648, 395, "x at least 0 coordinatewise", MUTED, 12)
    out += label(648, 300, "K = K*", GREEN, 15, weight="700")
    out += label(410, 428, "each of the three cones equals its own dual, so the polar of the drawn body is the body", MUTED, 14)
    return out


def dual_norm_cone_scene() -> str:
    out = frame(60, 100, 340, 300, "cone over the 1-norm ball")
    out += polygon([(230, 388), (145, 235), (315, 235)], "#58a6ff14", BLUE, 2)
    out += polygon([(230, 150), (315, 235), (230, 320), (145, 235)], "#58a6ff22", BLUE, 3)
    out += segment(230, 388, 145, 235, BLUE, 3)
    out += segment(230, 388, 315, 235, BLUE, 3)
    out += label(230, 336, "K: cone of plus and minus e1, e2", BLUE, 12)
    out += label(230, 418, "cross-section: a diamond", MUTED, 12)
    out += frame(455, 100, 340, 300, "cone over the infinity-norm ball")
    out += polygon([(625, 388), (540, 235), (710, 235)], "#d2a8ff14", MAGENTA, 2)
    out += polygon([(540, 150), (710, 150), (710, 320), (540, 320)], "#d2a8ff22", MAGENTA, 3)
    out += segment(625, 388, 540, 235, MAGENTA, 3)
    out += segment(625, 388, 710, 235, MAGENTA, 3)
    out += label(625, 336, "K*: cone of the four corners", MAGENTA, 12)
    out += label(625, 418, "cross-section: a square", MUTED, 12)
    out += label(410, 440, "each cone is the polar of the other: the 1-norm and infinity norms are dual norms", MUTED, 13)
    return out


def vector_parallelogram_scene() -> str:
    out = axes()
    ox, oy = 250, 350
    ux, uy = 180, -60
    vx, vy = 70, -170
    out += polygon([(ox, oy), (ox + ux, oy + uy), (ox + ux + vx, oy + uy + vy), (ox + vx, oy + vy)], "none", MUTED, 2, dash="6 4")
    out += segment(ox, oy, ox + ux, oy + uy, BLUE, 4, head=True)
    out += label(ox + ux - 24, oy + uy + 22, "u", BLUE, 15)
    out += segment(ox, oy, ox + vx, oy + vy, MAGENTA, 4, head=True)
    out += label(ox + vx - 24, oy + vy - 6, "v", MAGENTA, 15)
    out += segment(ox, oy, ox + ux + vx, oy + uy + vy, GREEN, 4, head=True)
    out += label(ox + ux + vx + 14, oy + uy + vy + 14, "u + v", GREEN, 15, "start")
    out += segment(ox + ux, oy + uy, ox + vx, oy + vy, AMBER, 3, dash="7 4", head=True)
    out += label(ox + 14, oy - 140, "v - u", AMBER, 14, "start")
    out += label(410, 428, "parallelogram law: the squared diagonals add to twice the squared sides", MUTED, 14)
    return out


def duality_gap_scene() -> str:
    out = axes()
    ox, oy = 410, 250
    left = [(220 + 19 * i, 168 + 0.19 * (19 * i)) for i in range(11)]
    right = [(ox, oy)] + [(ox + 20 * i, oy - 0.62 * (20 * i)) for i in range(1, 12)]
    out += curve(left, BLUE, 4)
    out += curve(right, BLUE, 4)
    out += marker(ox, oy, BLUE, 6)
    out += label(ox + 14, oy - 12, "p*", BLUE, 15, "start")
    out += segment(250, 300, 660, 222, MAGENTA, 3, dash="8 5")
    out += label(636, 206, "slope = minus lambda*", MAGENTA, 13, "end")
    out += marker(ox, 282, MAGENTA, 6)
    out += label(ox + 14, 306, "d*", MAGENTA, 15, "start")
    out += segment(ox, 250, ox, 282, AMBER, 4)
    out += label(ox - 16, 274, "gap", AMBER, 14, "end")
    out += label(410, 428, "the best affine lower bound touches the value curve away from the optimum, so d* stays below p*", MUTED, 14)
    return out


def pinhole_camera_scene() -> str:
    out = segment(150, 392, 740, 392, MUTED, 2, head=True)
    out += label(752, 398, "t", MUTED, 15)
    out += label(330, 412, "t = 1", MUTED, 13)
    out += label(608, 412, "t = 3", MUTED, 13)
    out += marker(150, 250, AMBER, 7)
    out += label(140, 232, "pinhole", AMBER, 13, "end")
    out += polygon([(330, 135), (356, 160), (356, 385), (330, 360)], "#d2a8ff16", MAGENTA, 3)
    out += label(343, 122, "image plane", MAGENTA, 13)
    out += segment(600, 175, 600, 325, BLUE, 4)
    out += segment(600, 325, 600, 175, BLUE, 4, head=True)
    out += label(600, 160, "object", BLUE, 14)
    out += segment(150, 250, 600, 175, BLUE, 2)
    out += segment(150, 250, 600, 325, BLUE, 2)
    out += segment(330, 220, 330, 278, GREEN, 5)
    out += label(300, 306, "shadow on the plane", GREEN, 13, "end")
    out += label(410, 440, "the plane stands between pinhole and object, and each object point maps to x over t", MUTED, 13)
    return out


def perspective_domain_scene() -> str:
    out = '<rect x="120" y="150" width="620" height="240" fill="#58a6ff0e" stroke="none"/>'
    out += segment(120, 390, 740, 390, MUTED, 2, head=True)
    out += label(728, 412, "t = 0", MUTED, 14)
    out += segment(410, 390, 410, 150, MUTED, 2, head=True)
    out += label(428, 162, "t", MUTED, 15)
    out += label(150, 172, "domain: t positive", BLUE, 14, "start")
    out += marker(410, 390, RED, 6, hollow=True)
    out += label(392, 412, "t = 0 is excluded", RED, 13, "end")
    out += segment(250, 330, 700, 330, GREEN, 3, head=True)
    out += marker(250, 330, GREEN, 6)
    out += label(250, 318, "point at t = 1", GREEN, 13)
    out += label(600, 312, "value x over t = 1", GREEN, 13)
    out += segment(250, 296, 700, 186, RED, 3, dash="7 4", head=True)
    out += label(660, 172, "as t goes to 0 the value runs off", RED, 13, "end")
    out += label(410, 440, "the perspective map is defined only for positive depth; near t = 0 the projected value is unbounded", MUTED, 13)
    return out


def composition_block_scene() -> str:
    out = frame(60, 200, 130, 90, "")
    out += label(125, 252, "x", TEXT, 20)
    out += segment(196, 245, 246, 245, GREEN, 3, head=True)
    out += frame(252, 180, 186, 130, "")
    out += label(345, 226, "affine g", GREEN, 15)
    out += label(345, 250, "(A x + b,", GREEN, 13)
    out += label(345, 270, "c . x + d)", GREEN, 13)
    out += segment(444, 245, 494, 245, MAGENTA, 3, head=True)
    out += frame(500, 180, 176, 130, "")
    out += label(588, 226, "perspective", MAGENTA, 15)
    out += label(588, 250, "divide by the", MAGENTA, 13)
    out += label(588, 270, "last coordinate", MAGENTA, 13)
    out += segment(682, 245, 726, 245, AMBER, 3, head=True)
    out += label(762, 252, "f(x)", AMBER, 16)
    out += label(410, 350, "the composite of an affine map and the perspective map is linear-fractional", MUTED, 13)
    out += label(410, 372, "its domain keeps c . x + d positive", MUTED, 13)
    out += label(410, 428, "convexity of the result follows from the convexity of the two blocks", MUTED, 14)
    return out


def division_counterexample_scene() -> str:
    out = frame(55, 100, 340, 300, "convex domain")
    out += segment(110, 290, 350, 290, MUTED, 2, head=True)
    out += segment(196, 180, 196, 372, MUTED, 2, head=True)
    out += polygon([(216, 226), (326, 226), (326, 354), (216, 354)], "#58a6ff20", BLUE, 3)
    out += label(271, 212, "1 at most x at most 2", BLUE, 12)
    out += segment(196, 290, 340, 290, RED, 2.5, dash="6 4")
    out += label(240, 310, "y = 0 cuts the set", RED, 12, "start")
    out += label(271, 380, "the square is convex", MUTED, 12)
    out += segment(410, 250, 452, 250, GREEN, 3, head=True)
    out += label(431, 236, "x over y", GREEN, 12)
    out += frame(470, 100, 320, 300, "image of the square")
    out += segment(490, 265, 770, 265, MUTED, 2, head=True)
    out += segment(494, 265, 596, 265, RED, 6)
    out += segment(676, 265, 770, 265, RED, 6)
    out += label(596, 252, "minus 1", RED, 12, "end")
    out += label(676, 252, "1", RED, 12, "start")
    out += label(636, 292, "no point lands here", AMBER, 12)
    out += label(636, 330, "two disjoint rays", RED, 13)
    out += label(410, 428, "the image of a convex set under x over y is not convex: a segment across the gap leaves it", MUTED, 14)
    return out


def image_preimage_ball_scene() -> str:
    out = frame(55, 100, 350, 300, "image: a ball becomes an ellipsoid")
    out += f'<circle cx="150" cy="310" r="46" fill="none" stroke="{BLUE}" stroke-width="2.5" stroke-dasharray="6 4"/>'
    out += label(150, 232, "unit ball", BLUE, 13)
    out += segment(200, 290, 250, 262, GREEN, 3, head=True)
    out += label(225, 248, "A", GREEN, 14)
    out += f'<ellipse cx="310" cy="262" rx="66" ry="30" transform="rotate(-18 310 262)" fill="#d2a8ff18" stroke="{MAGENTA}" stroke-width="3"/>'
    out += label(310, 350, "image: an ellipsoid", MAGENTA, 13)
    out += frame(455, 100, 335, 300, "preimage: a ball becomes a slab")
    out += f'<circle cx="706" cy="230" r="38" fill="none" stroke="{BLUE}" stroke-width="2.5" stroke-dasharray="6 4"/>'
    out += label(706, 180, "target ball", BLUE, 13)
    out += polygon([(490, 300), (560, 262), (620, 300), (550, 338)], "#e3b34118", AMBER, 2, dash="6 4")
    out += label(560, 368, "preimage: a slab", AMBER, 13)
    out += label(410, 428, "both directions keep convexity: affine maps send convex sets forward and backward to convex sets", MUTED, 14)
    return out


def warping_grid_scene() -> str:
    out = frame(55, 100, 335, 300, "regular grid")
    for i in range(5):
        x = 80 + 65 * i
        out += segment(x, 155, x, 380, BLUE, 1.5)
    for j in range(5):
        y = 380 - 56 * j
        out += segment(80, y, 340, y, BLUE, 1.5)
    out += label(210, 402, "cells are squares", MUTED, 12)
    out += frame(430, 100, 340, 300, "warped by a linear-fractional map")
    for i in range(5):
        bottom_x = 455 + 70 * i
        top_x = 615 + (bottom_x - 615) * 0.526
        out += segment(bottom_x, 380, top_x, 155, MAGENTA, 1.5)
    for level in (0.0, 0.204, 0.345, 0.448, 0.526):
        y = 380 - (level / 0.526) * 225
        right_x = 455 + 280 * (1 - 0.9 * level)
        out += segment(455, y, right_x, y, MAGENTA, 1.5)
    out += label(600, 402, "cells are trapezoids", MUTED, 12)
    corners = [(455, 380), (735, 380), (702, 155), (455, 155)]
    for px, py in corners:
        out += marker(px, py, MUTED, 4)
    for i in range(2):
        bottom_a, bottom_b = 455 + 70 * i, 455 + 70 * (i + 1)
        top_a = 615 + (bottom_a - 615) * 0.526
        top_b = 615 + (bottom_b - 615) * 0.526
        level = 0.204
        frac = level / 0.526
        y_top = 380 - frac * 225
        out += polygon([(bottom_a, 380), (bottom_b, 380), (bottom_b + (top_b - bottom_b) * frac, y_top), (bottom_a + (top_a - bottom_a) * frac, y_top)], "#d2a8ff22", MAGENTA, 2)
    out += label(560, 300, "a cell of the warp", MAGENTA, 12)
    out += label(410, 428, "the vertical lines converge at the vanishing point; parallel lines of the plane stay parallel", MUTED, 14)
    return out
FIGURE_PREFIX = re.compile(r"^\s*Figure\s*\d*[a-z]?\s*[:.\u2014-]\s*", re.I)


def accessible_description(entry: dict) -> str:
    """Return plain-language <desc> text: no figure numbering, no TeX a screen reader would spell out."""
    text = (entry.get("description") or entry["title"]).strip()
    text = FIGURE_PREFIX.sub("", text)
    text = text.replace("$", " ").replace("\\", " ")
    text = re.sub(r"\s+", " ", text).strip()
    if "$" in text or "\\" in text:
        raise ValueError(f"{entry['id']}: description still contains TeX markup")
    return text


def render(entry: dict) -> str:
    name = entry["id"].lower()
    title = entry["title"]
    description = accessible_description(entry)
    if name == "four-fundamental-subspaces": scene = four_subspaces()
    elif name.startswith("determinant-"): scene = determinant_scene(name)
    elif name in {"diagonalization-eigenbasis","trace-sum-eigenvalues-constant","operator-norm-geometry","conditioning-geometry","zig-zag-ill-conditioning"}: scene = eigen_scene(name)
    elif name == "norm-balls": scene = norm_balls()
    elif name == "supporting-hyperplanes-l1-linf-three-panels": scene = support_norms()
    elif name == "gram-schmidt-orthogonalization": scene = gram_schmidt()
    elif name in {"projection-onto-affine-set","least-squares-orthogonal-projection","orthonormal-coordinates"}: scene = projection_scene(name)
    elif name == "schur-complement-block": scene = schur_scene()
    elif name == "ellipsoid-axes": scene = ellipsoid_axes()
    elif name == "psd-cone-3d": scene = psd_cone()
    elif name == "spectrahedron": scene = spectrahedron()
    elif name in {"affine-subspace","convex-vs-nonconvex","convex-hull","convex-hull-nonconvex","caratheodory","convex-intersection","polyhedron-construction","trig-poly-intersection","gonzo-shape"}: scene = set_scene(name)
    elif name in {"indicator-function","convex-composition-case1","convex-composition-case2","epigraph-dual-norm"}: scene = function_scene(name)
    elif name in {"affine-image-projection","affine-preimage-cone","image-vs-preimage-ball","division-counterexample","pinhole-camera","perspective-domain","composition-maps","warping-grid"}: scene = affine_map_scene(name)
    elif name == "minkowski-sum-difference": scene = minkowski_scene()
    elif name == "matrix-inequality-cone": scene = matrix_order_scene()
    elif name == "minimum-vs-minimal": scene = minimal_scene()
    elif any(k in name for k in ("cone","dual-cone","self-dual","generalized-inequality")): scene = cone_scene(name)
    elif any(k in name for k in ("hyperplane","halfspace","supporting")): scene = hyperplane_scene(name)
    elif name in {"vector-parallelogram","linear-combination-span","vector-projection","convex-function-chord","optimization-hierarchy","least-squares-fit","least-squares-qr","span-affine-convex","strict-separation","lp-feasible-region","duality-lagrangian","duality-farkas","duality-gap","duality-kkt","complementary-slackness","duality-saddle","duality-sensitivity","armijo-line-search","coordinate-descent-l1","newton-quadratic-model","preconditioning-geometry"}: scene = supplemental_scene(name)
    else: scene = set_scene(name)

    title_lines = wrap(title, width=66)[:2]
    title_svg = "".join(
        f'<text x="410" y="{38 + i*19}" fill="{TEXT}" font-family="system-ui,sans-serif" font-size="15" font-weight="600" text-anchor="middle">{esc(line)}</text>'
        for i, line in enumerate(title_lines)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 460" role="img" aria-labelledby="title desc">
<title id="title">{esc(title)}</title><desc id="desc">{esc(description)}</desc>
<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="{BLUE}"/></marker><marker id="arrow-muted" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="#6e7681"/></marker></defs>
<rect width="820" height="460" rx="18" fill="{BG}"/><rect x="16" y="16" width="788" height="428" rx="14" fill="{PANEL}" stroke="{GRID}"/>
{title_svg}
<g font-family="system-ui,sans-serif">{scene}</g></svg>'''


def main() -> int:
    ap=argparse.ArgumentParser(); ap.add_argument("--check",action="store_true"); args=ap.parse_args()
    entries=json.loads(MANIFEST.read_text(encoding="utf-8")); OUT.mkdir(parents=True,exist_ok=True); drift=[]
    expected=set()
    for entry in entries:
        target=OUT/f"{entry['id']}.svg"; expected.add(target.name); content=render(entry)
        if args.check:
            if not target.exists() or target.read_text(encoding="utf-8")!=content:
                drift.append(str(target.relative_to(ROOT)))
            else:
                try:
                    ET.fromstring(content)
                except ET.ParseError as exc:
                    drift.append(f"{target.relative_to(ROOT)} (invalid XML: {exc})")
        else:
            target.write_text(content,encoding="utf-8")
            ET.fromstring(content)
    if not args.check:
        for stale in OUT.glob("*.svg"):
            if stale.name not in expected: stale.unlink()
    if drift:
        print("Generated figure drift:"); print("\n".join(f"- {x}" for x in drift)); return 1
    print(f"{'Verified' if args.check else 'Generated'} {len(entries)} semantic SVG teaching figures."); return 0

if __name__=="__main__": raise SystemExit(main())

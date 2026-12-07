#!/usr/bin/env python3
"""Generate lightweight, semantically specific SVG teaching figures."""
from __future__ import annotations

import argparse
import html
import json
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
    return axes() + """
    <rect x="215" y="205" width="120" height="120" fill="#58a6ff20" stroke="#58a6ff" stroke-width="3"/>
    <polygon points="500,325 665,325 620,165 455,165" fill="#d2a8ff20" stroke="#d2a8ff" stroke-width="3"/>
    <line x1="350" y1="265" x2="440" y2="265" stroke="#56d364" stroke-width="3" marker-end="url(#arrow)"/>
    <text x="395" y="245" fill="#56d364" font-size="15" text-anchor="middle">A</text>
    <text x="275" y="350" fill="#58a6ff" font-size="15" text-anchor="middle">area 1</text>
    <text x="560" y="350" fill="#d2a8ff" font-size="15" text-anchor="middle">area |det(A)|</text>
    <path d="M455 165 l25 0 l-7 24" fill="none" stroke="#e3b341" stroke-width="2"/>
    <text x="560" y="125" fill="#9da7b3" font-size="14" text-anchor="middle">orientation flips when det(A) changes sign</text>
    """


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
    base = axes() + '<circle cx="300" cy="260" r="72" fill="#58a6ff18" stroke="#58a6ff" stroke-width="3"/>' + arrow(390,260,470,260,GREEN,"A") + '<ellipse cx="585" cy="260" rx="120" ry="48" fill="#d2a8ff18" stroke="#d2a8ff" stroke-width="3" transform="rotate(-18 585 260)"/>' + arrow(585,260,688,226,AMBER,"sigma1") + arrow(585,260,565,311,RED,"sigma2")
    if "diagonal" in kind:
        base += '<text x="585" y="120" fill="#9da7b3" font-size="14" text-anchor="middle">in the eigenbasis, the map scales coordinate axes independently</text>'
    if "conditioning" in kind or "zig-zag" in kind:
        base += '<polyline points="470,330 540,220 600,310 650,235 690,285" fill="none" stroke="#ff7b72" stroke-width="3" stroke-dasharray="7 4"/><text x="590" y="385" fill="#ff7b72" font-size="14" text-anchor="middle">large axis ratio -> sensitive solution / zig-zag gradient path</text>'
    return base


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
    <g transform="translate(85,125)"><polygon points="120,0 240,120 120,240 0,120" fill="#58a6ff18" stroke="#58a6ff" stroke-width="3"/><line x1="195" y1="0" x2="315" y2="120" stroke="#e3b341" stroke-width="3"/><text x="120" y="275" fill="#58a6ff" font-size="15" text-anchor="middle">l1 ball, l-infinity dual</text></g>
    <g transform="translate(470,125)"><rect x="0" y="0" width="240" height="240" fill="#d2a8ff18" stroke="#d2a8ff" stroke-width="3"/><line x1="180" y1="-45" x2="285" y2="60" stroke="#e3b341" stroke-width="3"/><text x="120" y="275" fill="#d2a8ff" font-size="15" text-anchor="middle">l-infinity ball, l1 dual</text></g>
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
    scene = axes()
    if "affine-set" in kind:
        scene += '<line x1="180" y1="310" x2="690" y2="160" stroke="#58a6ff" stroke-width="4"/><line x1="180" y1="355" x2="690" y2="205" stroke="#6e7681" stroke-width="2" stroke-dasharray="5 4"/><text x="610" y="145" fill="#58a6ff" font-size="14">affine set x0+V</text><text x="610" y="225" fill="#9da7b3" font-size="14">parallel subspace V</text>'
    else:
        scene += '<line x1="190" y1="330" x2="690" y2="150" stroke="#58a6ff" stroke-width="4" opacity=".8"/>'
    scene += '<circle cx="540" cy="105" r="7" fill="#e3b341"/><circle cx="515" cy="213" r="7" fill="#56d364"/>' + arrow(540,105,515,213,RED,"residual") + '<path d="M515 213 l18 7 l7 -18" fill="none" stroke="#e6edf3" stroke-width="2"/>'
    return scene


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
    # hull/polyhedron/generic convex-set geometry
    scene = axes() + '<polygon points="230,315 270,190 390,155 465,230 425,335 310,355" fill="#58a6ff22" stroke="#58a6ff" stroke-width="3"/>'
    scene += '<g fill="#e6edf3">' + ''.join(f'<circle cx="{x}" cy="{y}" r="5"/>' for x,y in [(250,305),(290,225),(342,275),(390,174),(420,270),(365,330)]) + '</g>'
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
    scene = axes() + '<path d="M360 350 L500 135 L640 350 Z" fill="#58a6ff20" stroke="#58a6ff" stroke-width="3"/><ellipse cx="500" cy="350" rx="140" ry="28" fill="#58a6ff18" stroke="#58a6ff" stroke-width="2"/>'
    if "generalized-inequality" in kind:
        scene += '<circle cx="465" cy="260" r="7" fill="#e6edf3"/><circle cx="560" cy="220" r="7" fill="#e6edf3"/>' + arrow(465,260,560,220,GREEN,"y-x in K")
    elif "dual" in kind or "self-dual" in kind:
        scene += arrow(500,350,585,205,MAGENTA,"K*") + arrow(500,350,455,235,GREEN,"K")
    elif "cone-zoo" in kind:
        scene += '<line x1="200" y1="350" x2="250" y2="225" stroke="#56d364" stroke-width="3"/><line x1="250" y1="225" x2="300" y2="350" stroke="#56d364" stroke-width="3"/><line x1="680" y1="250" x2="680" y2="350" stroke="#d2a8ff" stroke-width="12"/>'
    return scene


def affine_map_scene(kind: str) -> str:
    if kind == "affine-image-projection":
        return '<g transform="translate(95,120)"><polygon points="20,200 70,45 200,25 245,115 185,220 75,240" fill="#58a6ff25" stroke="#58a6ff" stroke-width="3"/><text x="130" y="270" fill="#58a6ff" font-size="15" text-anchor="middle">source convex set</text></g>' + arrow(375,235,470,235,GREEN,"P") + '<g transform="translate(500,145)"><polygon points="20,160 65,45 180,65 220,145 155,220 55,210" fill="#d2a8ff25" stroke="#d2a8ff" stroke-width="3"/><text x="120" y="255" fill="#d2a8ff" font-size="15" text-anchor="middle">affine image</text></g>'
    if kind == "affine-preimage-cone":
        return '<path d="M505 120 L350 350 L660 350 Z" fill="#58a6ff18" stroke="#58a6ff" stroke-width="3"/><polygon points="210,255 610,185 675,245 275,315" fill="#d2a8ff18" stroke="#d2a8ff" stroke-width="3"/><ellipse cx="472" cy="250" rx="120" ry="28" transform="rotate(-10 472 250)" fill="#56d36440" stroke="#56d364" stroke-width="4"/><text x="490" y="390" fill="#56d364" font-size="15" text-anchor="middle">preimage = affine slice satisfying Ax+b in K</text>'
    if kind in {"perspective-domain", "pinhole-camera"}:
        return '<circle cx="185" cy="235" r="7" fill="#e3b341"/><line x1="185" y1="235" x2="620" y2="130" stroke="#58a6ff" stroke-width="2"/><line x1="185" y1="235" x2="620" y2="340" stroke="#58a6ff" stroke-width="2"/><line x1="455" y1="95" x2="455" y2="375" stroke="#d2a8ff" stroke-width="4"/><rect x="590" y="150" width="100" height="170" fill="#58a6ff15" stroke="#58a6ff" stroke-width="3"/><text x="455" y="395" fill="#d2a8ff" font-size="14" text-anchor="middle">divide by positive depth t: (x,t) -> x/t</text>'
    # generic affine/linear-fractional map: show domain and image but keep the mechanism explicit
    return '<rect x="150" y="170" width="140" height="140" fill="#58a6ff20" stroke="#58a6ff" stroke-width="3"/>' + arrow(315,240,455,240,GREEN,"map") + '<polygon points="500,320 680,320 635,160 455,160" fill="#d2a8ff20" stroke="#d2a8ff" stroke-width="3"/>'


def minkowski_scene() -> str:
    return axes() + '<polygon points="220,315 250,230 335,205 380,280 325,340" fill="#58a6ff25" stroke="#58a6ff" stroke-width="3"/><circle cx="480" cy="265" r="55" fill="#d2a8ff20" stroke="#d2a8ff" stroke-width="3"/>' + arrow(400,270,455,270,GREEN,"+") + '<polygon points="560,330 600,205 715,175 770,285 690,365" fill="#56d36425" stroke="#56d364" stroke-width="3"/><text x="660" y="395" fill="#56d364" font-size="14" text-anchor="middle">A+B: translate A by every point of B</text>'


def matrix_order_scene() -> str:
    return '<g transform="translate(115,155)"><rect width="170" height="150" rx="10" fill="#58a6ff18" stroke="#58a6ff" stroke-width="3"/><text x="85" y="70" fill="#58a6ff" font-size="28" text-anchor="middle">A</text></g><text x="330" y="240" fill="#e6edf3" font-size="28">preceq</text><g transform="translate(390,155)"><rect width="170" height="150" rx="10" fill="#d2a8ff18" stroke="#d2a8ff" stroke-width="3"/><text x="85" y="70" fill="#d2a8ff" font-size="28" text-anchor="middle">B</text></g>' + arrow(585,230,680,230,GREEN,"subtract") + '<text x="635" y="275" fill="#56d364" font-size="17" text-anchor="middle">B-A PSD</text>'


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
        scene += arrow(260,300,430,215,GREEN,"inner") + arrow(430,215,610,170,MAGENTA,"outer")
    return scene



def supplemental_scene(kind: str) -> str:
    """Object-specific diagrams used to replace provenance-unknown legacy media."""
    if kind == "vector-parallelogram":
        return axes() + arrow(220,330,420,230,BLUE,"u") + arrow(220,330,330,150,MAGENTA,"v") + arrow(220,330,530,50,GREEN,"u+v") + '<line x1="420" y1="230" x2="530" y2="50" stroke="#6e7681" stroke-width="2" stroke-dasharray="6 5"/><line x1="330" y1="150" x2="530" y2="50" stroke="#6e7681" stroke-width="2" stroke-dasharray="6 5"/>'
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
        return axes() + '<line x1="180" y1="175" x2="670" y2="175" stroke="#58a6ff" stroke-width="4"/><line x1="180" y1="305" x2="670" y2="305" stroke="#d2a8ff" stroke-width="4"/><line x1="600" y1="175" x2="600" y2="305" stroke="#e3b341" stroke-width="4"/><text x="690" y="180" fill="#58a6ff" font-size="14">p*</text><text x="690" y="310" fill="#d2a8ff" font-size="14">d*</text><text x="615" y="245" fill="#e3b341" font-size="14">gap p*-d*</text>'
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

def render(entry: dict) -> str:
    name = entry["id"].lower()
    title = entry["title"]
    description = entry.get("description") or title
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

    title_lines = wrap(title, width=58)[:2]
    title_svg = "".join(
        f'<text x="410" y="{40 + i*20}" fill="{TEXT}" font-family="system-ui,sans-serif" font-size="18" font-weight="650" text-anchor="middle">{esc(line)}</text>'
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

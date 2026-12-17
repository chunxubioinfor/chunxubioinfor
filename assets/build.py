#!/usr/bin/env python3
"""Build the "Chunxu City" README artwork in commit-diorama's metropolis style.

Usage: python3 assets/build.py   (writes the SVGs next to this file)
Needs commit-diorama: `pip install git+https://github.com/chunxubioinfor/commit-diorama`,
or a checkout next to this repository (../commit-diorama).
"""
import datetime
import math
import os
import random
import sys
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
try:
    import commit_diorama  # noqa: F401
except ImportError:
    sys.path.insert(0, os.path.join(HERE, "..", "..", "commit-diorama"))

from commit_diorama.engine import FONT, clouds, compact, faces, shade  # noqa: E402
from commit_diorama.themes.city import common  # noqa: E402
from commit_diorama.themes.city.common import (  # noqa: E402
    CAR_COLORS, D, GLASS, GREENS, Q, box, car, fq, glaze, lamp, line, multi, poly, rq, tile, top_quad, tower, traffic, tree, windows)
from commit_diorama.themes.city.construction import construction_site  # noqa: E402
from commit_diorama.themes.city.metropolis import zoned  # noqa: E402

ACCENT, INK, SUB = "#4a6fbd", "#1f2937", "#57606a"
SKY = ("#d5eafb", "#f7fbff")
SLOPE = 5.1 / 12  # screen rise per pixel along a front face (+x world direction)


def view(ox, oy):
    """Place the world origin on screen; every city helper projects through common.Q."""
    common.OX, common.OY = ox, oy


def frame(w, h, body, defs="", bg=SKY):
    """The commit-diorama card: rounded, sky gradient, subtle border."""
    return compact(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">'
        f'<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{bg[0]}"/>'
        f'<stop offset="1" stop-color="{bg[1]}"/></linearGradient>'
        f'<clipPath id="clip"><rect width="{w}" height="{h}" rx="18"/></clipPath>{defs}</defs>'
        f'<g clip-path="url(#clip)"><rect width="{w}" height="{h}" fill="url(#bg)"/>{body}</g>'
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="#d0d7de" stroke-opacity=".7"/></svg>')


def face_text(x, y, z, text, size, fill, weight=700, anchor="start", spacing=0):
    """Text painted on a front (+y) face: it runs along the +x world direction, starting at world point (x, y, z)."""
    sx, sy = Q(x, y, z)
    return (f'<text transform="matrix(1 {SLOPE:.4f} 0 1 {sx:.1f} {sy:.1f})" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" letter-spacing="{spacing}" fill="{fill}">{escape(text)}</text>')


def blink(dur, begin=0.0, low=.15):
    return f'<animate attributeName="opacity" values="1;{low};1" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'


def slab(x0, x1, y0, y1, top="#d6dbe1", depth=6):
    return box(x0, x1, y0, y1, -depth, 0, (top, "#a4adb8", "#8a94a1"))


# ---------- banner ----------

def sky(rng, w, n, ys, scale=.8):
    """Clouds drifting across a card of width w (engine.clouds assumes the 900 px card)."""
    return clouds(rng, n, ys, scale).replace(";980 ", f";{w + 80} ")


def banner():
    """A calm name card: the name, a welcome line and a quiet flat skyline along the bottom."""
    rng = random.Random(3)
    w, h = 900, 220
    skyline = ""
    for color, base, tall, gap in (("#dce8f6", 34, 52, 2), ("#c9dbf0", 16, 32, 4)):
        x = -10
        while x < w + 10:
            bw = rng.randint(16, 42)
            calm = min(1, abs(x + bw / 2 - w / 2) / 330)  # lower under the text, taller towards the sides
            bh = rng.randint(base // 2, base) + calm * (tall - base)
            skyline += f'<rect x="{x}" y="{h - bh:.0f}" width="{bw}" height="{bh:.0f}" fill="{color}"/>'
            if color == "#c9dbf0" and bw > 30 and rng.random() < .3:  # a few stepped roofs
                skyline += f'<rect x="{x + bw / 4:.0f}" y="{h - bh - 7:.0f}" width="{bw / 2:.0f}" height="8" fill="{color}"/>'
            x += bw + gap
    # one tall tower with a slowly blinking light, the only motion on the card
    tx = 742
    skyline += (f'<rect x="{tx}" y="{h - 70}" width="22" height="70" fill="#c9dbf0"/>'
                f'<path d="M{tx + 11} {h - 70}v-14" stroke="#c9dbf0" stroke-width="2"/>'
                f'<circle cx="{tx + 11}" cy="{h - 85}" r="2.2" fill="#f87171">{blink(3.0, 0, .25)}</circle>')
    text = (f'<text x="{w / 2}" y="104" text-anchor="middle" font-size="58" font-weight="800" letter-spacing="-1.5" '
            f'fill="{INK}">Chunxu Han</text>'
            f'<text x="{w / 2}" y="140" text-anchor="middle" font-size="17" font-weight="600" letter-spacing=".4" '
            f'fill="{ACCENT}">Welcome to my city</text>')
    return frame(w, h, skyline + text)


# ---------- landmark cards ----------

def card440(title, tagline, scene):
    """One landmark: a building scene plus its title and a one-line description."""
    w, h = 440, 300
    text = (f'<text x="26" y="44" font-size="24" font-weight="800" letter-spacing="-.4" fill="{INK}">{escape(title)}</text>')
    for k, part in enumerate(tagline):
        text += f'<text x="26" y="{68 + 18 * k}" font-size="13.5" fill="{SUB}">{escape(part)}</text>'
    return frame(w, h, sky(random.Random(len(title)), w, 2, (112, 160)) + scene + text)


def plot(x0, x1, y0, y1, rng, trees=()):
    out = slab(x0, x1, y0, y1, "#dfe3e8", 4)
    out += poly(top_quad(x0 + .1, x1 - .1, y0 + .1, y1 - .1, 0.01), "#9fd17c")
    for tx, ty in trees:
        out += tree(tx, ty, 0, .62, rng.choice(GREENS))
    return out


def scaled(content, s, anchor, at):
    """Scale content drawn in world space about a screen anchor and place that anchor at `at`."""
    return (f'<g transform="translate({at[0] - s * anchor[0]:.1f} {at[1] - s * anchor[1]:.1f}) scale({s})">{content}</g>')


def lit_windows(quads, rng, color="#fde68a", share=.18):
    out = ""
    for q in quads:
        if rng.random() < share:
            out += poly(q, color, f' opacity="0"').replace("/>", f'><animate attributeName="opacity" values="0;.9;.9;0;0" '
                                                         f'keyTimes="0;.1;.5;.6;1" dur="{rng.uniform(5, 9):.1f}s" '
                                                         f'begin="{rng.uniform(0, 6):.1f}s" repeatCount="indefinite"/></path>')
    return out


def landmark_dailyjobmatch():
    rng = random.Random(21)
    view(0, 0)
    x0, x1, y0, y1, h = 0.0, 1.5, 0.0, 1.5, 76
    scene = plot(-1.1, 2.6, -1.1, 2.6, rng, trees=[(-.6, 2.2), (2.2, -.6), (2.2, 2.2)])
    scene += tower(x0, x1, y0, y1, "#6f9bd6", h, rng, "antenna")
    f, r = windows(x0, x1, y0, y1, 3, h * .58 - 2, 4, 3, floor=3, win=1.3, pad=.12)
    scene += lit_windows(f + r, rng)
    # rooftop billboard with the star count
    a, b, zb = x0 + .25, x1 - .25, h + 4
    scene += box(a + .15, a + .25, .7, .8, h, zb, faces("#4b5563", .3, .2)) + box(b - .25, b - .15, .7, .8, h, zb, faces("#4b5563", .3, .2))
    scene += box(a - .25, b + .25, .68, .82, zb, zb + 10, ("#e5e7eb", "#1f2937", "#111827"))
    scene += face_text((a + b) / 2, .82, zb + 2.4, "★ 207", 6.6, "#fde047", 800, "middle")
    for k in range(5):
        bx, by = Q(a - .2 + k * (b - a + .4) / 4, .82, zb + 10.2)
        scene += f'<circle cx="{bx:.1f}" cy="{by:.1f}" r=".7" fill="#fde047">{blink(1.0, -.5 * (k % 2), .2)}</circle>'
    base = Q(.75, .75)
    return card440("DailyJobMatch", ["n8n + LLM: LinkedIn jobs ranked", "against your CV, every day"],
                   scaled(scene, 2.55, base, (318, 262)))


def diorama_load(content_at):
    """A mini metropolis tile hanging from the crane hook (drawn around the origin)."""
    rng = random.Random(3)
    out = box(-.55, .55, -.55, .55, -1.6, 0, ("#9fd17c", "#a4adb8", "#8a94a1"), q=D)
    for bx, by, hh, col in ((-.3, -.3, 4, "#a5bfe4"), (.05, -.3, 7, "#7fa2d8"), (-.3, .1, 2.6, "#f6ead7"), (.15, .15, 3.2, "#e3cfae")):
        out += box(bx, bx + .25, by, by + .25, 0, hh, faces(col, .4, .15), q=D)
    out += f'<path d="M0 -14L-4 -1M0 -14L4 1M0 -14L0 -9" stroke="#374151" stroke-width=".5" fill="none"/>'
    return out


def crane(x, y, mast, dur=10.0):
    """Tower crane swinging a hanging diorama tile (crane from the construction theme, with a custom load)."""
    out = box(x - .09, x + .09, y - .09, y + .09, 0, mast, faces("#f4c430", .3, .2))
    zig = "M" + "L".join("%.1f %.1f" % Q(x + (-.09 if k % 2 else .09), y + .09, k * 4) for k in range(int(mast / 4) + 1))
    out += f'<path d="{zig}" stroke="#b7860b" stroke-width=".6" fill="none"/>'
    out += box(x - .17, x + .17, y - .17, y + .17, mast, mast + 3.6, faces("#f4c430", .3, .2))
    out += poly(fq(x - .17, x + .17, y + .17, .2, .8, mast + 1.2, mast + 3), "#bfe3f5")
    out += line(Q(x, y, mast + 3.6), Q(x, y, mast + 11), "#e0a800", 1.4)
    zj, L = mast + 2.6, 2.6
    ths = [-.9 + .55 * math.sin(2 * math.pi * k / 12) for k in range(13)]

    def pts(r, z=zj):
        return [Q(x + r * math.cos(t), y + r * math.sin(t), z) for t in ths]

    tips, backs, trol, loads = pts(L), pts(-.42 * L), pts(.72 * L), pts(.72 * L, zj - 22)
    an = f'dur="{dur}s" repeatCount="indefinite"'

    def vals(ps, k):
        return ";".join(f"{p[k]:.1f}" for p in ps)

    mx, my = Q(x, y, zj)
    out += (f'<line x1="{mx:.1f}" y1="{my:.1f}" x2="{backs[0][0]:.1f}" y2="{backs[0][1]:.1f}" stroke="#d9a514" stroke-width="2.6">'
            f'<animate attributeName="x2" values="{vals(backs, 0)}" {an}/><animate attributeName="y2" values="{vals(backs, 1)}" {an}/></line>')
    out += (f'<line x1="{trol[0][0]:.1f}" y1="{trol[0][1]:.1f}" x2="{loads[0][0]:.1f}" y2="{loads[0][1] - 14:.1f}" stroke="#374151" stroke-width=".6">'
            f'<animate attributeName="x1" values="{vals(trol, 0)}" {an}/><animate attributeName="y1" values="{vals(trol, 1)}" {an}/>'
            f'<animate attributeName="x2" values="{vals(loads, 0)}" {an}/>'
            f'<animate attributeName="y2" values="{";".join(f"{p[1] - 14:.1f}" for p in loads)}" {an}/></line>')
    rel = ";".join(f"{p[0] - loads[0][0]:.1f} {p[1] - loads[0][1]:.1f}" for p in loads)
    out += (f'<g transform="translate({loads[0][0]:.1f} {loads[0][1]:.1f})"><g>'
            f'<animateTransform attributeName="transform" type="translate" values="{rel}" {an}/>{diorama_load(0)}</g></g>')
    out += (f'<line x1="{mx:.1f}" y1="{my:.1f}" x2="{tips[0][0]:.1f}" y2="{tips[0][1]:.1f}" stroke="#f4c430" stroke-width="2.2">'
            f'<animate attributeName="x2" values="{vals(tips, 0)}" {an}/><animate attributeName="y2" values="{vals(tips, 1)}" {an}/></line>')
    return out


def landmark_commit_diorama():
    rng = random.Random(5)
    view(0, 0)
    scene = plot(-1.3, 2.8, -1.0, 2.4, rng, trees=[(2.4, 2.0)])
    scene += poly(top_quad(-.1, 1.8, .0, 1.5, .02), "#d9bc8f")
    scene += construction_site(0, 1.7, .1, 1.4, 7, 3.8, rng)
    for cx, cy in ((1.95, 1.9), (2.2, 1.6), (-.6, 1.9)):
        sx, sy = Q(cx, cy, .5)
        scene += (f'<path d="M{sx - 1.6:.1f} {sy:.1f}L{sx:.1f} {sy - 4.5:.1f}L{sx + 1.6:.1f} {sy:.1f}Z" fill="#f97316"/>'
                  f'<path d="M{sx - .9:.1f} {sy - 2:.1f}h1.8" stroke="#fff" stroke-width=".8"/>')
    scene += crane(-.75, -.45, 52)
    base = Q(.8, .8)
    return card440("commit-diorama", ["The tool that builds this city", "from my commits, every day"],
                   scaled(scene, 2.5, base, (300, 246)))


def helix_emblem(x0, x1, y1, z0, z1):
    """A DNA double helix inside a round badge, painted on a front face."""
    cxw = (x0 + x1) / 2
    zc = (z0 + z1) / 2
    r = (z1 - z0) / 2
    sx, sy = Q(cxw, y1, zc)
    m = f'matrix(1 {SLOPE:.4f} 0 1 {sx:.1f} {sy:.1f})'
    strands, rungs = [], []
    for side in (0, 1):
        pts = []
        for k in range(25):
            t = -r * .8 + k * (1.6 * r) / 24
            pts.append(f"{r * .45 * math.sin(t / r * math.pi * 1.2 + side * math.pi):.2f} {t:.2f}")
        strands.append(f'<path d="M{"L".join(pts)}" fill="none" stroke="{("#2da44e", ACCENT)[side]}" stroke-width=".9" stroke-linecap="round"/>')
    for k in range(7):
        t = -r * .7 + k * (1.4 * r) / 6
        a = r * .45 * math.sin(t / r * math.pi * 1.2)
        rungs.append(f'<path d="M{a:.2f} {t:.2f}L{-a:.2f} {t:.2f}" stroke="#94a3b8" stroke-width=".5"/>')
    glow = '<animate attributeName="opacity" values=".55;1;.55" dur="3s" repeatCount="indefinite"/>'
    return (f'<g transform="{m}"><circle r="{r:.1f}" fill="#ffffff" stroke="#cbd5e1" stroke-width=".6"/>'
            f'<g>{glow}{"".join(rungs)}{"".join(strands)}</g></g>')


def landmark_isoform():
    rng = random.Random(9)
    view(0, 0)
    x0, x1, y0, y1, h = 0.0, 2.6, 0.0, 1.5, 22
    scene = plot(-.9, 3.4, -.9, 2.4, rng, trees=[(-.5, 2.0), (3.0, -.5), (3.05, 1.9)])
    wall = "#eef2f6"
    scene += box(x0, x1, y0, y1, 0, h, faces(wall, .3, .14))
    f, r = windows(x0, x1, y0, y1, 6.5, h - 2, 7, 4, floor=5, win=2.6, pad=.16)
    scene += glaze([q for k, q in enumerate(f) if k % 7 not in (2, 3, 4) or q[0][1] > Q(0, y1, 13)[1]], r, "#8fb8e0", "#ffffff")
    scene += lit_windows(f + r, rng, "#e0f2fe", .15)
    scene += glaze([fq(x0, x1, y1, .38, .62, .4, 4.6)], [], "#4f6d8c")
    scene += box(x0 + .9, x1 - .9, y1, y1 + .35, 4.6, 5.4, faces("#cbd5e1", .3, .2))
    scene += helix_emblem(x0 + .95, x1 - .95, y1, 8.5, 19.5)
    scene += box(x0 - .03, x1 + .03, y0 - .03, y1 + .03, h, h + .8, faces("#d7dee6", .25, .15))
    scene += poly(top_quad(x0 + .05, x1 - .05, y0 + .05, y1 - .05, h + .8), "#b8c2cc")
    # observatory dome and a dish on the roof
    dx, dy = Q(.75, .6, h + .8)
    scene += (f'<path d="M{dx - 9:.1f} {dy:.1f}a9 9 0 0 1 18 0z" fill="#dbe3ea"/>'
              f'<path d="M{dx - 9:.1f} {dy:.1f}a9 9 0 0 1 9 -9v9z" fill="#f4f7fa"/>'
              f'<path d="M{dx - 1.2:.1f} {dy - 8.9:.1f}h2.4v9h-2.4z" fill="#64748b"/>'
              f'<ellipse cx="{dx:.1f}" cy="{dy:.1f}" rx="9.4" ry="3.6" fill="none" stroke="#94a3b8" stroke-width=".6"/>')
    ex, ey = Q(2.0, .55, h + .8)
    scene += (f'<path d="M{ex:.1f} {ey:.1f}v-5" stroke="#64748b" stroke-width=".9"/>'
              f'<g transform="translate({ex:.1f} {ey - 5:.1f})"><g><animateTransform attributeName="transform" type="rotate" '
              f'values="-25;25;-25" dur="7s" repeatCount="indefinite"/>'
              f'<path d="M-4.5 -2.5a5 5 0 0 0 9 0z" fill="#e2e8f0" stroke="#94a3b8" stroke-width=".5"/>'
              f'<path d="M0 -1.5v-3" stroke="#64748b" stroke-width=".6"/></g></g>')
    fx, fy = Q(2.45, 1.35, h + .8)
    scene += (f'<path d="M{fx:.1f} {fy:.1f}v-11" stroke="#64748b" stroke-width=".7"/>'
              f'<circle cx="{fx:.1f}" cy="{fy - 11:.1f}" r="1.2" fill="#ef4444">{blink(1.6)}</circle>')
    base = Q(1.3, .75)
    return card440("IsoformSwitchAnalyzeR", ["Contributor · isoform switches", "with functional consequences"],
                   scaled(scene, 2.75, base, (300, 236)))


def smoke(x, y, z, rng):
    sx, sy = Q(x, y, z)
    out = ""
    for k in range(3):
        d = rng.uniform(3, 4)
        out += (f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="1.4" fill="#e5e7eb" opacity="0">'
                f'<animate attributeName="cy" values="{sy:.1f};{sy - 14:.1f}" dur="{d:.1f}s" begin="{k * d / 3:.1f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="r" values="1.2;3.2" dur="{d:.1f}s" begin="{k * d / 3:.1f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0;.8;0" dur="{d:.1f}s" begin="{k * d / 3:.1f}s" repeatCount="indefinite"/></circle>')
    return out


def workshop(x0, x1, y0, y1, wall, roof, label, rng):
    """Small workshop with a sawtooth roof, a shop window, a signboard and a smoking chimney."""
    hw = 9.0
    out = box(x0, x1, y0, y1, 0, hw, faces(wall, .3, .14))
    out += glaze([fq(x0, x1, y1, .1, .44, 1.2, 6.2)], [rq(x1, y0, y1, .2, .8, 3.4, 6.4)], "#9cc8e8", "#ffffff")
    out += poly(fq(x0, x1, y1, .58, .82, 0, 6.4), "#7a5134")
    teeth = 3
    for k in range(teeth):
        a, b = x0 + (x1 - x0) * k / teeth, x0 + (x1 - x0) * (k + 1) / teeth
        out += poly([Q(a, y0, hw), Q(a, y1, hw), Q(b, y1, hw + 4.2), Q(b, y0, hw + 4.2)], shade(roof, .15))
        out += poly([Q(b, y0, hw), Q(b, y1, hw), Q(b, y1, hw + 4.2)], "#cfe6f5")
        out += poly([Q(a, y1, hw), Q(b, y1, hw), Q(b, y1, hw + 4.2)], shade(wall, -.05))
    out += box(x1 - .35, x1 - .2, y0 + .2, y0 + .35, hw, hw + 8, faces("#a65a3e", .25, .15))
    out += smoke(x1 - .27, y0 + .27, hw + 8, rng)
    # signboard on a bracket over the shop front
    sa, sb = x0 + .06, x1 - .06
    out += box(sa, sb, y1 + .02, y1 + .1, hw - 2.4, hw + 2.2, ("#f8fafc", "#1f2937", "#111827"))
    out += face_text((sa + sb) / 2, y1 + .1, hw - 1.15, label, 3.5, "#f8fafc", 700, "middle")
    lx, ly = Q(sb - .1, y1 + .1, hw + 2.2)
    out += f'<circle cx="{lx:.1f}" cy="{ly - .8:.1f}" r=".7" fill="#4ade80">{blink(1.3, rng.uniform(0, 1))}</circle>'
    return out


def landmark_claude_skills():
    rng = random.Random(13)
    view(0, 0)
    scene = plot(-.6, 6.9, -.7, 2.1, rng, trees=[(-.3, 1.8), (6.6, -.4)])
    scene += poly(top_quad(-.5, 6.8, 1.45, 1.85, .03), "#ece4d4")
    for k, (label, wall, roof) in enumerate((("project-log", "#fde5d3", "#d4594a"), ("wrap-up", "#e2ecf8", "#5d7183"),
                                              ("testing", "#e6f1df", "#4e8a5c"))):
        x0 = k * 2.15
        scene += workshop(x0, x0 + 1.85, 0, 1.2, wall, roof, label, rng)
    base = Q(3.1, .7)
    return card440("Claude Code skills", ["Research-project workflows", "for AI coding agents"],
                   scaled(scene, 3.05, base, (292, 222)))


# ---------- metro map ----------
# A career map: time runs left to right, each line is a domain, each station a public repo at its first commit.
# Stations come from metro-data.json (public repos only); refresh it with `python3 assets/build.py --refresh-metro`.

METRO_DATA = os.path.join(HERE, "metro-data.json")
COURSERA = ["coursera_capstone", "Coursera_Data_Analysis_with_Python", "Coursera_DS", "Coursera_Python_project_for_DS", "Coursera_SQL"]
LINES = [  # name, colour, stations as (label, repos, y, label side, bend into the station: "late" = run then 45°, "early" = 45° then run)
    ("Omics research", "#2da44e", [
        ("Cell–cell communication", ["CCC", "cell-cell-communication"], 140, "up"), ("scRNA doublets", ["Doublets"], 140, "up"),
        ("PSSM motif scan", ["PSSM_projects"], 140, "up"), ("ISAR long-read", ["ISAR_long_read"], 140, "up"),
        ("IsoformSwitchAnalyzeR", ["IsoformSwitchAnalyzeR"], 140, "up"), ("Protein isoform quant", ["pro_iso_quantify"], 140, "up"),
        ("Hematopoiesis proteomics", ["Hema_Pro_Iso_DE"], 140, "up"), ("ISAR v2 paper", ["ISAR_v2_paper"], 140, "up"),
        ("scBatch", ["scBatch"], 140, "up")]),
    ("Data science", "#3b82f6", [
        ("Coursera DS (5)", COURSERA, 245, "down"), ("SQL Mastery", ["SQL_Mastery"], 245, "above"),
        ("DK bioinfo job market", ["Job_Bioinfo_DK"], 290, "up", "late")]),
    ("Automation", "#e8812f", [
        ("DailyJobMatch", ["DailyJobMatch"], 290, "left"), ("DK bioinfo job market", ["Job_Bioinfo_DK"], 290, "up"),
        ("JobSniper", ["JobSniper"], 290, "up")]),
    ("AI agents", "#8b5cf6", [
        ("DailyJobMatch", ["DailyJobMatch"], 290, "left"), ("project-log", ["project-log-skill"], 355, "up", "early"),
        ("project-wrap-up", ["project-wrap-up"], 355, "up"), ("structured-testing", ["structured-testing"], 355, "up"),
        ("commit-diorama", ["commit-diorama"], 355, "up")]),
]


def refresh_metro(user="chunxubioinfor", upstream=("IsoformAnalysisGroup/IsoformSwitchAnalyzeR",)):
    """Rewrite metro-data.json from the GitHub API: the user's public non-fork repos plus upstream contributions."""
    import json
    import re
    import subprocess

    def gh(*args):
        return subprocess.run(["gh", "api", *args], capture_output=True, text=True, check=True).stdout

    def history(full, author):
        q = f"repos/{full}/commits?per_page=1" + (f"&author={user}" if author else "")
        head, body = gh("-i", q).split("\n[", 1)
        latest = json.loads("[" + body)
        if not latest:
            return None
        m = re.search(r'page=(\d+)>; rel="last"', head)
        n = int(m.group(1)) if m else 1  # one commit per page, so the last page number is the commit count
        first = json.loads(gh(f"{q}&page={n}"))
        return {"first": first[0]["commit"]["author"]["date"][:10], "last": latest[0]["commit"]["author"]["date"][:10], "commits": n}

    rows = []
    for line in gh("--paginate", f"users/{user}/repos?per_page=100&type=owner",
                   "--jq", ".[] | select(.private | not) | select(.fork | not) | {name, language, description}").splitlines():
        r = json.loads(line)
        if r["name"] == user:
            continue
        # own repos: fall back to all commits when old ones were made under an e-mail not linked to the account
        h = history(f"{user}/{r['name']}", True) or history(f"{user}/{r['name']}", False)
        if h:
            rows.append({"repo": r["name"], **h, "language": r["language"], "description": r["description"]})
    for full in upstream:
        r = json.loads(gh(f"repos/{full}"))
        rows.append({"repo": r["name"], **history(full, True), "language": r["language"], "description": r["description"], "upstream": full})
    with open(METRO_DATA, "w", encoding="utf-8") as f:
        json.dump(sorted(rows, key=lambda d: d["first"]), f, indent=1)
    print(f"wrote {METRO_DATA} ({len(rows)} repos)")


def stations():
    """label -> (first commit date, total commits); every repo in the data file must be on the map."""
    import json
    data = {d["repo"]: d for d in json.load(open(METRO_DATA, encoding="utf-8"))}
    used = {r for _, _, stops in LINES for _, repos, *_ in stops for r in repos}
    assert used == set(data), f"repos missing from the map or the data: {sorted(used ^ set(data))}"
    return {label: (min(datetime.date.fromisoformat(data[r]["first"]) for r in repos), sum(data[r]["commits"] for r in repos))
            for _, _, stops in LINES for label, repos, *_ in stops}


def year_scale(info, x0, x1, gap=26, pad=6):
    """label -> x on a piecewise year scale: each calendar year gets an equal slice and a station sits at its real
    first-commit date, then is nudged just enough to keep neighbours on a line apart (and room for 45° bends),
    never out of its own year's slice. Returns (x per label, first year, slice width)."""
    first = min(d for d, _ in info.values()).year
    width = (x1 - x0) / (max(d for d, _ in info.values()).year - first + 1)

    def at(d):
        y0 = datetime.date(d.year, 1, 1)
        return x0 + (d.year - first + (d - y0).days / (datetime.date(d.year + 1, 1, 1) - y0).days) * width

    pos = {label: at(d) for label, (d, _) in info.items()}
    lo = {label: x0 + (d.year - first) * width + pad for label, (d, _) in info.items()}
    hi = {label: v + width - 2 * pad for label, v in lo.items()}
    for _ in range(3):  # interchanges sit on two lines, so let the constraints settle
        for _, _, stops in LINES:
            pairs = [((a[0], a[2]), (b[0], b[2])) for a, b in zip(stops, stops[1:])]
            for (a, ya), (b, yb) in pairs:
                pos[b] = min(max(pos[b], pos[a] + max(gap, abs(yb - ya) + 14)), hi[b])
            for (a, ya), (b, yb) in reversed(pairs):
                pos[a] = max(min(pos[a], pos[b] - max(gap, abs(yb - ya) + 14)), lo[a])
    assert all(lo[k] <= v <= hi[k] for k, v in pos.items()), "a station left its year"
    return pos, first, width


def route(stops):
    """Transit-map path through (x, y, bend) stops: horizontal runs and 45° diagonals with rounded corners."""
    pts = [stops[0][:2]]
    for (ax, ay, _), (bx, by, bend) in zip(stops, stops[1:]):
        k = abs(by - ay) * (1 if bx > ax else -1)
        if by != ay:
            pts.append((ax + k, by) if bend == "early" else (bx - k, ay))
        pts.append((bx, by))
    d, r = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}", 16
    for p, c, nx in zip(pts, pts[1:], pts[2:] + [None]):
        if nx is None or abs((c[0] - p[0]) * (nx[1] - c[1]) - (c[1] - p[1]) * (nx[0] - c[0])) < 1e-6:
            d += f"L{c[0]:.1f} {c[1]:.1f}"
            continue
        l1, l2 = math.dist(p, c), math.dist(c, nx)
        a = (c[0] - (c[0] - p[0]) * r / l1, c[1] - (c[1] - p[1]) * r / l1)
        b = (c[0] + (nx[0] - c[0]) * r / l2, c[1] + (nx[1] - c[1]) * r / l2)
        d += f"L{a[0]:.1f} {a[1]:.1f}Q{c[0]:.1f} {c[1]:.1f} {b[0]:.1f} {b[1]:.1f}"
    return d


def metro():
    w, h = 900, 440
    info = stations()
    xs, first_year, width = year_scale(info, 58, 790)
    seen = {}
    for _, _, stops in LINES:
        for label, *_ in stops:
            seen[label] = seen.get(label, 0) + 1
    tracks, dots, labels, drawn = [], [], [], set()
    for name, color, stops in LINES:
        pts = [(xs[st[0]], st[2], st[4] if len(st) > 4 else "late") for st in stops]
        d = route(pts)
        tracks.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
        for (label, _, y, side, *_), (sx, _, _) in zip(stops, pts):
            if label in drawn:
                continue
            drawn.add(label)
            commits = info[label][1]
            if seen[label] > 1:  # interchange
                r = 10
                dots.append(f'<rect x="{sx - 12:.1f}" y="{y - 10}" width="24" height="20" rx="10" fill="#ffffff" stroke="{INK}" stroke-width="3.2"/>')
            else:
                r = min(9.5, 5 + .9 * math.log2(commits))
                dots.append(f'<circle cx="{sx:.1f}" cy="{y}" r="{r:.1f}" fill="#ffffff" stroke="{color}" stroke-width="3"/>')
            weight = 700 if seen[label] > 1 or commits >= 14 else 500
            txt = f'font-size="12.5" font-weight="{weight}" fill="{INK}">{escape(label)}</text>'
            if side == "up":
                labels.append(f'<text transform="translate({sx + 5:.1f} {y - 16:.1f}) rotate(-45)" {txt}')
            elif side == "down":
                labels.append(f'<text transform="translate({sx + 5:.1f} {y + 24:.1f}) rotate(45)" {txt}')
            elif side == "above":
                labels.append(f'<text x="{sx:.1f}" y="{y - r - 9:.1f}" text-anchor="middle" {txt}')
            else:  # left
                labels.append(f'<text x="{sx - 18:.1f}" y="{y + 4.5:.1f}" text-anchor="end" {txt}')
    years = round((790 - 58) / width)
    axis = f'<path d="M48 400H{w - 40}" stroke="#94a3b8" stroke-opacity=".45" stroke-width="1"/>'
    for k in range(years + 1):  # ticks on the year boundaries, each year named in the middle of its slice
        axis += f'<path d="M{58 + k * width:.1f} 396v8" stroke="#94a3b8" stroke-width="1"/>'
        if k < years:
            axis += f'<text x="{58 + (k + .5) * width:.1f}" y="421" text-anchor="middle" font-size="12" fill="{SUB}">{first_year + k}</text>'
    legend = '<rect x="712" y="24" width="172" height="106" rx="10" fill="#ffffff" fill-opacity=".85" stroke="#d0d7de"/>'
    for k, (name, color, _) in enumerate(LINES):
        y = 46 + k * 22
        legend += (f'<path d="M728 {y}h24" stroke="{color}" stroke-width="7" stroke-linecap="round"/>'
                   f'<text x="762" y="{y + 4.5}" font-size="12.5" fill="{INK}">{name}</text>')
    return frame(w, h, axis + "".join(tracks) + "".join(dots) + "".join(labels) + legend)


# ---------- footer ----------

def street_tile(rng, seed_x):
    """A short metropolis street: a row of buildings, trees and lamps along a road with one car."""
    out = slab(-.3, 9.3, -.3, 2.5, "#d6dbe1", 4)
    out += multi([[Q(-.3, 1.5), Q(9.3, 1.5), Q(9.3, 2.2), Q(-.3, 2.2)]], "#5d646e")
    out += line(Q(-.3, 1.85), Q(9.3, 1.85), "#ffffff", .8, ' stroke-dasharray="3 3" opacity=".85"')
    kinds = ["house", "shop", "park", "midrise", "house", "park", "shop", "tower", "house"]
    rng.shuffle(kinds)
    for k, kind in enumerate(kinds):
        x = k
        out += tile(x, .2, "#9fd17c" if kind == "park" else "#e8e5df")
        if kind == "park":
            out += tree(x + .5, .7, .5, .6, rng.choice(GREENS))
        elif kind == "tower":
            out += tower(x + .12, x + .88, .32, 1.08, rng.choice(GLASS), 30, rng, "spire")
        else:
            out += zoned(kind, x, .2, rng.uniform(0, .5), rng)
    cars = (lambda r: car(r.choice(CAR_COLORS), True))
    out += f'<g clip-path="url(#strip{seed_x})">' + traffic((-.6, 1.7), (9.6, 1.7), 1, 16, rng, cars) + \
           traffic((9.6, 2.0), (-.6, 2.0), 1, 13, rng, cars) + '</g>'
    for x in (1.6, 4.6, 7.6):
        out += lamp(x, 2.23)
    return out


def footer():
    rng = random.Random(17)
    view(0, 0)
    s = 1.3
    defs = ""
    tiles = ""
    for k, (ax, ay) in enumerate(((10, 14), (622, 14))):
        a, b, c, d = Q(-.3, -.3, 40), Q(9.3, -.3, 40), Q(9.3, 2.5, 0), Q(-.3, 2.5, 0)
        defs += (f'<clipPath id="strip{k}"><path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}L{c[0]:.1f} {c[1]:.1f}'
                 f'L{d[0]:.1f} {d[1]:.1f}Z"/></clipPath>')
        tx, ty = ax - s * Q(-.3, 2.5)[0], 112 - s * Q(4.5, 2.5)[1] + ay
        tiles += f'<g transform="translate({tx:.1f} {ty - 6:.1f}) scale({s})">{street_tile(rng, k)}</g>'
    text = (f'<text x="450" y="58" text-anchor="middle" font-size="20" font-weight="800" letter-spacing="-.3" fill="{INK}">'
            f'Thanks for visiting Chunxu City</text>'
            f'<text x="450" y="82" text-anchor="middle" font-size="12.5" fill="{SUB}">The city above grows from my commits, rebuilt every day</text>')
    return frame(900, 120, tiles + text, defs)


ASSETS = {
    "banner.svg": banner,
    "landmark-dailyjobmatch.svg": landmark_dailyjobmatch,
    "landmark-commit-diorama.svg": landmark_commit_diorama,
    "landmark-isoformswitchanalyzer.svg": landmark_isoform,
    "landmark-claude-skills.svg": landmark_claude_skills,
    "metro.svg": metro,
    "footer.svg": footer,
}


def main():
    import xml.etree.ElementTree as ET
    if "--refresh-metro" in sys.argv:
        refresh_metro()
    for name, make in ASSETS.items():
        svg = make()
        ET.fromstring(svg)  # well-formed, or fail loudly
        assert len(svg) < 300_000, (name, len(svg))
        with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"wrote assets/{name} ({len(svg) // 1024} KB)")


if __name__ == "__main__":
    main()

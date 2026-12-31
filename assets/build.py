#!/usr/bin/env python3
"""Build the "Chunxu City" README artwork in commit-diorama's metropolis style.

Usage: python3 assets/build.py   (writes the SVGs next to this file: <name>.svg for light mode, <name>-night.svg for dark)
Needs commit-diorama 1.2.0+ (night mode): `pip install git+https://github.com/chunxubioinfor/commit-diorama`,
or a checkout next to this repository (../commit-diorama).
"""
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

from commit_diorama import night  # noqa: E402
from commit_diorama.engine import FONT, card, clouds, faces, shade  # noqa: E402
from commit_diorama.themes.city import common  # noqa: E402
from commit_diorama.themes.city.common import (  # noqa: E402
    CAR_COLORS, D, GLASS, GREENS, Q, box, car, fq, glaze, lamp, line, multi, poly, rq, tile, top_quad, tower, traffic, tree, windows)
from commit_diorama.themes.city.construction import construction_site  # noqa: E402
from commit_diorama.themes.city.metropolis import NEON, PANES, zoned  # noqa: E402

ACCENT, INK, SUB = "#4a6fbd", "#1f2937", "#57606a"
SKY = ("#d5eafb", "#f7fbff")
SLOPE = common.U[1] / common.U[0]  # screen rise per pixel along a front face (+x world direction)

# Night (GitHub dark mode): commit-diorama's metropolis night look, set per asset by main(); None draws the day.
LOOK = None
night.TEXT.update({INK: "#e6edf3", ACCENT: "#8fb4ff", SUB: "#d1d9e0"})  # this file's ink, accent and sublines, lifted for dark text
LIGHTS = ["#fde68a", "#e0f2fe", "#fde047", "#f87171", "#ef4444", "#4ade80"]  # lit windows, signs, beacons stay bright


def view(ox, oy):
    """Place the world origin on screen; every city helper projects through common.Q."""
    common.OX, common.OY = ox, oy


def frame(w, h, body, defs="", bg=SKY):
    """The commit-diorama card at any size: rounded, sky gradient, subtle border."""
    return card(body, bg, defs, w, h, LOOK)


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
    """Clouds drifting across a card of width w."""
    return clouds(rng, n, ys, scale, w)


def banner():
    """A calm name card: a welcome kicker, the name and role, and a quiet flat skyline along the bottom."""
    rng = random.Random(3)
    w, h = 900, 220
    skyline = ""
    for color, base, tall, gap in (("#dce8f6", 30, 50, 2), ("#c9dbf0", 14, 30, 4)):
        x = -10
        while x < w + 10:
            bw = rng.randint(16, 42)
            calm = min(1, abs(x + bw / 2 - w / 2) / 330)  # lower under the text, taller towards the sides
            bh = rng.randint(base // 2, base) + calm * (tall - base)
            skyline += f'<rect x="{x}" y="{h - bh:.0f}" width="{bw}" height="{bh:.0f}" fill="{color}"/>'
            if color == "#c9dbf0" and bw > 30 and rng.random() < .3:  # a few stepped roofs
                skyline += f'<rect x="{x + bw / 4:.0f}" y="{h - bh - 7:.0f}" width="{bw / 2:.0f}" height="8" fill="{color}"/>'
            if LOOK and color == "#c9dbf0":
                wr = random.Random(x)
                for wy in range(int(h - bh) + 6, h - 4, 7):
                    for wx in range(x + 3, x + bw - 4, 6):
                        if wr.random() < .45:
                            skyline += f'<rect x="{wx}" y="{wy}" width="3" height="3.4" fill="#fde68a"/>'
            x += bw + gap
    # one tall tower with a slowly blinking light, the only motion on the card; right of the text block
    tx = 818
    skyline += (f'<rect x="{tx}" y="{h - 70}" width="22" height="70" fill="#c9dbf0"/>'
                f'<path d="M{tx + 11} {h - 70}v-14" stroke="#c9dbf0" stroke-width="2"/>'
                f'<circle cx="{tx + 11}" cy="{h - 85}" r="2.2" fill="#f87171">{blink(3.0, 0, .25)}</circle>')
    text = (f'<text x="{w / 2}" y="58" text-anchor="middle" font-size="12.5" font-weight="700" letter-spacing="3" '
            f'fill="{ACCENT}" fill-opacity=".8">WELCOME TO MY CITY</text>'
            f'<text x="{w / 2}" y="118" text-anchor="middle" font-size="56" font-weight="800" letter-spacing="-1.5" '
            f'fill="{INK}">Chunxu Han</text>'
            f'<text x="{w / 2}" y="152" text-anchor="middle" font-size="16.5" font-weight="600" letter-spacing=".3" '
            f'fill="{ACCENT}">Research Assistant @ DTU · Copenhagen</text>')
    return frame(w, h, skyline + text)


# ---------- contact buttons ----------

LINKEDIN_ICON = ('<rect width="26" height="26" rx="6" fill="#4a6fbd"/>'
                 '<rect x="5.6" y="10.4" width="3.3" height="9.8" fill="#fff"/><circle cx="7.25" cy="6.9" r="2" fill="#fff"/>'
                 '<path d="M11.6 20.2V10.4h3.1v1.4c.7-1.1 1.8-1.7 3.2-1.7 2.4 0 3.6 1.5 3.6 4.2v5.9h-3.2v-5.4'
                 'c0-1.3-.5-2-1.6-2s-1.9.8-1.9 2.1v5.3z" fill="#fff"/>')
EMAIL_ICON = ('<rect width="26" height="26" rx="6" fill="#4a6fbd"/>'
              '<rect x="5" y="7.5" width="16" height="11" rx="2" fill="none" stroke="#fff" stroke-width="1.8"/>'
              '<path d="M5.8 8.6 13 14l7.2-5.4" fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/>')


def button(label, icon, h=36):
    """A small pale-blue pill in the banner's palette: icon plus label, sized to the label."""
    tw = 7.9 * len(label)  # shortcut: average glyph width at 14 px semibold, fine for these two fixed labels
    w = round(16 + 20 + 8 + tw + 18)
    fill, stroke, ink = ("#eef4fc", "#c9dbf0", ACCENT) if LOOK is None else ("#161b22", "#30363d", "#8fb4ff")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{h / 2 - .5}" fill="{fill}" stroke="{stroke}"/>'
            f'<g transform="translate(16 {(h - 20) / 2}) scale({20 / 26:.4f})">{icon}</g>'
            f'<text x="44" y="{h / 2 + 4.9:.1f}" font-size="14" font-weight="600" fill="{ink}">{escape(label)}</text></svg>')


# ---------- landmark cards ----------

def card440(title, tagline, scene):
    """One landmark: a building scene plus its title and a one-line description."""
    w, h = 440, 300
    text = (f'<text x="26" y="44" font-size="24" font-weight="800" letter-spacing="-.4" fill="{INK}">{escape(title)}</text>')
    for k, part in enumerate(tagline):
        text += f'<text x="26" y="{68 + 18 * k}" font-size="13.5" fill="{SUB}">{escape(part)}</text>'
    # lift the scene so its plot sits inside the card instead of running off the bottom edge
    return frame(w, h, sky(random.Random(len(title)), w, 2, (112, 160)) + f'<g transform="translate(0 -16)">{scene}</g>' + text)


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
    # rooftop billboard
    a, b, zb = x0 + .25, x1 - .25, h + 4
    scene += box(a + .15, a + .25, .7, .8, h, zb, faces("#4b5563", .3, .2)) + box(b - .25, b - .15, .7, .8, h, zb, faces("#4b5563", .3, .2))
    scene += box(a - .25, b + .25, .68, .82, zb, zb + 10, ("#e5e7eb", "#1f2937", "#111827"))
    scene += face_text((a + b) / 2, .82, zb + 2.4, "JOBS", 6.6, "#fde047", 800, "middle", 1)
    for k in range(5):
        bx, by = Q(a - .2 + k * (b - a + .4) / 4, .82, zb + 10.2)
        scene += f'<circle cx="{bx:.1f}" cy="{by:.1f}" r=".7" fill="#fde047">{blink(1.0, -.5 * (k % 2), .2)}</circle>'
    base = Q(.75, .75)
    return card440("DailyJobMatch", ["n8n + LLM: LinkedIn jobs ranked", "against your CV, every day"],
                   scaled(scene, 2.55, base, (318, 262)))


def diorama_load():
    """A mini metropolis tile hanging from the crane hook (drawn around the origin)."""
    out = box(-.55, .55, -.55, .55, -1.6, 0, ("#9fd17c", "#a4adb8", "#8a94a1"), q=D)
    for bx, by, hh, col in ((-.3, -.3, 4, "#a5bfe4"), (.05, -.3, 7, "#7fa2d8"), (-.3, .1, 2.6, "#f6ead7"), (.15, .15, 3.2, "#e3cfae")):
        out += box(bx, bx + .25, by, by + .25, 0, hh, faces(col, .4, .15), q=D)
    out += '<path d="M0 -14L-4 -1M0 -14L4 1M0 -14L0 -9" stroke="#374151" stroke-width=".5" fill="none"/>'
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
            f'<animateTransform attributeName="transform" type="translate" values="{rel}" {an}/>{diorama_load()}</g></g>')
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
# The tech stack as a transit diagram: one line per craft, interchanges where crafts meet.

METRO_LINES = [  # name, colour, stops as (station, x, y, label side, bend into this stop: "late" = run then 45°, "early" = 45° then run)
    ("Omics", "#2da44e", [("Bash", 70, 232, "below-left"), ("R", 215, 122, "above", "early"), ("renv", 285, 122, "above"),
                          ("Bioconductor", 372, 122, "above"), ("IsoformSwitchAnalyzeR", 495, 122, "above"),
                          ("Nextflow", 652, 122, "below"), ("Snakemake", 770, 122, "above")]),
    ("Proteomics", "#d6336c", [("Nextflow", 652, 122, "below"), ("quantms", 560, 56, "above", "early"),
                               ("IsoBayes", 440, 56, "above")]),
    ("Infra & HPC", "#e8812f", [("Bash", 70, 232, "below-left"), ("Linux", 162, 232, "below"), ("SLURM", 254, 232, "below"),
                                ("Apptainer", 348, 232, "below"), ("Docker", 444, 232, "below"), ("Git", 684, 232, "above"),
                                ("GitHub Actions", 800, 232, "below")]),
    ("Data", "#3b82f6", [("Perl", 70, 332, "below"), ("Jupyter", 160, 332, "below"), ("SQL", 252, 332, "below"),
                         ("Python", 368, 332, "below")]),
    ("AI", "#8b5cf6", [("Python", 368, 332, "below"), ("LLMs", 436, 332, "below"), ("n8n", 500, 332, "below"),
                       ("Claude Code", 570, 332, "below"), ("Git", 684, 232, "above", "late")]),
]


def route(stops):
    """Transit-map path through (x, y, bend) stops: horizontal runs and 45° diagonals with rounded corners."""
    pts = [stops[0][:2]]
    for (ax, ay, _), (bx, by, bend) in zip(stops, stops[1:]):
        k = abs(by - ay) * (1 if bx > ax else -1)
        if by != ay:
            pts.append((ax + k, by) if bend == "early" else (bx - k, ay))
        pts.append((bx, by))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for p, c, nx in zip(pts, pts[1:], pts[2:] + [None]):
        if nx is None or abs((c[0] - p[0]) * (nx[1] - c[1]) - (c[1] - p[1]) * (nx[0] - c[0])) < 1e-6:
            d += f"L{c[0]:.1f} {c[1]:.1f}"
            continue
        l1, l2 = math.dist(p, c), math.dist(c, nx)
        r = min(16, l1 / 2, l2 / 2)
        a = (c[0] - (c[0] - p[0]) * r / l1, c[1] - (c[1] - p[1]) * r / l1)
        b = (c[0] + (nx[0] - c[0]) * r / l2, c[1] + (nx[1] - c[1]) * r / l2)
        d += f"L{a[0]:.1f} {a[1]:.1f}Q{c[0]:.1f} {c[1]:.1f} {b[0]:.1f} {b[1]:.1f}"
    return d


def metro():
    w, h = 900, 400
    paper, ring = ("#ffffff", INK) if LOOK is None else ("#0d1117", "#c9d1d9")
    lines_at = {}
    for _, _, stops in METRO_LINES:
        for name, *_ in stops:
            lines_at[name] = lines_at.get(name, 0) + 1
    tracks, dots, labels, drawn = [], [], [], set()
    for _, color, stops in METRO_LINES:
        path = route([(x, y, rest[1] if len(rest) > 1 else "late") for _, x, y, *rest in stops])
        tracks.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
        for name, x, y, side, *_ in stops:
            if name in drawn:
                continue
            drawn.add(name)
            hub = lines_at[name] > 1
            if hub:
                dots.append(f'<rect x="{x - 13}" y="{y - 10}" width="26" height="20" rx="10" fill="{paper}" stroke="{ring}" stroke-width="3.2"/>')
            else:
                dots.append(f'<circle cx="{x}" cy="{y}" r="6.5" fill="{paper}" stroke="{color}" stroke-width="3.2"/>')
            txt = f'font-size="12.5" font-weight="{700 if hub else 500}" fill="{INK}">{escape(name)}</text>'
            if side == "above":
                labels.append(f'<text x="{x}" y="{y - 17}" text-anchor="middle" {txt}')
            elif side == "below":
                labels.append(f'<text x="{x}" y="{y + 28}" text-anchor="middle" {txt}')
            else:  # below-left, for the corner interchange
                labels.append(f'<text x="{x - 4}" y="{y + 30}" text-anchor="middle" {txt}')
    legend = f'<rect x="716" y="278" width="160" height="100" rx="10" fill="{paper}" fill-opacity=".85" stroke="#d0d7de"/>'
    for k, (name, color, _) in enumerate(METRO_LINES):
        y = 296 + k * 17
        legend += (f'<path d="M732 {y}h22" stroke="{color}" stroke-width="6" stroke-linecap="round"/>'
                   f'<text x="764" y="{y + 4.3}" font-size="12" fill="{INK}">{escape(name)}</text>')
    return frame(w, h, "".join(tracks) + "".join(dots) + "".join(labels) + legend)


# ---------- footer ----------

def street_tile(rng):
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
    out += '<g clip-path="url(#strip)">' + traffic((-.6, 1.7), (9.6, 1.7), 1, 16, rng, cars) + \
           traffic((9.6, 2.0), (-.6, 2.0), 1, 13, rng, cars) + '</g>'
    for x in (1.6, 4.6, 7.6):
        out += lamp(x, 2.23)
    return out


def footer():
    rng = random.Random(17)
    view(0, 0)
    s = 1.3
    a, b, c, d = Q(-.3, -.3, 40), Q(9.3, -.3, 40), Q(9.3, 2.5, 0), Q(-.3, 2.5, 0)
    defs = (f'<clipPath id="strip"><path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}L{c[0]:.1f} {c[1]:.1f}'
            f'L{d[0]:.1f} {d[1]:.1f}Z"/></clipPath>')
    tiles = ""
    for ax, ay in ((10, 14), (622, 14)):
        tx, ty = ax - s * Q(-.3, 2.5)[0], 112 - s * Q(4.5, 2.5)[1] + ay
        tiles += f'<g transform="translate({tx:.1f} {ty - 6:.1f}) scale({s})">{street_tile(rng)}</g>'
    text = (f'<text x="450" y="58" text-anchor="middle" font-size="20" font-weight="800" letter-spacing="-.3" fill="{INK}">'
            f'Thanks for visiting Chunxu City</text>'
            f'<text x="450" y="82" text-anchor="middle" font-size="12.5" fill="{SUB}">The city above grows from my commits, rebuilt every day</text>')
    return frame(900, 120, tiles + text, defs)


ASSETS = {
    "banner.svg": banner,
    "landmark-djm.svg": landmark_dailyjobmatch,
    "landmark-commit-diorama.svg": landmark_commit_diorama,
    "landmark-isar.svg": landmark_isoform,
    "landmark-claude-skills.svg": landmark_claude_skills,
    "metro.svg": metro,
    "button-linkedin.svg": lambda: button("LinkedIn", LINKEDIN_ICON),
    "button-email.svg": lambda: button("chunxuhan007@gmail.com", EMAIL_ICON),
    "footer-city.svg": footer,
}


# Night overrides per asset: where the moon sits (clear of the text) and how many stars; the metro map is a plain dark board.
NIGHT_SPEC = {
    "banner.svg": dict(moon=(150, 66, 11), stars=46),
    "footer-city.svg": dict(moon=(0, 0, 0), stars=16),
    "metro.svg": dict(moon=(0, 0, 0), stars=0, sky=("#161b22", "#161b22"),
                      neon=[c for _, c, _ in METRO_LINES] + ["#0d1117", "#c9d1d9"]),
}


_sky = night._sky
night._sky = lambda look, seed=7: _sky(look, look.get("seed", seed))  # a different starfield per card


def night_look(name):
    spec = {"moon": (0, 0, 0), "stars": 26, "seed": len(name), "neon": NEON + LIGHTS,  # landmark cards: stars, no moon
            "panes": {**PANES, **night.window_panes(("#8fb8e0",)),  # + the isar glaze and the DailyJobMatch tower's own glass
                      shade("#6f9bd6", .4): "front", shade("#6f9bd6", .2): "right"}, **NIGHT_SPEC.get(name, {})}
    return night.look("night", **spec)


def main():
    import xml.etree.ElementTree as ET
    global LOOK
    for name, make in ASSETS.items():
        for out, LOOK in ((name, None), (name.replace(".svg", "-night.svg"), night_look(name))):
            svg = make()
            ET.fromstring(svg)  # well-formed, or fail loudly
            assert len(svg) < 300_000, (out, len(svg))
            with open(os.path.join(HERE, out), "w", encoding="utf-8") as f:
                f.write(svg)
            print(f"wrote assets/{out} ({len(svg) // 1024} KB)")
    LOOK = None


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Build the "Chunxu City" README artwork in commit-diorama's metropolis style.

Usage: python3 assets/build.py   (writes the SVGs next to this file)
Needs commit-diorama: `pip install git+https://github.com/chunxubioinfor/commit-diorama`,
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

from commit_diorama.engine import FONT, clouds, compact, faces, mix, shade  # noqa: E402
from commit_diorama.themes.city import common  # noqa: E402
from commit_diorama.themes.city.common import (  # noqa: E402
    AW, CAR_COLORS, D, GLASS, GREENS, Q, box, car, fq, glaze, house, lamp, line, multi, park, poly, rq,
    tile, top_quad, tower, traffic, tree, windows)
from commit_diorama.themes.city.construction import construction_site  # noqa: E402
from commit_diorama.themes.city.metropolis import AWNINGS, midrise, shop, zoned  # noqa: E402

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

def billboard(x0, x1, y, z0, z1, legs_from):
    """Rooftop billboard on a steel truss: the name on a white panel, a lit ticker underneath, marquee bulbs."""
    out = ""
    for lx in (x0 + 1, (x0 + x1) / 2, x1 - 1):
        out += box(lx - .06, lx + .06, y - .06, y + .06, legs_from, z0, faces("#4b5563", .3, .2))
        out += line(Q(lx - .9, y, legs_from + 2), Q(lx + .9, y, z0 - 2), "#6b7280", .8)
    zt = z0 + 12  # lit ticker below the panel
    out += box(x0, x1, y - .12, y + .12, z0, zt, ("#374151", "#1f2937", "#111827"))
    out += box(x0 - .1, x1 + .1, y - .16, y + .16, zt, z1, ("#e5e7eb", "#374151", "#1f2937"))
    out += poly(fq(x0 - .1, x1 + .1, y + .16, .02, .98, zt + 1.1, z1 - 1.1), "#fbfdff")
    out += poly(fq(x0 - .1, x1 + .1, y + .16, .02, .98, zt + 1.1, zt + 2.3), ACCENT)
    cx = (x0 + x1) / 2
    out += face_text(cx, y + .16, zt + 8, "CHUNXU HAN", 19.5, INK, 800, "middle", 1.6)
    out += face_text(cx, y + .12, z0 + 3.3, "Bioinformatics · Multi-omics · AI agents", 6.9, "#fde68a", 600, "middle", .3)
    bulbs = []
    for k in range(int((x1 - x0) / .5) + 1):
        bx, by = Q(x0 - .05 + k * .5, y + .16, z1 + .1)
        bulbs.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r=".9" fill="#fde047">{blink(1.2, -.6 * (k % 2), .25)}</circle>')
    for lx in (x0 + 2.2, cx, x1 - 2.2):  # spotlights on arms, washing the panel with light
        a, b = Q(lx, y + .16, z1 + .2), Q(lx, y + 1.1, z1 + 4)
        c1, c2 = Q(lx - 1.5, y + .17, zt + 4), Q(lx + 1.5, y + .17, zt + 4)
        out += (line(a, b, "#4b5563", .9) + f'<path d="M{b[0]:.1f} {b[1]:.1f}L{c1[0]:.1f} {c1[1]:.1f}L{c2[0]:.1f} {c2[1]:.1f}Z" '
                f'fill="#fff7cc" opacity=".22"/><circle cx="{b[0]:.1f}" cy="{b[1]:.1f}" r="1.3" fill="#fde68a"/>')
    return out + "".join(bulbs)


def sky(rng, w, n, ys, scale=.8):
    """Clouds drifting across a card of width w (engine.clouds assumes the 900 px card)."""
    return clouds(rng, n, ys, scale).replace(";980 ", f";{w + 80} ")


def blimp(x, y):
    """Small airship towing a welcome banner; it drifts across the sky."""
    body = (f'<path d="M{x - 6:.0f} {y + 3:.0f}h-46" stroke="#94a3b8" stroke-width=".8"/>'
            f'<rect x="{x - 186:.0f}" y="{y - 6:.0f}" width="140" height="17" rx="3" fill="#ffffff" stroke="#cbd5e1"/>'
            f'<text x="{x - 116:.0f}" y="{y + 6.2:.0f}" text-anchor="middle" font-size="10" font-weight="800" letter-spacing="1" fill="{ACCENT}">WELCOME TO CHUNXU CITY</text>'
            f'<path d="M{x + 2:.0f} {y - 2:.0f}l-10 -9h8l9 8zM{x + 2:.0f} {y + 8:.0f}l-10 9h8l9 -8z" fill="{shade(ACCENT, -.1)}"/>'
            f'<ellipse cx="{x + 30:.0f}" cy="{y + 3:.0f}" rx="32" ry="12" fill="#e8edf3"/>'
            f'<ellipse cx="{x + 33:.0f}" cy="{y - 1:.0f}" rx="24" ry="6" fill="#ffffff" opacity=".8"/>'
            f'<path d="M{x + 6:.0f} {y + 5:.0f}h52" stroke="{ACCENT}" stroke-width="2.4"/>'
            f'<rect x="{x + 22:.0f}" y="{y + 14:.0f}" width="15" height="5" rx="2" fill="#475569"/>'
            f'<circle cx="{x + 61:.0f}" cy="{y + 3:.0f}" r="1.4" fill="#ef4444">{blink(1.4)}</circle>')
    return (f'<g><animateTransform attributeName="transform" type="translate" values="420 0;-520 0" dur="70s" '
            f'begin="-30s" repeatCount="indefinite"/>{body}</g>')


def banner():
    rng = random.Random(7)
    s = 1.45
    view(0, 0)
    n, center = 34, 15.0
    X = n + .5 * (n // 4)
    wxs = [i + .5 * (i // 4) for i in range(n)]
    bx0, bx1 = center - 6.6, center + 6.6  # billboard span (world x)
    ground = [slab(-.4, X + .4, -.4, 7 + AW + .4)]
    streets = [(wxs[4 * k] - .5, wxs[4 * k]) for k in range(1, (n - 1) // 4 + 1)]
    ground.append(multi([[Q(-.4, 4), Q(X + .4, 4), Q(X + .4, 4 + AW), Q(-.4, 4 + AW)]] +
                        [[Q(a, -.4), Q(b, -.4), Q(b, 7 + AW + .4), Q(a, 7 + AW + .4)] for a, b in streets], "#5d646e"))
    dash = ' stroke-dasharray="4 4" opacity=".85"'
    ground.append(line(Q(-.4, 4 + AW / 2), Q(X + .4, 4 + AW / 2), "#fff", 1, dash))
    rows = [[] for _ in range(7)]
    for i in range(n):
        x = wxs[i]
        for d in range(7):
            y = d + (AW if d >= 4 else 0)
            dist = abs(x + .5 - center) / 12
            under = bx0 - .5 <= x <= bx1 and d == 0
            near = bx0 - 6 <= x <= bx1 + 2 and d >= 1  # keep the view of the billboard clear
            lv = max(0, min(4, round(4.2 - 4 * dist + rng.uniform(-1.3, 1.1))))
            if near:
                lv = min(lv, 2 if d < 4 else 1)
            if under:
                ground.append(tile(x, y, "#e8e5df"))
                rows[d].append((x, midrise(x + .1, x + .9, y + .1, y + .9, rng.choice(["#e3cfae", "#d9b38c", "#c9774a"]), 26, rng)))
                continue
            kind = ("park", "house", "shop", "midrise", "tower")[lv]
            if kind == "park":
                ground.append(tile(x, y, "#9fd17c"))
                rows[d].append((x, park(x, y, rng)))
            else:
                ground.append(tile(x, y, "#e8e5df" if kind != "house" else "#b9df98"))
                rows[d].append((x, zoned(kind, x, y, rng.uniform(.3, 1), rng)))
    rows[0].append((bx1 + .01, billboard(bx0, bx1, .55, 32, 72, 26.8)))
    cars_x = (lambda r: car(r.choice(CAR_COLORS), True, r.random() < .12))
    avenue = (traffic((-.9, 4.2), (X + .9, 4.2), 8, 30, rng, cars_x) +
              traffic((X + .9, 4 + AW - .2), (-.9, 4 + AW - .2), 8, 30, rng, cars_x))
    lamps_far = "".join(lamp(x, 3.97) for x in [.8 + k * 2.6 for k in range(14)] if x < X)
    lamps_near = "".join(lamp(x, 4 + AW + .03) for x in [2.1 + k * 2.6 for k in range(14)] if x < X)
    clip = f'<clipPath id="board"><path d="M{Q(-.4, -.4, 18)[0]:.1f} {Q(-.4, -.4, 18)[1]:.1f}L{Q(X + .4, -.4, 18)[0]:.1f} {Q(X + .4, -.4, 18)[1]:.1f}L{Q(X + .4, 9, 0)[0]:.1f} {Q(X + .4, 9, 0)[1]:.1f}L{Q(-.4, 9, 0)[0]:.1f} {Q(-.4, 9, 0)[1]:.1f}Z"/></clipPath>'
    city = "".join(ground)
    for d in range(7):
        city += "".join(c for _, c in sorted(rows[d], key=lambda t: t[0]))
        if d == 3:
            city += lamps_far + f'<g clip-path="url(#board)">{avenue}</g>' + lamps_near
    # world origin so the billboard sits in the middle of the banner
    cx, cy = Q(center, 2)
    tx, ty = 450 - s * cx, 208 - s * cy
    body = (clouds(rng, 5, (20, 120)) + f'<g transform="translate({tx:.1f} {ty:.1f}) scale({s})">{city}</g>' +
            blimp(660, 19))
    return frame(900, 300, body, clip)


# ---------- landmark cards ----------

def card440(title, tagline, chip, scene, accent=ACCENT):
    """One landmark: a building scene plus its title, a one-line description and a stat chip."""
    w, h = 440, 300
    cw = 20 + 7.3 * len(chip)
    text = (f'<text x="26" y="44" font-size="24" font-weight="800" letter-spacing="-.4" fill="{INK}">{escape(title)}</text>')
    for k, part in enumerate(tagline):
        text += f'<text x="26" y="{68 + 18 * k}" font-size="13.5" fill="{SUB}">{escape(part)}</text>'
    text += (f'<rect x="26" y="{h - 46}" width="{cw:.0f}" height="26" rx="13" fill="#ffffff" stroke="{shade(accent, .55)}"/>'
             f'<text x="{26 + cw / 2:.0f}" y="{h - 28.5}" text-anchor="middle" font-size="13" font-weight="700" fill="{accent}">{escape(chip)}</text>')
    return frame(w, h, sky(random.Random(len(title)), w, 2, (30, 120)) + scene + text)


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
    return card440("DailyJobMatch", ["n8n + LLM: LinkedIn jobs ranked", "against your CV, every day"], "★ 207 stars",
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
    return card440("commit-diorama", ["The tool that builds this city", "from my commits, every day"], "10 themes · MIT",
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
                   "★ 137 · 14 commits", scaled(scene, 2.75, base, (300, 236)), accent="#2f8f52")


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
    return card440("Claude Code skills", ["Research-project workflows", "for AI coding agents"], "3 skills · open source",
                   scaled(scene, 3.05, base, (292, 222)), accent="#b3541e")


# ---------- metro map ----------

LINES = [  # name, colour, stations as (label, x, y, label side)
    ("Omics", "#2da44e", [("R", 110, 118, "up"), ("Bioconductor", 214, 118, "up"), ("IsoformSwitchAnalyzeR", 352, 118, "up"),
                          ("Bash", 440, 196, "left"), ("Nextflow", 552, 196, "down"), ("Snakemake", 664, 196, "down")]),
    ("Data", "#3b82f6", [("Perl", 110, 276, "down"), ("Jupyter", 196, 276, "down"), ("SQL", 276, 276, "down"),
                         ("Python", 356, 276, "up")]),
    ("Infra", "#e8812f", [("Bash", 440, 196, "left"), ("Linux", 518, 276, "down"), ("Docker", 612, 276, "down"),
                          ("Git", 720, 276, "up"), ("GitHub Actions", 812, 276, "down")]),
    ("AI", "#8b5cf6", [("Python", 356, 276, "up"), ("LLMs", 476, 338, "down"), ("n8n", 566, 338, "down"),
                       ("Claude Code", 660, 338, "down"), ("Git", 720, 276, "up")]),
]
INTERCHANGES = {"Bash", "Python", "Git"}


def route(stops):
    """Transit-map route through the stations: horizontal runs and 45-degree diagonals, rounded corners."""
    pts = [stops[0]]
    for (ax, ay), (bx, by) in zip(stops, stops[1:]):
        dx, dy = bx - ax, by - ay
        if dy and abs(dx) != abs(dy):  # bend: diagonal first, then horizontal
            k = abs(dy) * (1 if dx > 0 else -1)
            pts.append((ax + k, by))
        pts.append((bx, by))
    d, r = f"M{pts[0][0]} {pts[0][1]}", 14
    for p, c, nx in zip(pts, pts[1:], pts[2:] + [None]):
        if nx is None or (c[0] - p[0]) * (nx[1] - c[1]) == (c[1] - p[1]) * (nx[0] - c[0]):
            d += f"L{c[0]} {c[1]}"
            continue
        l1, l2 = math.dist(p, c), math.dist(c, nx)
        a = (c[0] - (c[0] - p[0]) * r / l1, c[1] - (c[1] - p[1]) * r / l1)
        b = (c[0] + (nx[0] - c[0]) * r / l2, c[1] + (nx[1] - c[1]) * r / l2)
        d += f"L{a[0]:.1f} {a[1]:.1f}Q{c[0]} {c[1]} {b[0]:.1f} {b[1]:.1f}"
    return d, sum(math.dist(p, c) for p, c in zip(pts, pts[1:]))


def metro():
    w, h = 900, 390
    body = (f'<text x="34" y="46" font-size="12" font-weight="700" letter-spacing="2.4" fill="{ACCENT}">CHUNXU CITY METRO</text>'
            f'<text x="34" y="66" font-size="13.5" fill="{SUB}">My tech stack, one line per craft</text>')
    tracks, trains, stations, labels, seen = [], [], [], [], set()
    for k, (name, color, stops) in enumerate(LINES):
        d, length = route([(x, y) for _, x, y, _ in stops])
        tracks.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
        dur = length / 38
        trains.append(f'<g><animateMotion path="{d}" keyPoints="0;1;0" keyTimes="0;0.5;1" calcMode="linear" dur="{2 * dur:.1f}s" '
                      f'begin="-{k * 2.3:.1f}s" repeatCount="indefinite"/>'
                      f'<rect x="-7" y="-4.5" width="14" height="9" rx="4.5" fill="#ffffff" stroke="{color}" stroke-width="2.2"/>'
                      f'<circle r="1.8" fill="{color}"/></g>')
        for label, x, y, side in stops:
            if label in seen:
                continue
            seen.add(label)
            big = label in INTERCHANGES
            stations.append(f'<circle cx="{x}" cy="{y}" r="{9.5 if big else 6.2}" fill="#ffffff" stroke="{INK if big else color}" '
                            f'stroke-width="{3.4 if big else 3}"/>')
            lx, ly, anchor = {"up": (x, y - 17, "middle"), "down": (x, y + 26, "middle"), "left": (x - 17, y + 4.5, "end")}[side]
            labels.append(f'<text x="{lx}" y="{ly}" text-anchor="{anchor}" font-size="{13.5 if big else 13}" '
                          f'font-weight="{700 if big else 500}" fill="{INK}">{escape(label)}</text>')
    legend = '<rect x="704" y="34" width="166" height="104" rx="10" fill="#ffffff" opacity=".85" stroke="#d0d7de"/>'
    for k, (name, color, _) in enumerate(LINES):
        y = 56 + k * 22
        legend += (f'<path d="M720 {y}h26" stroke="{color}" stroke-width="7" stroke-linecap="round"/>'
                   f'<text x="756" y="{y + 4.5}" font-size="13" fill="{INK}">{name} line</text>')
    return frame(w, h, body + "".join(tracks) + "".join(stations) + "".join(trains) + "".join(labels) + legend)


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
    for name, make in ASSETS.items():
        svg = make()
        ET.fromstring(svg)  # well-formed, or fail loudly
        assert len(svg) < 300_000, (name, len(svg))
        with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"wrote assets/{name} ({len(svg) // 1024} KB)")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""NeonCore HUD cursor theme, drawn from scratch (no source theme).

Grammar shared with the NeonCore icons and window frame: hard 45-degree cuts, dark glassy fill,
cyan edge with a soft stacked-stroke glow, magenta accent triangle / LED, HUD rings for busy states.

Shapes are drawn on a 256-unit design canvas and rendered with cairo at every Xcursor size.

usage: neoncursors.py OUT_THEME_DIR [--preview PNG]
"""
import math, os, shutil, struct, sys
import cairo

D = 256.0
SIZES = [16, 20, 22, 24, 28, 32, 40, 48, 56, 64, 72, 80, 88, 96]
FILL = (0.031, 0.047, 0.102, 0.94)
CYAN = (0.0, 0.898, 1.0)
MAGENTA = (1.0, 0.169, 0.839)
IMG_TYPE = 0xFFFD0002
FRAMES = 30          # busy animation frames
FRAME_MS = 33


# ---------------------------------------------------------------- geometry helpers
def rot(pts, deg, c=(128, 128)):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(c[0] + (x - c[0]) * ca - (y - c[1]) * sa, c[1] + (x - c[0]) * sa + (y - c[1]) * ca) for x, y in pts]


def tr(pts, dx, dy):
    return [(x + dx, y + dy) for x, y in pts]


def sc(pts, k, c=(128, 128)):
    return [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k) for x, y in pts]


def mirror(pts):
    return [(D - x, y) for x, y in pts]


def hexagon(cx, cy, r, phase=0):
    return [(cx + r * math.cos(math.radians(60 * i + phase)), cy + r * math.sin(math.radians(60 * i + phase))) for i in range(6)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def chip(x0, y0, x1, y1, cut):
    """rectangle with the NeonCore top-right 45-degree cut"""
    return [(x0, y0), (x1 - cut, y0), (x1, y0 + cut), (x1, y1), (x0, y1)]


def chip2(x0, y0, x1, y1, cut):
    """top-right and bottom-left cuts (the folder grammar)"""
    return [(x0, y0), (x1 - cut, y0), (x1, y0 + cut), (x1, y1), (x0 + cut, y1), (x0, y1 - cut)]


# ---------------------------------------------------------------- the base shapes


def poly_path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


class Shape:
    """a closed region: a polygon, or a ring/arc built by a callable"""
    def __init__(self, pts=None, build=None, evenodd=False):
        self.pts, self.build, self.evenodd = pts, build, evenodd

    def path(self, ctx):
        if self.build:
            self.build(ctx)
        else:
            poly_path(ctx, self.pts)


def S(pts):
    return Shape(pts)


def hexring(cx, cy, r_out, r_in, phase=30):
    def b(ctx):
        poly_path(ctx, hexagon(cx, cy, r_out, phase))
        poly_path(ctx, hexagon(cx, cy, r_in, phase))
    return Shape(build=b, evenodd=True)


def arcseg(cx, cy, r0, r1, a0, a1):
    def b(ctx):
        ctx.new_sub_path()
        ctx.arc(cx, cy, r1, math.radians(a0), math.radians(a1))
        ctx.arc_negative(cx, cy, r0, math.radians(a1), math.radians(a0))
        ctx.close_path()
    return Shape(build=b)


# ---------------------------------------------------------------- painter
class Painter:
    def __init__(self, ctx, n):
        self.ctx, self.n = ctx, n
        self.k = n / D                         # px per design unit
        self.lw = max(1.0, n * 0.042) / self.k  # visible edge width, in design units

    def body(self, shapes, edge=CYAN, glow=True):
        ctx = self.ctx
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        if glow:
            for mul, a in ((4.6, 0.06), (3.2, 0.12), (2.3, 0.22)):
                ctx.set_line_width(self.lw * mul)
                ctx.set_source_rgba(*edge, a)
                for s in shapes:
                    ctx.new_path(); s.path(ctx); ctx.stroke()
        # stroke at twice the width, then fill on top: only the outer half shows, so overlapping
        # parts read as one silhouette
        ctx.set_line_join(cairo.LINE_JOIN_MITER)
        ctx.set_miter_limit(3)
        ctx.set_line_width(self.lw * 2)
        ctx.set_source_rgb(*edge)
        for s in shapes:
            ctx.new_path(); s.path(ctx); ctx.stroke()
        ctx.set_source_rgba(*FILL)
        for s in shapes:
            ctx.new_path(); s.path(ctx)
            ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD if s.evenodd else cairo.FILL_RULE_WINDING)
            ctx.fill()
        ctx.set_fill_rule(cairo.FILL_RULE_WINDING)

    def solid(self, shapes, color, alpha=1.0):
        ctx = self.ctx
        ctx.set_source_rgba(*color, alpha)
        for s in shapes:
            ctx.new_path(); s.path(ctx)
            ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD if s.evenodd else cairo.FILL_RULE_WINDING)
            ctx.fill()
        ctx.set_fill_rule(cairo.FILL_RULE_WINDING)

    def line(self, pts, color=CYAN, alpha=1.0, w=0.9):
        """a detail line; skipped where it would only be mush"""
        if self.n < 22 and alpha < 0.9:
            return
        ctx = self.ctx
        ctx.new_path()
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.set_line_cap(cairo.LINE_CAP_BUTT)
        ctx.set_line_width(self.lw * w)
        ctx.set_source_rgba(*color, alpha)
        ctx.stroke()

    def led(self, x, y, r=7, color=MAGENTA):
        r = max(r, 0.9 / self.k)
        ctx = self.ctx
        ctx.new_path(); ctx.arc(x, y, r * 2.2, 0, 2 * math.pi)
        ctx.set_source_rgba(*color, 0.25); ctx.fill()
        ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.set_source_rgb(*color); ctx.fill()


# ---------------------------------------------------------------- cursor designs
# The pointer is a circuit dart: a notched arrowhead with solid bands
# along the rear of both leading edges, a nested chevron, a split diamond behind the tip, and
# stepped circuit stripes plus dashes running parallel outside the edges.
DART_L, DART_H, DART_NOTCH = 188.0, 90.0, 128.0
DART_ROT = -(90 + math.degrees(math.atan2(DART_H, DART_L)))          # left edge vertical, like a classic pointer


def dart_parts(n):
    """canvas-independent parts in the local frame: tip at (0,0), pointing +x"""
    L, H = DART_L, DART_H
    ln = math.hypot(L, H)
    u = (-L / ln, H / ln)       # along the +y edge, from the tip backwards
    nrm = (H / ln, L / ln)      # outward normal of the +y edge

    def E(t, d, side=1):
        return (u[0] * t + nrm[0] * d, side * (u[1] * t + nrm[1] * d))

    body = [(0, 0), (-L, H), (-DART_NOTCH, 0), (-L, -H)]
    bands, stripes, dashes = [], [], []
    for s in (1, -1):
        bands.append([E(100, 0, s), E(ln - 2, 0, s), E(ln - 16, -17, s), E(150, -17, s), E(142, -9, s), E(116, -9, s)])
        stripes.append([E(24, 21, s), E(66, 21, s), E(66, 27, s), E(24, 27, s)])
        stripes.append([E(102, 21, s), E(140, 21, s), E(146, 29, s), E(196, 29, s), E(196, 35, s), E(143, 35, s), E(137, 27, s), E(102, 27, s)])
        for i in range(3):
            t = 72 + i * 9
            dashes.append([E(t, 21, s), E(t + 5, 21, s), E(t + 9, 27, s), E(t + 4, 27, s)])
    chevron = [(-118, 34), (-70, 0), (-118, -34)]
    inner = [(-92, 30), (-56, 13)], [(-92, -30), (-56, -13)]
    diamond = [[(-22, 1.5), (-40, 12), (-58, 1.5)], [(-22, -1.5), (-58, -1.5), (-40, -12)]]
    return body, bands, stripes, dashes, chevron, inner, diamond


def dart(p, tip=(40, 22), angle=DART_ROT, k=1.0, mirrored=False):
    body, bands, stripes, dashes, chevron, inner, diamond = dart_parts(p.n)
    xf = lambda pts: [((D - x) if mirrored else x, y) for x, y in tr(rot(sc(pts, k, (0, 0)), angle, (0, 0)), *tip)]
    if p.n >= 28:   # outer circuit stripes: only where they are more than a smudge
        p.solid([S(xf(q)) for q in stripes], CYAN, 0.95)
        p.solid([S(xf(q)) for q in dashes], MAGENTA, 0.95)
    p.body([S(xf(body))])
    p.solid([S(xf(q)) for q in bands], CYAN)
    p.line(xf(chevron), CYAN, 0.75, 0.8)
    for q in inner:
        p.line(xf(q), CYAN, 0.45, 0.6)
    p.solid([S(xf(q)) for q in diamond], MAGENTA)


ARROW_HOT = (40, 22)


def arrow(p, mirrored=False):
    dart(p, ARROW_HOT, k=0.94, mirrored=mirrored)


def small_arrow(p):
    """the dart, smaller, leaving the lower-right corner for a badge"""
    dart(p, ARROW_HOT, k=0.78)


SWEEP = 16   # dart-style heads: barbs swept back past the shaft junction, as on the pointer


def dbl_arrow(length=104, head=46, half=40, shaft=11):
    c = 128
    return [(c - length, c), (c - length + head + SWEEP, c - half), (c - length + head, c - shaft), (c + length - head, c - shaft),
            (c + length - head - SWEEP, c - half), (c + length, c), (c + length - head - SWEEP, c + half), (c + length - head, c + shaft),
            (c - length + head, c + shaft), (c - length + head + SWEEP, c + half)]


def shaft_dashes(p, angle, x0, k=1.0, n=3):
    """slanted magenta data dashes along a horizontal shaft at y=128, rotated into place"""
    for i in range(n):
        x = x0 + i * 13
        p.solid([S(sc(rot([(x, 122), (x + 7, 122), (x + 11, 134), (x + 4, 134)], angle), k))], MAGENTA)


def single_arrow(x0=46, x1=200, half=40, shaft=11, head=46):
    c = 128
    return [(x0, c - shaft), (x1 - head, c - shaft), (x1 - head - SWEEP, c - half), (x1, c), (x1 - head - SWEEP, c + half),
            (x1 - head, c + shaft), (x0, c + shaft)]



# ---------------------------------------------------------------- circuit grammar (shared with the dart pointer)
def _frame(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy)
    d = (dx / ln, dy / ln)
    nrm = (-d[1], d[0])
    return lambda t, o: (a[0] + d[0] * t + nrm[0] * o, a[1] + d[1] * t + nrm[1] * o)


def par(a, b, off, t0, t1, w=6):
    """strip parallel to a->b, `off` units to its left (screen), from t0 to t1 units along it"""
    P = _frame(a, b)
    return [P(t0, off), P(t1, off), P(t1, off + w), P(t0, off + w)]


def stepped(a, b, off, t0, tm, t1, w=6, jog=8):
    """parallel strip that jogs outward at 45 degrees at tm (the circuit-trace step)"""
    P = _frame(a, b)
    return [P(t0, off), P(tm, off), P(tm + jog, off + jog), P(t1, off + jog), P(t1, off + jog + w),
            P(tm + jog - w * 0.414, off + jog + w), P(tm - w * 0.414, off + w), P(t0, off + w)]


def dashes(a, b, off, t0, n=3, w=5, gap=4, h=6):
    """slanted data dashes along a->b"""
    P = _frame(a, b)
    out = []
    for i in range(n):
        t = t0 + i * (w + gap)
        out.append([P(t, off), P(t + w, off), P(t + w + h * 0.8, off + h), P(t + h * 0.8, off + h)])
    return out


def split_diamond(cx, cy, L, W, angle=0, gap=1.5):
    """the magenta diamond from the pointer, split along its long axis"""
    a = [(cx + L, cy - gap), (cx, cy - W), (cx - L, cy - gap)]
    b = [(cx + L, cy + gap), (cx - L, cy + gap), (cx, cy + W)]
    return [rot(a, angle, (cx, cy)), rot(b, angle, (cx, cy))]


def dart_head(tip, angle, L=60, H=30, notch=16):
    """notched arrowhead, tip at `tip`, pointing along `angle` (degrees, 0 = +x)"""
    pts = [(0, 0), (-L, H), (-L + notch, 0), (-L, -H)]
    return tr(rot(pts, angle, (0, 0)), *tip)


def deco(p, cyan=(), magenta=(), alpha=0.95):
    """circuit details: stripes cyan, dashes magenta; skipped where they would only be a smudge"""
    if p.n < 28:
        return
    if cyan:
        p.solid([S(q) for q in cyan], CYAN, alpha)
    if magenta:
        p.solid([S(q) for q in magenta], MAGENTA, alpha)


def diamond(p, cx, cy, L, W, angle=0):
    p.solid([S(q) for q in split_diamond(cx, cy, L, W, angle)], MAGENTA)


# ---------------------------------------------------------------- badges (drag-and-drop states)
def badge(p, glyph, edge=CYAN):
    box = chip2(146, 146, 232, 232, 18)
    deco(p, [stepped((232, 136), (146, 136), 0, 0, 30, 70, 5, 6)], dashes((146, 242), (232, 242), -6, 0, 3))
    p.body([S(box)], edge)
    cx, cy = 189, 189
    if glyph == "plus":
        p.solid([S(rect(cx - 26, cy - 7, cx + 26, cy + 7)), S(rect(cx - 7, cy - 26, cx + 7, cy + 26))], MAGENTA)
    elif glyph == "link":
        p.line([(164, 206), (184, 186)], MAGENTA, 1, 1.3)
        p.line([(194, 176), (214, 156)], MAGENTA, 1, 1.3)
        p.line([(176, 196), (202, 170)], CYAN, 1, 1.0)
        p.solid([S([(198, 162), (216, 162), (216, 180)])], MAGENTA)
    elif glyph in ("help", "ask"):
        p.line([(170, 176), (170, 164), (178, 158), (202, 158), (210, 166), (210, 180), (190, 192), (190, 202)], MAGENTA, 1, 1.6)
        p.solid([S(rect(183, 208, 197, 220))], MAGENTA)
    elif glyph == "menu":
        for i, y in enumerate((168, 189, 210)):
            p.solid([S(rect(164, y - 5, 214 - (i == 1) * 14, y + 5))], MAGENTA if i == 0 else CYAN)
    elif glyph == "none":
        p.solid([hexring(cx, cy, 30, 20)], MAGENTA)
        p.solid([S(rot(rect(cx - 30, cy - 5, cx + 30, cy + 5), -45, (cx, cy)))], MAGENTA)
    elif glyph == "move":
        p.solid([S(dart_head((cx + 32, cy), a, 20, 13, 6)) for a in ()], MAGENTA)
        for a in (0, 90, 180, 270):
            tip = rot([(cx + 32, cy)], a, (cx, cy))[0]
            p.solid([S(dart_head(tip, a, 20, 13, 6))], MAGENTA)
        p.solid([S(rect(cx - 14, cy - 4, cx + 14, cy + 4)), S(rect(cx - 4, cy - 14, cx + 4, cy + 14))], CYAN)


# ---------------------------------------------------------------- busy
def ring_frame(p, cx, cy, R, t, scale=1.0):
    """HUD busy ring with orbiting dart chevrons; t in [0,1) is the animation phase"""
    r_o, r_i = R, R * 0.80
    a = 360 * t
    segs = [(a + i * 120, a + i * 120 + 84) for i in range(3)]
    # counter-rotating outer dashes (cyan), drawn first so the ring's glow sits on top
    if p.n >= 28:
        b = -360 * t
        for i in range(3):
            for j in range(3):
                ang = math.radians(b + i * 120 + 92 + j * 7)
                r0, r1 = R * 1.08, R * 1.2
                q = [(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0), (cx + math.cos(ang + 0.07) * r0, cy + math.sin(ang + 0.07) * r0),
                     (cx + math.cos(ang + 0.11) * r1, cy + math.sin(ang + 0.11) * r1), (cx + math.cos(ang + 0.04) * r1, cy + math.sin(ang + 0.04) * r1)]
                p.solid([S(q)], MAGENTA if i == 0 else CYAN, 0.9)
    p.body([arcseg(cx, cy, r_i, r_o, a0, a1) for a0, a1 in segs])
    # a dart chevron leads each segment, pointing the way it spins
    for a0, a1 in segs:
        ang = math.radians(a1 + 6)
        rm = (r_o + r_i) / 2
        tip = (cx + math.cos(ang) * rm, cy + math.sin(ang) * rm)
        p.solid([S(dart_head(tip, a1 + 6 + 90, R * 0.16, R * 0.13, R * 0.05))], CYAN)
    p.solid([arcseg(cx, cy, r_i + (r_o - r_i) * 0.3, r_o - (r_o - r_i) * 0.3, segs[0][0] + 6, segs[0][1] - 6)], MAGENTA)
    b = -720 * t
    r = R * 0.6
    for i in range(6):
        ang = math.radians(b + i * 60)
        x0, y0 = cx + math.cos(ang) * r, cy + math.sin(ang) * r
        x1, y1 = cx + math.cos(ang) * (r - R * 0.14), cy + math.sin(ang) * (r - R * 0.14)
        p.line([(x0, y0), (x1, y1)], CYAN, 0.9 if i % 2 == 0 else 0.45, 1.0)
    p.body([S(hexagon(cx, cy, R * 0.30, 30 + 60 * t))], glow=False)
    diamond(p, cx, cy, R * 0.2, R * 0.1, 360 * t)


def wait(p, t):
    ring_frame(p, 128, 128, 92, t)


def progress(p, t):
    small_arrow(p)
    ring_frame(p, 188, 188, 44, t)


# ---------------------------------------------------------------- text
def ibeam(p, vertical=False):
    parts = [rect(118, 54, 138, 202),
             [(84, 34), (156, 34), (172, 50), (172, 58), (84, 58)],
             [(84, 198), (172, 198), (172, 222), (100, 222), (84, 206)]]
    stripes = [stepped((118, 196), (118, 64), -28, 0, 50, 104, 6, -8), stepped((138, 64), (138, 196), -28, 0, 60, 112, 6, -8)]
    dsh = dashes((84, 24), (172, 24), 0, 52, 3) + dashes((172, 232), (84, 232), 0, 50, 3)
    if vertical:
        parts, stripes, dsh = ([rot(q, 90) for q in x] for x in (parts, stripes, dsh))
    deco(p, stripes, dsh)
    p.body([S(q) for q in parts])
    diamond(p, 128, 128, 6, 14, 90 if vertical else 0) if False else diamond(p, 128, 128, 16, 5, 0 if vertical else 90)


# ---------------------------------------------------------------- crosshairs and marks
def crosshair(p, brackets=True):
    c = 128
    arm = [(c - 8, 20), (c + 8, 20), (c + 8, 70), (c + 20, 64), (c, 100), (c - 20, 64), (c - 8, 70)]
    if brackets and p.n >= 28:
        for a in (0, 90, 180, 270):
            p.solid([S(rot(q, a)) for q in (stepped((92, 30), (30, 30), 0, 0, 16, 40, 6, 6), stepped((30, 30), (30, 92), 0, 0, 16, 40, 6, 6))
                     ], CYAN, 0.9)
    p.body([S(rot(arm, a)) for a in (0, 90, 180, 270)])
    p.led(c, c, 8)


def resize(p, angle):
    k = 0.88 if angle % 90 else 1.0
    deco(p, [sc(rot(q, angle), k) for q in (stepped((76, 128), (180, 128), 34, 0, 50, 98, 6, 7),)],
         [sc(rot(q, angle), k) for q in dashes((186, 128), (70, 128), 34, 42, 3)])
    p.body([S(sc(rot(dbl_arrow(), angle), k))])
    p.body([S(sc(rot(hexagon(128, 128, 17), angle), k))], glow=False)
    diamond(p, *sc(rot([(128, 128)], angle), k)[0], 10, 5, angle)
    shaft_dashes(p, angle, 74, k, 2)
    shaft_dashes(p, angle, 156, k, 2)


def side(p, angle):
    """arrow pushing against an edge bar; angle 0 = right edge"""
    deco(p, [rot(stepped((40, 128), (150, 128), 26, 0, 50, 106, 6, 7), angle)], [rot(q, angle) for q in dashes((150, 128), (40, 128), 26, 0, 3)])
    p.body([S(rot(single_arrow(x0=40, x1=194), angle)), S(rot(chip(206, 52, 226, 204, 10), angle))])
    shaft_dashes(p, angle, 58, 1.0, 3)


def corner(p, angle):
    """diagonal arrow into a corner bracket; angle 0 = bottom-right"""
    arr = tr(rot(single_arrow(x0=50, x1=206, half=36, shaft=10, head=42), 45), -6, -6)
    bracket = [(216, 98), (236, 98), (236, 236), (98, 236), (98, 216), (216, 216)]
    deco(p, [rot(stepped((200, 80), (200, 196), 0, 0, 40, 96, 6, 6), angle), rot(stepped((196, 200), (80, 200), 0, 0, 40, 96, 6, 6), angle)])
    p.body([S(rot(arr, angle)), S(rot(bracket, angle))])
    diamond(p, *rot([(84, 84)], angle)[0], 14, 6, 45 + angle)


def sb_arrow(p, angle):
    deco(p, [rot(stepped((40, 128), (156, 128), 30, 0, 54, 110, 6, 7), angle)], [rot(q, angle) for q in dashes((156, 128), (40, 128), 30, 0, 3)])
    p.body([S(rot(single_arrow(x0=40, x1=216, half=46, shaft=13, head=60), angle))])
    shaft_dashes(p, angle, 56, 1.0, 3)


def move(p):
    p.body([S(dbl_arrow(108, 40, 34, 11)), S(rot(dbl_arrow(108, 40, 34, 11), 90))])
    if p.n >= 28:
        for a in (0, 90, 180, 270):
            p.solid([S(rot(q, a)) for q in dashes((150, 100), (210, 100), 0, 0, 3, 5, 4, 6)], MAGENTA, 0.95)
    p.body([S(hexagon(128, 128, 26))], glow=False)
    diamond(p, 128, 128, 16, 7, 45)


def anchor(p):
    """scroll anchor (all-scroll, middle-click autoscroll): ring with four outward darts"""
    p.body([hexring(128, 128, 54, 38, 0)])
    for a in (0, 90, 180, 270):
        tip = rot([(226, 128)], a)[0]
        p.body([S(dart_head(tip, a, 52, 30, 16))])
    if p.n >= 28:
        for a in (45, 135, 225, 315):
            p.solid([S(rot(q, a)) for q in (par((190, 128), (226, 128), -3, 0, 30, 6),)], CYAN, 0.9)
    diamond(p, 128, 128, 16, 7, 90)
    p.led(128, 128, 5, CYAN)


def hand_parts(kind):
    if kind == "point":
        return [
            chip(92, 18, 128, 128, 14),
            chip(128, 92, 158, 132, 10),
            chip(158, 104, 186, 140, 10),
            chip(186, 120, 210, 152, 9),
            [(70, 124), (210, 124), (210, 196), (182, 232), (98, 232), (70, 204)],
            [(32, 140), (54, 126), (82, 154), (82, 200), (66, 200), (32, 166)],
        ]
    if kind == "open":
        return [
            chip(80, 44, 106, 136, 10),
            chip(110, 24, 136, 136, 10),
            chip(140, 32, 166, 136, 10),
            chip(170, 58, 194, 142, 10),
            [(74, 128), (196, 128), (196, 196), (170, 230), (102, 230), (74, 202)],
            [(28, 120), (48, 108), (88, 152), (88, 200), (70, 200), (28, 146)],
        ]
    return [
        chip(80, 92, 110, 128, 9),
        chip(110, 84, 140, 128, 9),
        chip(140, 88, 170, 128, 9),
        chip(170, 98, 196, 134, 9),
        [(72, 120), (198, 120), (198, 192), (172, 226), (100, 226), (72, 198)],
        [(60, 140), (78, 130), (132, 158), (132, 174), (78, 178), (60, 164)],
    ]


def hand(p, kind):
    parts = hand_parts(kind)
    k, o = (0.92, (100, 18)) if kind == "point" else (1.0, (128, 128))
    f = lambda q: sc(q, k, o)
    if kind == "point":
        stripes = [stepped((92, 120), (92, 30), -28, 0, 40, 84, 6, -7), stepped((210, 130), (210, 220), -28, 0, 30, 70, 6, -6)]
        dsh = dashes((128, 14), (190, 14), 0, 14, 3) if False else dashes((140, 84), (200, 84), 0, 4, 3)
        band = [(210, 124), (210, 176), (200, 168), (200, 132)]
    elif kind == "open":
        stripes = [stepped((196, 140), (196, 220), -28, 0, 30, 70, 6, -6)]
        dsh = dashes((200, 40), (240, 40), 0, 0, 3)
        band = [(196, 128), (196, 180), (186, 172), (186, 136)]
    else:
        stripes = [stepped((198, 130), (198, 210), -28, 0, 30, 70, 6, -6), par((80, 70), (196, 70), 0, 0, 60, 5)]
        dsh = dashes((80, 70), (196, 70), 0, 70, 3)
        band = [(198, 120), (198, 172), (188, 164), (188, 128)]
    deco(p, [f(q) for q in stripes], [f(q) for q in dsh])
    p.body([S(f(q)) for q in parts])
    p.solid([S(f(band))], CYAN)
    # split diamond on the back of the hand, cuff data cells on the wrist
    cxy = f([(140, 168)])[0]
    diamond(p, cxy[0], cxy[1], 22 * k, 9 * k, 0)
    for i in range(3):
        x = 112 + i * 26
        p.solid([S(f([(x, 212), (x + 18, 212), (x + 12, 220), (x - 6, 220)]))], CYAN if i else MAGENTA, 0.9)


def forbidden(p):
    if p.n >= 28:
        for a in (0, 180):
            p.line(rot([(128 - 116 * 0.5, 128 - 116 * 0.866), (128 - 116, 128), (128 - 116 * 0.5, 128 + 116 * 0.866)], a), CYAN, 0.95, 1.1)
        p.solid([S(q) for q in dashes((40, 20), (110, 20), 0, 0, 3)], CYAN, 0.9)
    p.body([hexring(128, 128, 96, 70), S(rot(rect(40, 116, 216, 140), -45))], MAGENTA)
    p.line(rot([(66, 128), (190, 128)], -45), CYAN, 0.6, 0.7)


def pencil(p):
    body = [(0, 0), (46, -22), (190, -22), (212, 0), (190, 22), (46, 22)]
    lead = [(0, 0), (20, -10), (20, 10)]
    band = rect(152, -22, 164, 22)
    xf = lambda pts: tr(rot(pts, -45, (0, 0)), 34, 222)
    deco(p, [xf(stepped((60, -22), (200, -22), 18, 0, 60, 120, 6, 7))], [xf(q) for q in dashes((200, 22), (60, 22), 18, 0, 3)])
    p.body([S(xf(body))])
    p.solid([S(xf(lead))], MAGENTA)
    p.solid([S(xf(band))], CYAN, 0.8)
    p.solid([S(xf(q)) for q in split_diamond(100, 0, 30, 9)], MAGENTA)


def zoom(p, plus):
    handle = tr(rot(rect(150, 118, 236, 140), 45, (128, 128)), 34, 34)
    if p.n >= 28:
        p.line([(108 - 98, 108), (108 - 98 * 0.5, 108 - 98 * 0.866), (108 + 98 * 0.5, 108 - 98 * 0.866)], CYAN, 0.95, 1.1)
        p.solid([S(q) for q in dashes((20, 40), (20, 110), 0, 0, 3)], MAGENTA, 0.9) if False else None
        p.solid([S(q) for q in dashes((150, 34), (200, 34), 0, 0, 3)], MAGENTA, 0.9)
    p.body([hexring(108, 108, 80, 60), S(handle)])
    p.solid([S(rect(80, 101, 136, 115))], MAGENTA)
    if plus:
        p.solid([S(rect(101, 80, 115, 136))], MAGENTA)


def plus(p):
    arm = [(120, 44), (136, 44), (136, 108), (120, 108)]
    deco(p, [rot(q, a) for a in (0, 180) for q in (stepped((100, 40), (100, 100), 0, 0, 20, 50, 6, 6),)],
         [rot(q, a) for a in (90, 270) for q in dashes((100, 40), (100, 100), 0, 0, 3)])
    p.body([S(rect(44, 112, 212, 144)), S(rect(112, 44, 144, 212))])
    diamond(p, 128, 128, 10, 4, 45)


def x_cursor(p):
    bar = rect(36, 114, 220, 142)
    deco(p, [rot(q, a) for a in (0, 180) for q in (stepped((128, 40), (200, 40), 0, 0, 30, 60, 6, 6),)])
    p.body([S(rot(bar, 45)), S(rot(bar, -45))], MAGENTA)
    p.led(128, 128, 8, CYAN)


def dotbox(p):
    for a in (0, 90, 180, 270):
        p.body([S(rot([(40, 40), (110, 40), (110, 58), (58, 58), (58, 110), (40, 110)], a))])
    deco(p, [], [rot(q, a) for a in (0, 180) for q in dashes((110, 30), (150, 30), 0, 4, 3)])
    diamond(p, 128, 128, 18, 8, 45)


def angle(p, a):
    deco(p, [rot(stepped((210, 44), (60, 44), 0, 0, 50, 120, 6, 6), a)], [rot(q, a) for q in dashes((44, 80), (44, 210), 0, 30, 3)])
    p.body([S(rot([(60, 60), (210, 60), (210, 82), (82, 82), (82, 210), (60, 210)], a))])
    p.solid([S(rot([(94, 94), (124, 94), (94, 124)], a))], MAGENTA)


def tee(p, a):
    deco(p, [rot(stepped((100, 50), (100, 186), 0, 0, 60, 120, 6, 6), a)], [rot(q, a) for q in dashes((216, 228), (40, 228), 0, 60, 3)])
    p.body([S(rot(rect(117, 40, 139, 196), a)), S(rot(rect(40, 196, 216, 218), a))])
    p.solid([S(rot([(120, 176), (136, 176), (128, 164)], a))], MAGENTA)


def center_ptr(p):
    dart(p, (128, 22), angle=-90, k=1.05)


# name -> (draw function, hotspot in design units, animated?)
def base_cursors():
    c = (128, 128)
    return {
        "left_ptr": (lambda p: arrow(p), ARROW_HOT, False),
        "right_ptr": (lambda p: arrow(p, mirrored=True), (D - ARROW_HOT[0], ARROW_HOT[1]), False),
        "center_ptr": (center_ptr, (128, 22), False),
        "left_ptr_watch": (progress, ARROW_HOT, True),
        "wait": (wait, c, True),
        "hand2": (lambda p: hand(p, "point"), (106, 20), False),
        "hand1": (lambda p: hand(p, "open"), c, False),
        "grabbing": (lambda p: hand(p, "fist"), c, False),
        "xterm": (lambda p: ibeam(p), c, False),
        "vertical-text": (lambda p: ibeam(p, True), c, False),
        "cross": (lambda p: crosshair(p, False), c, False),
        "crosshair": (lambda p: crosshair(p), c, False),
        "tcross": (lambda p: crosshair(p), c, False),
        "sb_h_double_arrow": (lambda p: resize(p, 0), c, False),
        "sb_v_double_arrow": (lambda p: resize(p, 90), c, False),
        "fd_double_arrow": (lambda p: resize(p, -45), c, False),
        "bd_double_arrow": (lambda p: resize(p, 45), c, False),
        "right_side": (lambda p: side(p, 0), (226, 128), False),
        "bottom_side": (lambda p: side(p, 90), (128, 226), False),
        "left_side": (lambda p: side(p, 180), (30, 128), False),
        "top_side": (lambda p: side(p, 270), (128, 30), False),
        "bottom_right_corner": (lambda p: corner(p, 0), (236, 236), False),
        "bottom_left_corner": (lambda p: corner(p, 90), (20, 236), False),
        "top_left_corner": (lambda p: corner(p, 180), (20, 20), False),
        "top_right_corner": (lambda p: corner(p, 270), (236, 20), False),
        "sb_right_arrow": (lambda p: sb_arrow(p, 0), (216, 128), False),
        "sb_down_arrow": (lambda p: sb_arrow(p, 90), (128, 216), False),
        "sb_left_arrow": (lambda p: sb_arrow(p, 180), (40, 128), False),
        "sb_up_arrow": (lambda p: sb_arrow(p, 270), (128, 40), False),
        "move": (move, c, False),
        "all-scroll": (anchor, c, False),
        "crossed_circle": (forbidden, c, False),
        "circle": (forbidden, c, False),
        "dnd_no_drop": (lambda p: (small_arrow(p), badge(p, "none", MAGENTA)), ARROW_HOT, False),
        "question_arrow": (lambda p: (small_arrow(p), badge(p, "help")), ARROW_HOT, False),
        "dnd-ask": (lambda p: (small_arrow(p), badge(p, "ask")), ARROW_HOT, False),
        "copy": (lambda p: (small_arrow(p), badge(p, "plus")), ARROW_HOT, False),
        "dnd-copy": (lambda p: (small_arrow(p), badge(p, "plus")), ARROW_HOT, False),
        "link": (lambda p: (small_arrow(p), badge(p, "link")), ARROW_HOT, False),
        "dnd-link": (lambda p: (small_arrow(p), badge(p, "link")), ARROW_HOT, False),
        "context-menu": (lambda p: (small_arrow(p), badge(p, "menu")), ARROW_HOT, False),
        "pointer-move": (lambda p: (small_arrow(p), badge(p, "move")), ARROW_HOT, False),
        "pencil": (pencil, (34, 222), False),
        "zoom-in": (lambda p: zoom(p, True), (108, 108), False),
        "zoom-out": (lambda p: zoom(p, False), (108, 108), False),
        "plus": (plus, c, False),
        "X_cursor": (x_cursor, c, False),
        "dotbox": (dotbox, c, False),
        "ul_angle": (lambda p: angle(p, 0), (60, 60), False),
        "ur_angle": (lambda p: angle(p, 90), (196, 60), False),
        "lr_angle": (lambda p: angle(p, 180), (196, 196), False),
        "ll_angle": (lambda p: angle(p, 270), (60, 196), False),
        "bottom_tee": (lambda p: tee(p, 0), (128, 218), False),
        "left_tee": (lambda p: tee(p, 90), (38, 128), False),
        "top_tee": (lambda p: tee(p, 180), (128, 38), False),
        "right_tee": (lambda p: tee(p, 270), (218, 128), False),
    }


ALIASES = {
    "arrow": "left_ptr", "default": "left_ptr", "top_left_arrow": "left_ptr", "wayland-cursor": "left_ptr",
    "draft_large": "right_ptr", "draft_small": "right_ptr", "draft": "pencil",
    "progress": "left_ptr_watch", "watch": "wait", "half-busy": "left_ptr_watch",
    "00000000000000020006000e7e9ffc3f": "left_ptr_watch", "08e8e1c95fe2fc01f976f1e063a24ccd": "left_ptr_watch",
    "3ecb610c1bf2410f44200f48c40d3599": "left_ptr_watch",
    "pointer": "hand2", "pointing_hand": "hand2", "9d800788f1b08800ae810202380a0822": "hand2",
    "e29285e634086352946a0e7090d73106": "hand2",
    "grab": "hand1", "openhand": "hand1", "closedhand": "grabbing", "dnd-move": "grabbing", "dnd-none": "grabbing",
    "fcf21c00b30f7e3f83fe0dfd12e71cff": "grabbing",
    "text": "xterm", "ibeam": "xterm",
    "cross_reverse": "cross", "diamond_cross": "cross", "color-picker": "tcross",
    "col-resize": "sb_h_double_arrow", "ew-resize": "sb_h_double_arrow", "h_double_arrow": "sb_h_double_arrow",
    "size-hor": "sb_h_double_arrow", "size_hor": "sb_h_double_arrow", "split_h": "sb_h_double_arrow",
    "028006030e0e7ebffc7f7070c0600140": "sb_h_double_arrow", "14fef782d02440884392942c1120523": "sb_h_double_arrow",
    "row-resize": "sb_v_double_arrow", "ns-resize": "sb_v_double_arrow", "v_double_arrow": "sb_v_double_arrow",
    "double_arrow": "sb_v_double_arrow", "size-ver": "sb_v_double_arrow", "size_ver": "sb_v_double_arrow",
    "split_v": "sb_v_double_arrow", "00008160000006810000408080010102": "sb_v_double_arrow",
    "2870a09082c103050810ffdffffe0204": "sb_v_double_arrow",
    "nesw-resize": "fd_double_arrow", "size_bdiag": "fd_double_arrow", "fcf1c3c7cd4491d801f1e1c78f100000": "fd_double_arrow",
    "nwse-resize": "bd_double_arrow", "size_fdiag": "bd_double_arrow", "c7088f0f3e6c8088236ef8e1e3e70000": "bd_double_arrow",
    "e-resize": "right_side", "w-resize": "left_side", "n-resize": "top_side", "s-resize": "bottom_side",
    "ne-resize": "top_right_corner", "nw-resize": "top_left_corner", "se-resize": "bottom_right_corner",
    "sw-resize": "bottom_left_corner",
    "up-arrow": "sb_up_arrow", "down-arrow": "sb_down_arrow", "left-arrow": "sb_left_arrow", "right-arrow": "sb_right_arrow",
    "fleur": "move", "size_all": "move", "4498f0e0c1937ffe01fd06f973665830": "move",
    "9081237383d90e509aa00f00170e968f": "move",
    "not-allowed": "crossed_circle", "forbidden": "circle", "03b6e0fcb3499374a867c041f52298f0": "crossed_circle",
    "no-drop": "dnd_no_drop",
    "help": "question_arrow", "left_ptr_help": "question_arrow", "whats_this": "question_arrow",
    "5c6cd98b3f3ebcb1f9c7f1c204630408": "question_arrow", "d9ce0ab605698f320427677b458ad60b": "question_arrow",
    "1081e37283d90000800003c07f3ef6bf": "copy", "6407b0e94181790501fd1e167b474872": "copy",
    "b66166c04f8c3109214a4fbd64a50fc8": "copy",
    "alias": "dnd-link", "3085a0e285430894940527032f8b26df": "link", "640fb0e74195791501fd1ed57b41487f": "link",
    "a2a266d0498c3104214a47bd64ab0fc8": "link",
    "cell": "plus", "pirate": "X_cursor", "x-cursor": "X_cursor",
    "dot_box_mask": "dotbox", "draped_box": "dotbox", "icon": "dotbox", "target": "dotbox",
}


# ---------------------------------------------------------------- rendering and Xcursor output
def render(fn, n, t=0.0, animated=False):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n)
    ctx = cairo.Context(surf)
    ctx.scale(n / D, n / D)
    p = Painter(ctx, n)
    if animated:
        fn(p, t)
    else:
        fn(p)
    surf.flush()
    return surf


def xcursor_bytes(images):
    """images: list of (nominal size, cairo surface, xhot, yhot, delay); pixels are premultiplied BGRA already"""
    n = len(images)
    out = bytearray(struct.pack("<4sIII", b"Xcur", 16, 0x10000, n))
    pos = 16 + n * 12
    chunks = []
    for size, surf, xh, yh, delay in images:
        w, h = surf.get_width(), surf.get_height()
        stride = surf.get_stride()
        data = bytes(surf.get_data())
        px = b"".join(data[r * stride: r * stride + w * 4] for r in range(h))
        out += struct.pack("<III", IMG_TYPE, size, pos)
        body = struct.pack("<IIIIIIIII", 36, IMG_TYPE, size, 1, w, h, xh, yh, delay) + px
        chunks.append(body)
        pos += len(body)
    for b in chunks:
        out += b
    return bytes(out)


def build(out_dir):
    cur = os.path.join(out_dir, "cursors")
    if os.path.isdir(cur):
        shutil.rmtree(cur)
    os.makedirs(cur)
    for name, (fn, hot, animated) in base_cursors().items():
        imgs = []
        for n in SIZES:
            xh = min(n - 1, max(0, round(hot[0] * n / D)))
            yh = min(n - 1, max(0, round(hot[1] * n / D)))
            if animated:
                for f in range(FRAMES):
                    imgs.append((n, render(fn, n, f / FRAMES, True), xh, yh, FRAME_MS))
            else:
                imgs.append((n, render(fn, n), xh, yh, 0))
        with open(os.path.join(cur, name), "wb") as fh:
            fh.write(xcursor_bytes(imgs))
    for alias, target in ALIASES.items():
        os.symlink(target, os.path.join(cur, alias))
    with open(os.path.join(out_dir, "index.theme"), "w") as fh:
        fh.write("[Icon Theme]\nName=NeonCore HUD\nComment=NeonCore HUD cursors: faceted dark glass, cyan edge, magenta accents\n"
                 "Inherits=NeonCore-Cursor\n")
    with open(os.path.join(out_dir, "cursor.theme"), "w") as fh:
        fh.write("[Icon Theme]\nName=NeonCore HUD\nInherits=NeonCore-Cursor\n")


def preview(path, n=48):
    names = list(base_cursors().items())
    cols = 10
    rows = (len(names) + cols - 1) // cols
    cell = n + 24
    W, H = cols * cell, rows * cell * 2
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0.06, 0.07, 0.11); ctx.rectangle(0, 0, W, H / 2); ctx.fill()
    ctx.set_source_rgb(0.93, 0.94, 0.96); ctx.rectangle(0, H / 2, W, H / 2); ctx.fill()
    for band in (0, 1):
        for i, (name, (fn, hot, animated)) in enumerate(names):
            x = (i % cols) * cell + 12
            y = band * H / 2 + (i // cols) * cell + 12
            s = render(fn, n, 0.15, animated)
            ctx.set_source_surface(s, x, y); ctx.paint()
            ctx.set_source_rgb(1, 0.2, 0.2)
            ctx.rectangle(x + hot[0] * n / D - 1, y + hot[1] * n / D - 1, 2, 2); ctx.fill()
    surf.write_to_png(path)


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--preview" in args:
        i = args.index("--preview")
        preview(args[i + 1], int(args[i + 2]) if len(args) > i + 2 else 48)
        args = args[:i]
    if args:
        build(args[0])

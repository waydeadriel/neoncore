#!/usr/bin/env python3
"""Third batch: circuit board, holo planet, hyperspace warp, wireframe terrain."""
import math, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cairo
import genwall as g

W, H, CYAN, VIOLET, MAGENTA = g.W, g.H, g.CYAN, g.VIOLET, g.MAGENTA


def mix(a, b, t):
    return tuple(a[k] * (1 - t) + b[k] * t for k in range(3))


# ---------------------------------------------------------------- 9. circuit board
def circuit():
    s, ctx = g.surface()
    g.bg(ctx, (0.01, 0.03, 0.04), (0.005, 0.015, 0.03))
    base = g.to_pil(s)
    gs, gc = g.surface()
    rnd = random.Random(31)
    step = 48
    cols, rows = W // step, H // step
    used = set()
    # chips
    chips = []
    for _ in range(9):
        cw, ch = rnd.randint(4, 9), rnd.randint(3, 7)
        cx, cy = rnd.randint(2, cols - cw - 2), rnd.randint(2, rows - ch - 2)
        chips.append((cx, cy, cw, ch))
        for x in range(cx - 1, cx + cw + 1):
            for y in range(cy - 1, cy + ch + 1):
                used.add((x, y))
    # traces: random walks on the grid with 45° turns
    dirs = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
    for _ in range(420):
        x, y = rnd.randrange(cols), rnd.randrange(rows)
        if (x, y) in used:
            continue
        d = rnd.randrange(8)
        pts = [(x, y)]
        for _ in range(rnd.randint(4, 30)):
            if rnd.random() < 0.25:
                d = (d + rnd.choice([-1, 1])) % 8
            nx, ny = x + dirs[d][0], y + dirs[d][1]
            if (nx, ny) in used or not (0 <= nx < cols and 0 <= ny < rows):
                break
            x, y = nx, ny
            pts.append((x, y))
            used.add((x, y))
        if len(pts) < 3:
            continue
        hot = rnd.random() < 0.18
        col = MAGENTA if hot and rnd.random() < 0.4 else CYAN
        gc.set_source_rgba(*col, 0.9 if hot else 0.28)
        gc.set_line_width(5 if hot else 3)
        gc.move_to(pts[0][0] * step, pts[0][1] * step)
        for px, py in pts[1:]:
            gc.line_to(px * step, py * step)
        gc.stroke()
        for px, py in (pts[0], pts[-1]):
            gc.arc(px * step, py * step, 9, 0, 2 * math.pi)
            gc.stroke()
    for cx, cy, cw, ch in chips:
        x0, y0, w, h = cx * step, cy * step, cw * step, ch * step
        gc.set_source_rgb(0.02, 0.04, 0.06)
        gc.rectangle(x0, y0, w, h)
        gc.fill()
        gc.set_source_rgba(*CYAN, 0.9)
        gc.set_line_width(4)
        gc.rectangle(x0, y0, w, h)
        gc.stroke()
        gc.set_line_width(3)
        for k in range(1, cw):
            for yy in (y0, y0 + h):
                gc.move_to(x0 + k * step, yy)
                gc.line_to(x0 + k * step, yy + (-22 if yy == y0 else 22))
        for k in range(1, ch):
            for xx in (x0, x0 + w):
                gc.move_to(xx, y0 + k * step)
                gc.line_to(xx + (-22 if xx == x0 else 22), y0 + k * step)
        gc.stroke()
        gc.set_source_rgba(*MAGENTA, 0.8)
        gc.select_font_face("JetBrains Mono")
        gc.set_font_size(30)
        gc.move_to(x0 + 18, y0 + 44)
        gc.show_text("NC-%04X" % rnd.randrange(65536))
    img = g.bloom(base, g.to_pil(gs), radii=(4, 16, 60), gains=(0.8, 0.6, 0.45))
    g.save(g.vignette(img, 0.65), "09-circuit-board.jpg")


# ---------------------------------------------------------------- 10. holo planet
def planet():
    s, ctx = g.surface()
    g.bg(ctx)
    g.stars(ctx, 1400, seed=17)
    base = g.to_pil(s)
    gs, gc = g.surface()
    cx, cy, R = W * 0.62, H * 0.52, 760
    tilt = math.radians(22)

    def proj(lat, lon, rot):
        x = math.cos(lat) * math.sin(lon + rot)
        y = math.sin(lat)
        z = math.cos(lat) * math.cos(lon + rot)
        y2 = y * math.cos(tilt) - z * math.sin(tilt)
        z2 = y * math.sin(tilt) + z * math.cos(tilt)
        return cx + R * x, cy - R * y2, z2

    rot = 0.6
    gc.set_line_width(2.4)
    for lat_d in range(-75, 90, 15):
        lat = math.radians(lat_d)
        prev = None
        for lon_d in range(0, 362, 3):
            x, y, z = proj(lat, math.radians(lon_d), rot)
            if prev and (z > 0) == (prev[2] > 0):
                gc.set_source_rgba(*CYAN, 0.75 if z > 0 else 0.12)
                gc.move_to(prev[0], prev[1])
                gc.line_to(x, y)
                gc.stroke()
            prev = (x, y, z)
    for lon_d in range(0, 360, 15):
        lon = math.radians(lon_d)
        prev = None
        for lat_d in range(-90, 92, 3):
            x, y, z = proj(math.radians(lat_d), lon, rot)
            if prev and (z > 0) == (prev[2] > 0):
                gc.set_source_rgba(*VIOLET, 0.7 if z > 0 else 0.1)
                gc.move_to(prev[0], prev[1])
                gc.line_to(x, y)
                gc.stroke()
            prev = (x, y, z)
    # data points + arcs between cities
    rnd = random.Random(2)
    pts = []
    for _ in range(40):
        p = proj(math.radians(rnd.uniform(-60, 70)), math.radians(rnd.uniform(0, 360)), rot)
        if p[2] > 0.1:
            pts.append(p)
            gc.set_source_rgba(*MAGENTA, 1)
            gc.arc(p[0], p[1], 9, 0, 2 * math.pi)
            gc.fill()
    gc.set_line_width(3)
    for _ in range(14):
        a, b = rnd.sample(pts, 2)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        lift = math.hypot(a[0] - b[0], a[1] - b[1]) * 0.35
        dx, dy = mx - cx, my - cy
        n = math.hypot(dx, dy) or 1
        gc.set_source_rgba(*MAGENTA, 0.7)
        gc.move_to(a[0], a[1])
        gc.curve_to(mx + dx / n * lift, my + dy / n * lift, mx + dx / n * lift, my + dy / n * lift, b[0], b[1])
        gc.stroke()
    # orbit rings
    for rr, col, a in [(1.25, CYAN, 0.6), (1.45, MAGENTA, 0.35)]:
        gc.save()
        gc.translate(cx, cy)
        gc.scale(1, 0.28)
        gc.rotate(-0.25)
        gc.set_source_rgba(*col, a)
        gc.set_line_width(5)
        gc.arc(0, 0, R * rr, 0, 2 * math.pi)
        gc.restore()
        gc.stroke()
    # atmosphere
    ag = cairo.RadialGradient(cx, cy, R * 0.92, cx, cy, R * 1.12)
    ag.add_color_stop_rgba(0, *CYAN, 0)
    ag.add_color_stop_rgba(0.4, *CYAN, 0.25)
    ag.add_color_stop_rgba(1, *CYAN, 0)
    gc.set_source(ag)
    gc.arc(cx, cy, R * 1.12, 0, 2 * math.pi)
    gc.fill()
    img = g.bloom(base, g.to_pil(gs))
    g.save(g.vignette(img, 0.6), "10-holo-planet.jpg")


# ---------------------------------------------------------------- 11. hyperspace
def warp():
    s, ctx = g.surface()
    g.bg(ctx, (0.0, 0.0, 0.015), (0.0, 0.0, 0.02))
    base = g.to_pil(s)
    gs, gc = g.surface()
    rnd = random.Random(55)
    cx, cy = W / 2, H / 2
    for _ in range(2600):
        a = rnd.uniform(0, 2 * math.pi)
        r0 = rnd.uniform(40, 1900) ** 1.0
        L = (r0 / 1900) ** 2 * rnd.uniform(200, 900) + 6
        t = rnd.random()
        col = mix(CYAN, MAGENTA, t) if rnd.random() < 0.7 else (0.9, 0.95, 1)
        gc.set_source_rgba(*col, min(1, 0.25 + r0 / 1600))
        gc.set_line_width(1 + 4 * r0 / 1900)
        gc.move_to(cx + math.cos(a) * r0, cy + math.sin(a) * r0)
        gc.line_to(cx + math.cos(a) * (r0 + L), cy + math.sin(a) * (r0 + L))
        gc.stroke()
    cg = cairo.RadialGradient(cx, cy, 0, cx, cy, 420)
    cg.add_color_stop_rgba(0, 1, 1, 1, 1)
    cg.add_color_stop_rgba(0.15, *CYAN, 0.8)
    cg.add_color_stop_rgba(1, *VIOLET, 0)
    gc.set_source(cg)
    gc.arc(cx, cy, 420, 0, 2 * math.pi)
    gc.fill()
    img = g.bloom(base, g.to_pil(gs), radii=(3, 14, 60), gains=(0.8, 0.6, 0.5))
    g.save(g.vignette(img, 0.7), "11-hyperspace.jpg")


# ---------------------------------------------------------------- 12. wireframe terrain
def terrain():
    s, ctx = g.surface()
    g.bg(ctx, (0.01, 0.0, 0.04), (0.03, 0.0, 0.06))
    g.stars(ctx, 700, H * 0.45, seed=23)
    base = g.to_pil(s)
    gs, gc = g.surface()
    rnd = random.Random(8)
    waves = [(rnd.uniform(0.5, 2.5), rnd.uniform(0.5, 2.5), rnd.uniform(0, 6), rnd.uniform(0.3, 1)) for _ in range(6)]

    def height(u, v):
        h = sum(a * math.sin(fx * u * 3 + fy * v * 3 + ph) for fx, fy, ph, a in waves)
        valley = min(1, abs(u) * 1.6) ** 2  # flat channel down the middle
        return max(0, h) * valley * 120

    horizon = H * 0.42
    nz, nx = 60, 90

    def project(u, z):
        sc = 1 / (z + 0.6)
        return W / 2 + u * W * 0.9 * sc, horizon + 600 * sc

    grid = []
    for iz in range(nz):
        z = 0.15 + iz * 0.12
        row = []
        for ix in range(nx + 1):
            u = (ix / nx - 0.5) * 2.4
            x, y = project(u, z)
            row.append((x, y - height(u, z) / (z + 0.6), iz / nz))
        grid.append(row)
    gc.set_line_width(2.2)
    for row in grid:
        t = row[0][2]
        gc.set_source_rgba(*mix(MAGENTA, VIOLET, t), 0.9 - 0.7 * t)
        gc.move_to(row[0][0], row[0][1])
        for x, y, _ in row[1:]:
            gc.line_to(x, y)
        gc.stroke()
    for ix in range(nx + 1):
        gc.move_to(grid[0][ix][0], grid[0][ix][1])
        for iz in range(1, nz):
            t = grid[iz][ix][2]
            gc.set_source_rgba(*mix(CYAN, VIOLET, t), 0.75 - 0.6 * t)
            gc.line_to(grid[iz][ix][0], grid[iz][ix][1])
            gc.stroke()
            gc.move_to(grid[iz][ix][0], grid[iz][ix][1])
    # moon
    mg = cairo.RadialGradient(W / 2, horizon - 260, 0, W / 2, horizon - 260, 260)
    mg.add_color_stop_rgba(0, 1, 1, 1, 1)
    mg.add_color_stop_rgba(0.55, *CYAN, 0.9)
    mg.add_color_stop_rgba(1, *CYAN, 0)
    gc.set_source(mg)
    gc.arc(W / 2, horizon - 260, 260, 0, 2 * math.pi)
    gc.fill()
    img = g.bloom(base, g.to_pil(gs))
    g.save(g.vignette(img, 0.6), "12-wireframe-terrain.jpg")


for fn in (circuit, planet, warp, terrain):
    fn()

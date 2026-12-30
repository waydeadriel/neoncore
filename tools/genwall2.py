#!/usr/bin/env python3
"""Second batch: bolder cyberpunk wallpapers. Reuses helpers from genwall.py."""
import math, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cairo
from PIL import Image, ImageFilter, ImageChops
import genwall as g

W, H, CYAN, VIOLET, MAGENTA = g.W, g.H, g.CYAN, g.VIOLET, g.MAGENTA
KATA = "アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン0123456789ΣΔΨ#$%"
JP = "Droid Sans Fallback"


def text(ctx, s, x, y, size, family="Orbitron", weight=cairo.FONT_WEIGHT_BOLD):
    ctx.select_font_face(family, cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(size)
    ctx.move_to(x, y)
    ctx.show_text(s)


# ---------------------------------------------------------------- 5. neon city
def city():
    s, ctx = g.surface()
    g.bg(ctx, (0.02, 0.01, 0.06), (0.10, 0.02, 0.14))
    g.stars(ctx, 300, H * 0.5, seed=8)
    base = g.to_pil(s)
    gs, gc = g.surface()
    rnd = random.Random(77)
    ground = H * 0.78
    # three depth layers of buildings
    for layer, (dark, hmin, hmax, wmin, wmax, wa) in enumerate([
            ((0.05, 0.03, 0.10), 500, 1100, 120, 260, 0.25),
            ((0.03, 0.02, 0.07), 300, 900, 160, 320, 0.5),
            ((0.012, 0.01, 0.03), 200, 1300, 200, 380, 0.9)]):
        x = -50
        while x < W:
            bw = rnd.uniform(wmin, wmax)
            bh = rnd.uniform(hmin, hmax)
            top = ground - bh
            gc.set_source_rgb(*dark)
            gc.rectangle(x, top, bw, bh)
            gc.fill()
            # windows
            col = rnd.choice([CYAN, MAGENTA, VIOLET, (1, 0.8, 0.4)])
            for wy in range(int(top + 30), int(ground - 20), 34):
                for wx in range(int(x + 16), int(x + bw - 20), 28):
                    if rnd.random() < 0.28:
                        gc.set_source_rgba(*col, wa * rnd.uniform(0.3, 1))
                        gc.rectangle(wx, wy, 12, 16)
                        gc.fill()
            # rooftop antenna + beacon
            if layer == 2 and rnd.random() < 0.4:
                ax = x + bw / 2
                gc.set_source_rgba(0.3, 0.3, 0.4, 1)
                gc.set_line_width(4)
                gc.move_to(ax, top)
                gc.line_to(ax, top - 120)
                gc.stroke()
                gc.set_source_rgba(1, 0.1, 0.3, 1)
                gc.arc(ax, top - 124, 7, 0, 2 * math.pi)
                gc.fill()
            # neon edge
            if layer == 2 and rnd.random() < 0.5:
                gc.set_source_rgba(*rnd.choice([CYAN, MAGENTA]), 0.9)
                gc.set_line_width(4)
                gc.move_to(x, ground)
                gc.line_to(x, top)
                gc.line_to(x + bw, top)
                gc.stroke()
            # vertical neon sign
            if layer == 2 and rnd.random() < 0.45:
                sx = x + rnd.uniform(10, bw - 70)
                sy = top + rnd.uniform(60, 300)
                col = rnd.choice([CYAN, MAGENTA, (1, 0.85, 0.2)])
                gc.set_source_rgba(*col, 1)
                gc.set_line_width(4)
                n = rnd.randint(3, 6)
                gc.rectangle(sx - 10, sy - 60, 72, n * 66 + 20)
                gc.stroke()
                for k in range(n):
                    text(gc, rnd.choice(KATA), sx, sy + k * 66, 54, JP)
            x += bw + rnd.uniform(-20, 30)
    # street + reflections
    gc.set_source_rgb(0.01, 0.005, 0.02)
    gc.rectangle(0, ground, W, H - ground)
    gc.fill()
    gc.set_source_rgba(*MAGENTA, 1)
    gc.set_line_width(5)
    gc.move_to(0, ground)
    gc.line_to(W, ground)
    gc.stroke()
    glow = g.to_pil(gs)
    # mirror the skyline into the wet street
    refl = glow.crop((0, int(ground - (H - ground)), W, int(ground))).transpose(Image.FLIP_TOP_BOTTOM)
    refl = refl.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.35))
    glow.paste(ImageChops.add(glow.crop((0, int(ground), W, H)), refl), (0, int(ground)))
    img = g.bloom(base, glow, radii=(4, 20, 70), gains=(0.8, 0.6, 0.5))
    # rain
    rs, rc = g.surface()
    rc.set_line_width(1.6)
    for _ in range(2600):
        x, y, L = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(30, 90)
        rc.set_source_rgba(0.7, 0.85, 1, rnd.uniform(0.08, 0.25))
        rc.move_to(x, y)
        rc.line_to(x - L * 0.18, y + L)
        rc.stroke()
    img = ImageChops.add(img, g.to_pil(rs))
    g.save(g.vignette(img, 0.55), "05-neon-city.jpg")


# ---------------------------------------------------------------- 6. digital rain
def rain():
    s, ctx = g.surface()
    g.bg(ctx, (0.0, 0.008, 0.02), (0.01, 0.0, 0.03))
    base = g.to_pil(s)
    gs, gc = g.surface()
    rnd = random.Random(99)
    size = 34
    for col in range(int(W / size) + 1):
        x = col * size
        depth = rnd.uniform(0.3, 1.0)
        fs = size * (0.6 + 0.4 * depth)
        head = rnd.uniform(-200, H + 400)
        length = rnd.randint(8, 40)
        hue = CYAN if rnd.random() < 0.8 else MAGENTA
        for k in range(length):
            y = head - k * fs * 1.05
            if y < -fs or y > H + fs:
                continue
            a = (1 - k / length) * depth
            if k == 0:
                gc.set_source_rgba(0.9, 1, 1, depth)
            else:
                gc.set_source_rgba(*hue, a * 0.85)
            text(gc, rnd.choice(KATA), x, y, fs, JP, cairo.FONT_WEIGHT_NORMAL)
    img = g.bloom(base, g.to_pil(gs), radii=(3, 12, 40), gains=(0.8, 0.6, 0.4))
    # centered tag
    ts, tc = g.surface()
    tc.set_source_rgba(0, 0, 0, 0.75)
    tc.rectangle(W / 2 - 900, H / 2 - 150, 1800, 300)
    tc.fill()
    tov = Image.frombuffer("RGBA", (W, H), bytes(ts.get_data()), "raw", "BGRA", 0, 1)
    img = img.convert("RGBA")
    img.alpha_composite(tov)
    img = img.convert("RGB")
    ls, lc = g.surface()
    lc.set_source_rgba(*CYAN, 1)
    lc.set_line_width(4)
    lc.rectangle(W / 2 - 900, H / 2 - 150, 1800, 300)
    lc.stroke()
    lc.select_font_face("Orbitron", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    lc.set_font_size(150)
    msg = "WAKE UP"
    ext = lc.text_extents(msg)
    text(lc, msg, W / 2 - ext.width / 2 - ext.x_bearing, H / 2 + 55, 150)
    lc.set_source_rgba(*MAGENTA, 1)
    lc.select_font_face("JetBrains Mono")
    lc.set_font_size(38)
    sub = "> neoncore://system.online_"
    e2 = lc.text_extents(sub)
    lc.move_to(W / 2 - e2.width / 2, H / 2 + 120)
    lc.show_text(sub)
    img = g.bloom(img, g.to_pil(ls), radii=(4, 18), gains=(0.9, 0.6))
    g.save(g.vignette(img, 0.5), "06-digital-rain.jpg")


# ---------------------------------------------------------------- 7. light tunnel
def tunnel():
    s, ctx = g.surface()
    g.bg(ctx, (0.005, 0.005, 0.02), (0.01, 0.005, 0.03))
    base = g.to_pil(s)
    gs, gc = g.surface()
    cx, cy = W / 2, H / 2
    n = 34
    for i in range(n):
        t = i / n
        sc = 0.03 + t ** 2.2 * 1.25
        w, h = W * sc, H * sc
        col = tuple(MAGENTA[k] * (1 - t) + CYAN[k] * t for k in range(3))
        gc.set_source_rgba(*col, 0.25 + 0.75 * t)
        gc.set_line_width(1 + 9 * t)
        r = 40 * sc
        x0, y0 = cx - w / 2, cy - h / 2
        gc.new_path()
        gc.arc(x0 + w - r, y0 + r, r, -math.pi / 2, 0)
        gc.arc(x0 + w - r, y0 + h - r, r, 0, math.pi / 2)
        gc.arc(x0 + r, y0 + h - r, r, math.pi / 2, math.pi)
        gc.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi)
        gc.close_path()
        gc.stroke()
    # converging rails
    for k in range(24):
        a = k * 2 * math.pi / 24
        gc.set_source_rgba(*CYAN, 0.35)
        gc.set_line_width(2)
        gc.move_to(cx, cy)
        gc.line_to(cx + math.cos(a) * W, cy + math.sin(a) * W)
        gc.stroke()
    # speed streaks
    rnd = random.Random(4)
    for _ in range(400):
        a = rnd.uniform(0, 2 * math.pi)
        r0 = rnd.uniform(200, 1400)
        L = rnd.uniform(60, 400) * (r0 / 1000)
        gc.set_source_rgba(*rnd.choice([CYAN, MAGENTA, (1, 1, 1)]), rnd.uniform(0.3, 0.9))
        gc.set_line_width(rnd.uniform(1.5, 4))
        gc.move_to(cx + math.cos(a) * r0, cy + math.sin(a) * r0)
        gc.line_to(cx + math.cos(a) * (r0 + L), cy + math.sin(a) * (r0 + L))
        gc.stroke()
    cg = cairo.RadialGradient(cx, cy, 0, cx, cy, 260)
    cg.add_color_stop_rgba(0, 1, 1, 1, 1)
    cg.add_color_stop_rgba(0.3, *MAGENTA, 0.7)
    cg.add_color_stop_rgba(1, *MAGENTA, 0)
    gc.set_source(cg)
    gc.arc(cx, cy, 260, 0, 2 * math.pi)
    gc.fill()
    img = g.bloom(base, g.to_pil(gs))
    g.save(g.vignette(img, 0.7), "07-light-tunnel.jpg")


# ---------------------------------------------------------------- 8. glitch logo
def glitch():
    s, ctx = g.surface()
    g.bg(ctx, (0.01, 0.012, 0.03), (0.02, 0.01, 0.05))
    # scanlines
    for y in range(0, H, 6):
        ctx.set_source_rgba(1, 1, 1, 0.018)
        ctx.rectangle(0, y, W, 2)
        ctx.fill()
    base = g.to_pil(s)

    def title_layer(col, dx):
        ls, lc = g.surface()
        lc.select_font_face("Orbitron", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        lc.set_font_size(330)
        msg = "NEONCORE"
        e = lc.text_extents(msg)
        lc.set_source_rgba(*col, 1)
        lc.move_to(W / 2 - e.width / 2 - e.x_bearing + dx, H / 2 + e.height / 2 - 60)
        lc.show_text(msg)
        lc.set_font_size(52)
        lc.select_font_face("JetBrains Mono")
        sub = "// NEURAL INTERFACE ONLINE // 0x7E3F // " + "ネオンコア"
        e2 = lc.text_extents(sub)
        lc.move_to(W / 2 - e2.width / 2 + dx, H / 2 + 230)
        lc.show_text(sub)
        return g.to_pil(ls)

    r = title_layer((1, 0.1, 0.5), -14)
    c = title_layer((0.0, 0.9, 1.0), 14)
    w = title_layer((1, 1, 1), 0)
    layer = ImageChops.add(ImageChops.add(r, c), w.point(lambda v: int(v * 0.6)))
    # horizontal slice displacement
    rnd = random.Random(13)
    out = layer.copy()
    for _ in range(26):
        y = rnd.randint(int(H * 0.3), int(H * 0.72))
        hh = rnd.randint(6, 46)
        dx = rnd.randint(-160, 160)
        band = layer.crop((0, y, W, y + hh))
        out.paste((0, 0, 0), (0, y, W, y + hh))
        out.paste(band, (dx, y))
    # HUD corner brackets
    hs, hc = g.surface()
    hc.set_source_rgba(*CYAN, 0.9)
    hc.set_line_width(6)
    m, L = 140, 220
    for sx, sy in [(m, m), (W - m, m), (m, H - m), (W - m, H - m)]:
        dx = 1 if sx < W / 2 else -1
        dy = 1 if sy < H / 2 else -1
        hc.move_to(sx, sy + dy * L)
        hc.line_to(sx, sy)
        hc.line_to(sx + dx * L, sy)
        hc.stroke()
    hc.select_font_face("JetBrains Mono")
    hc.set_font_size(34)
    hc.set_source_rgba(*MAGENTA, 0.85)
    for i, line in enumerate(["SYS.STATUS ........ NOMINAL", "UPLINK ............ SECURE",
                              "CORE TEMP ......... 34.2°C", "SESSION ........... ACTIVE"]):
        hc.move_to(m + 40, H - m - 200 + i * 48)
        hc.show_text(line)
    out = ImageChops.add(out, g.to_pil(hs))
    img = g.bloom(base, out, radii=(5, 22, 80), gains=(0.9, 0.7, 0.5))
    g.save(g.vignette(img, 0.6), "08-glitch-core.jpg")


for fn in (city, rain, tunnel, glitch):
    fn()

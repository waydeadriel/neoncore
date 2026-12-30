#!/usr/bin/env python3
"""Shared helpers for the procedural NeonCore wallpapers (cyan / violet / magenta on deep navy)."""
import math, random, os
import cairo
from PIL import Image, ImageFilter, ImageChops

W, H = 3840, 2160
OUT = os.path.expanduser("~/Pictures/Wallpapers/Futuristic")

CYAN = (0.0, 0.90, 1.0)
VIOLET = (0.48, 0.36, 1.0)
MAGENTA = (1.0, 0.17, 0.84)
BG_TOP = (0.012, 0.016, 0.050)
BG_BOT = (0.030, 0.020, 0.080)


def surface():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return s, cairo.Context(s)


def bg(ctx, top=BG_TOP, bot=BG_BOT):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bot)
    ctx.set_source(g)
    ctx.paint()


def to_pil(s):
    return Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB")


def bloom(base, glow_layer, radii=(6, 24, 70), gains=(1.0, 0.8, 0.6)):
    out = ImageChops.add(base, glow_layer)
    for r, g in zip(radii, gains):
        b = glow_layer.filter(ImageFilter.GaussianBlur(r))
        if g != 1.0:
            b = b.point(lambda v, g=g: int(v * g))
        out = ImageChops.add(out, b)
    return out


def vignette(img, strength=0.55):
    s, ctx = surface()
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, W * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, strength)
    ctx.set_source(g)
    ctx.paint()
    v = Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1)
    base = img.convert("RGBA")
    base.alpha_composite(v)
    return base.convert("RGB")


def stars(ctx, n, ymax=H, seed=1):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y = rnd.uniform(0, W), rnd.uniform(0, ymax)
        r = rnd.choice([0.8, 1, 1.2, 1.6, 2.2])
        ctx.set_source_rgba(0.8, 0.9, 1, rnd.uniform(0.15, 0.8))
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.fill()


def save(img, name):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    img.save(p, quality=95)
    print(p)

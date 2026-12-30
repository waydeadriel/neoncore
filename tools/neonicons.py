#!/usr/bin/env python3
"""NeonCore icon theme generator.

Design grammar:
  * body with square top-left / bottom-right corners and 45-degree cuts at top-right and bottom-left
  * a detached OUTLINED triangle tab in the top-right cut
  * a SOLID accent triangle in the bottom-left cut, carrying a status LED dot
Folders use the landscape body, files the portrait body (the tab becomes the dog-ear),
apps and devices a square "chip". Glow is faked with stacked strokes because QtSvg
(which renders KDE icons) ignores SVG filters.

usage: neonicons.py OUT_THEME_DIR
"""
import math, os, sys
import cairo

OUT = sys.argv[1]

# NeonCore palette
CYAN, MAGENTA, VIOLET, BLUE = "#00e5ff", "#ff2bd6", "#7a5cff", "#5a63f2"
GREEN, GOLD, RED, ICE = "#28ffaa", "#ffd23f", "#ff406e", "#d6f6ff"
LED = "#e8ffff"


# ------------------------------------------------------------------ primitives
def pts(p):
    return " ".join(f"{x:g},{y:g}" for x, y in p)


def glow_poly(p, color, w=1.8, fill="none", closed=True):
    tag = "polygon" if closed else "polyline"
    out = []
    for width, op in ((w * 3.4, 0.10), (w * 2.0, 0.28)):
        out.append(f'<{tag} points="{pts(p)}" fill="none" stroke="{color}" stroke-width="{width:g}" '
                   f'stroke-opacity="{op}" stroke-linejoin="miter"/>')
    out.append(f'<{tag} points="{pts(p)}" fill="{fill}" stroke="{color}" stroke-width="{w:g}" stroke-linejoin="miter"/>')
    return "\n".join(out)


def body_fill(p, grad="bodyGrad"):
    return f'<polygon points="{pts(p)}" fill="url(#{grad})"/>'


def defs():
    return f'''<defs>
  <linearGradient id="bodyGrad" x1="0" y1="0" x2="0.4" y2="1">
    <stop offset="0" stop-color="#16213f" stop-opacity="0.96"/>
    <stop offset="1" stop-color="#070a16" stop-opacity="0.96"/>
  </linearGradient>
  <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#ffffff" stop-opacity="0.10"/>
    <stop offset="0.5" stop-color="#ffffff" stop-opacity="0"/>
  </linearGradient>
</defs>'''


def svg(content, vb="0 0 64 64"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="64" height="64">\n{defs()}\n{content}\n</svg>\n'


# ------------------------------------------------------------------ text as paths (via cairo)
def text_path(text, cx, cy, max_w, max_h, font="Orbitron"):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 10, 10)
    c = cairo.Context(s)
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(100)
    xb, yb, w, h, _, _ = c.text_extents(text)
    k = min(max_w / w, max_h / h)
    c.set_font_size(100 * k)
    xb, yb, w, h, _, _ = c.text_extents(text)
    c.move_to(cx - w / 2 - xb, cy - h / 2 - yb)
    c.text_path(text)
    d = []
    for kind, p in c.copy_path():
        if kind == cairo.PATH_MOVE_TO:
            d.append(f"M{p[0]:.2f} {p[1]:.2f}")
        elif kind == cairo.PATH_LINE_TO:
            d.append(f"L{p[0]:.2f} {p[1]:.2f}")
        elif kind == cairo.PATH_CURVE_TO:
            d.append("C" + " ".join(f"{v:.2f}" for v in p))
        elif kind == cairo.PATH_CLOSE_PATH:
            d.append("Z")
    return " ".join(d)


# ------------------------------------------------------------------ glyphs (24x24 line art)
# each glyph: list of ("path", d) / ("circle", cx, cy, r) / ("fill", d)
def gear():
    d, n, ro, ri = [], 8, 9.5, 7.2
    for i in range(n * 2):
        a0 = i * math.pi / n - math.pi / (n * 2.6)
        a1 = i * math.pi / n + math.pi / (n * 2.6)
        r = ro if i % 2 == 0 else ri
        for a in (a0, a1):
            d.append(f"{12 + r * math.cos(a):.2f} {12 + r * math.sin(a):.2f}")
    return [("path", "M" + " L".join(d) + " Z"), ("circle", 12, 12, 3)]


def star(n=5, ro=9.5, ri=4, cx=12, cy=12.5):
    d = []
    for i in range(n * 2):
        a = -math.pi / 2 + i * math.pi / n
        r = ro if i % 2 == 0 else ri
        d.append(f"{cx + r * math.cos(a):.2f} {cy + r * math.sin(a):.2f}")
    return [("path", "M" + " L".join(d) + " Z")]


G = {
    "home": [("path", "M3 12 L12 4 L21 12 M6 10 V20 H18 V10 M10 20 V14 H14 V20")],
    "monitor": [("path", "M3 4 H21 V16 H3 Z M8 20 H16 M12 16 V20")],
    "docs": [("path", "M5 3 H14 L19 8 V21 H5 Z M14 3 V8 H19 M8 12 H16 M8 15.5 H16 M8 19 H13")],
    "download": [("path", "M12 3 V15 M7 10 L12 15 L17 10 M4 17 V21 H20 V17")],
    "upload": [("path", "M12 15 V3 M7 8 L12 3 L17 8 M4 17 V21 H20 V17")],
    "music": [("path", "M9 18 V5 L20 3 V16"), ("circle", 6.5, 18, 2.6), ("circle", 17.5, 16, 2.6)],
    "picture": [("path", "M3 4 H21 V20 H3 Z M3 16 L9 10 L14 15 L17 12 L21 16"), ("circle", 16, 8, 1.7)],
    "video": [("path", "M3 5 H21 V19 H3 Z M10 9 V15 L15 12 Z")],
    "film": [("path", "M4 3 H20 V21 H4 Z M8 3 V21 M16 3 V21 M4 8 H8 M4 12 H8 M4 16 H8 M16 8 H20 M16 12 H20 M16 16 H20")],
    "template": [("dash", "M5 3 H19 V21 H5 Z"), ("path", "M9 9 H15 M9 13 H15")],
    "share": [("path", "M8 11 L16 7 M8 13 L16 17"), ("circle", 6, 12, 2.5), ("circle", 18, 6, 2.5), ("circle", 18, 18, 2.5)],
    "globe": [("circle", 12, 12, 9), ("path", "M3 12 H21 M12 3 C7.5 7 7.5 17 12 21 M12 3 C16.5 7 16.5 17 12 21")],
    "trash": [("path", "M4 7 H20 M9 7 V4 H15 V7 M6 7 L7.5 21 H16.5 L18 7 M10 11 V17 M14 11 V17")],
    "trash-full": [("path", "M4 7 H20 M9 7 V4 H15 V7 M6 7 L7.5 21 H16.5 L18 7 M10 11 V17 M14 11 V17 M3 3 L6 5 M21 3 L18 5")],
    "cloud": [("path", "M7 19 H17 A4.5 4.5 0 0 0 17.5 10 A6 6 0 0 0 6 10.5 A4.3 4.3 0 0 0 7 19 Z")],
    "git": [("path", "M7 7.5 V16.5 M17 11.5 C17 15 7 13 7 16.5"), ("circle", 7, 5, 2.5), ("circle", 7, 19, 2.5), ("circle", 17, 9, 2.5)],
    "code": [("path", "M8 6 L2.5 12 L8 18 M16 6 L21.5 12 L16 18 M14 3.5 L10 20.5")],
    "terminal": [("path", "M2.5 4 H21.5 V20 H2.5 Z M6.5 9 L10.5 12 L6.5 15 M12.5 16 H17.5")],
    "gear": gear(),
    "orbit": [("circle", 12, 12, 4), ("path", "M1.5 12 A10.5 4.5 -30 1 0 22.5 12 A10.5 4.5 -30 1 0 1.5 12")],
    "camera": [("path", "M2.5 8 H7.5 L9.5 5 H14.5 L16.5 8 H21.5 V19.5 H2.5 Z"), ("circle", 12, 13.3, 3.8)],
    "crosshair": [("circle", 12, 12, 7.5), ("path", "M12 2 V7 M12 17 V22 M2 12 H7 M17 12 H22")],
    "search": [("circle", 10, 10, 6.3), ("path", "M14.7 14.7 L21 21")],
    "mail": [("path", "M2.5 5.5 H21.5 V18.5 H2.5 Z M2.5 5.5 L12 13 L21.5 5.5")],
    "shield": [("path", "M12 2.5 L20 5.5 V12 C20 17 16 20.3 12 21.5 C8 20.3 4 17 4 12 V5.5 Z M8.5 12 L11 14.5 L15.5 9.5")],
    "lock": [("path", "M5 11 H19 V21 H5 Z M8 11 V7.5 C8 2.5 16 2.5 16 7.5 V11 M12 15 V17")],
    "key": [("circle", 7.5, 12, 4.2), ("path", "M11.7 12 H21.5 M18.5 12 V15.5 M21.5 12 V14.5")],
    "star": star(),
    "clock": [("circle", 12, 12, 9), ("path", "M12 7 V12 L15.5 14")],
    "hash": [("path", "M9.5 3 L7.5 21 M16.5 3 L14.5 21 M4 8.5 H20.5 M3.5 15.5 H20")],
    "grid": [("path", "M4 4 H10 V10 H4 Z M14 4 H20 V10 H14 Z M4 14 H10 V20 H4 Z M14 14 H20 V20 H14 Z")],
    "pulse": [("path", "M2 12.5 H6.5 L9.5 5 L14 19.5 L17 12.5 H22")],
    "cube": [("path", "M12 2.5 L20.5 7.2 V16.8 L12 21.5 L3.5 16.8 V7.2 Z M3.5 7.2 L12 12 L20.5 7.2 M12 12 V21.5")],
    "gamepad": [("path", "M6.5 7.5 H17.5 C21 7.5 22.5 17.5 19 17.5 C17 17.5 16 14.5 12 14.5 C8 14.5 7 17.5 5 17.5 C1.5 17.5 3 7.5 6.5 7.5 Z M7.5 9.5 V13 M5.8 11.25 H9.2"), ("circle", 15.5, 10.5, 0.9), ("circle", 17.5, 12.5, 0.9)],
    "book": [("path", "M3 4.5 H9.5 C11 4.5 12 5.5 12 7 V20 C12 19 11 18.5 9.5 18.5 H3 Z M21 4.5 H14.5 C13 4.5 12 5.5 12 7 V20 C12 19 13 18.5 14.5 18.5 H21 Z")],
    "bag": [("path", "M4.5 8 H19.5 L18.3 21 H5.7 Z M8.5 8 V6.5 C8.5 2.3 15.5 2.3 15.5 6.5 V8")],
    "play": [("path", "M7 4 L19.5 12 L7 20 Z")],
    "pen": [("path", "M4 20 L5 15 L15.5 4.5 L19.5 8.5 L9 19 Z M13.5 6.5 L17.5 10.5")],
    "chat": [("path", "M3 4.5 H21 V16 H11 L6 20 V16 H3 Z M7 9 H17 M7 12 H14")],
    "box": [("path", "M3 8 H21 V20.5 H3 Z M3 8 L5 4 H19 L21 8 M9.5 12 H14.5")],
    "updown": [("path", "M8 3.5 V20 M4 16 L8 20 L12 16 M16 20.5 V4 M12 8 L16 4 L20 8")],
    "wifi": [("path", "M2.5 9 C8 4 16 4 21.5 9 M5.5 12.3 C9.3 9 14.7 9 18.5 12.3 M8.6 15.5 C10.6 14 13.4 14 15.4 15.5"), ("circle", 12, 19, 1.2)],
    "bluetooth": [("path", "M6.5 7.5 L17 16.5 L12 21 V3 L17 7.5 L6.5 16.5")],
    "power": [("path", "M12 2.5 V11.5 M6.6 6 A8.2 8.2 0 1 0 17.4 6")],
    "battery": [("path", "M2.5 7.5 H18.5 V16.5 H2.5 Z M18.5 10 H21 V14 H18.5 M5.5 10.5 V13.5 M8.5 10.5 V13.5 M11.5 10.5 V13.5")],
    "keyboard": [("path", "M2.5 6.5 H21.5 V17.5 H2.5 Z M5.5 9.7 H6.5 M8.5 9.7 H9.5 M11.5 9.7 H12.5 M14.5 9.7 H15.5 M17.5 9.7 H18.5 M7 14 H17")],
    "mouse": [("path", "M12 2.5 C16 2.5 18 5.5 18 9.5 V15 C18 19 15.3 21.5 12 21.5 C8.7 21.5 6 19 6 15 V9.5 C6 5.5 8 2.5 12 2.5 Z M12 2.5 V9")],
    "speaker": [("path", "M3.5 9 H7.5 L12.5 5 V19 L7.5 15 H3.5 Z M15.5 9 C17.3 10.5 17.3 13.5 15.5 15 M18 6.5 C21.7 9 21.7 15 18 17.5")],
    "bell": [("path", "M6 17 V11 C6 7 8.8 4.5 12 4.5 C15.2 4.5 18 7 18 11 V17 Z M4 17 H20 M10 20.5 H14")],
    "users": [("circle", 9, 7.5, 3.5), ("path", "M2.5 20 C2.5 14 15.5 14 15.5 20 M16.5 4.8 A3 3 0 0 1 16.5 10.6 M18 14 C20.5 14.5 21.5 16.5 21.5 19.5")],
    "font": [("path", "M4.5 20.5 L12 3.5 L19.5 20.5 M7.5 14 H16.5")],
    "palette": [("path", "M12 3 C6.5 3 3 7 3 12 C3 17 6.5 21 11 21 C13 21 13 19 12 18 C11 16.5 12 15 14 15 H17 C19.5 15 21 13.5 21 11 C21 6.5 17 3 12 3 Z"), ("circle", 7.5, 11, 1.3), ("circle", 10.5, 7, 1.3), ("circle", 15, 7.5, 1.3)],
    "brush": [("path", "M13.5 3.5 L20.5 10.5 L11 20 L4 13 Z M4 13 L2.5 21.5 L11 20 M9 8 L16 15")],
    "window": [("path", "M2.5 4.5 H21.5 V19.5 H2.5 Z M2.5 8.5 H21.5"), ("circle", 5.5, 6.5, 0.6), ("circle", 7.8, 6.5, 0.6)],
    "sparkle": [("path", "M12 2.5 L14 10 L21.5 12 L14 14 L12 21.5 L10 14 L2.5 12 L10 10 Z")],
    "access": [("circle", 12, 4.5, 2), ("path", "M4 8.5 H20 M12 8.5 V14 M12 14 L8 21 M12 14 L16 21")],
    "desktops": [("path", "M2.5 6 H15.5 V16 H2.5 Z M8.5 9.5 H21.5 V19.5 H8.5 Z")],
    "touchpad": [("path", "M3 4 H21 V20 H3 Z M3 15.5 H21 M12 15.5 V20")],
    "printer": [("path", "M7 9 V3 H17 V9 M7 17 H3.5 V9 H20.5 V17 H17 M7 13.5 H17 V21 H7 Z")],
    "server": [("path", "M3.5 3.5 H20.5 V10 H3.5 Z M3.5 14 H20.5 V20.5 H3.5 Z M6.5 6.8 H8 M6.5 17.3 H8 M12 10 V14")],
    "phone": [("path", "M7 2.5 H17 V21.5 H7 Z M10.5 18.5 H13.5")],
    "headphones": [("path", "M4 16 V12 A8 8 0 0 1 20 12 V16 M3.5 13.5 H7.5 V20.5 H3.5 Z M16.5 13.5 H20.5 V20.5 H16.5 Z")],
    "webcam": [("circle", 12, 10, 6.5), ("circle", 12, 10, 2.3), ("path", "M8 21 H16 M12 16.5 V21")],
    "sd": [("path", "M6 3 H15 L18 6 V21 H6 Z M9 6 V9.5 M12 6 V9.5 M15 7 V9.5")],
    "usb": [("path", "M9 2.5 H15 V8 H9 Z M7 8 H17 V18 C17 20 15 21.5 12 21.5 C9 21.5 7 20 7 18 Z M11 5 H11.01 M13 5 H13.01")],
    "disc": [("circle", 12, 12, 9), ("circle", 12, 12, 2.5), ("path", "M12 5.5 A6.5 6.5 0 0 1 18.5 12")],
    "bug": [("path", "M8 8.5 H16 V15.5 A4 4 0 0 1 8 15.5 Z M12 8.5 V19.5 M8 12 H4 M16 12 H20 M8 16 H4.5 M16 16 H19.5 M9.5 8.5 L7.5 5 M14.5 8.5 L16.5 5")],
    "logout": [("path", "M14 3.5 H20.5 V20.5 H14 M10 7.5 L5.5 12 L10 16.5 M5.5 12 H16")],
    "map": [("path", "M3 6 L9 3.5 L15 6 L21 3.5 V18 L15 20.5 L9 18 L3 20.5 Z M9 3.5 V18 M15 6 V20.5")],
    "calendar": [("path", "M3 5 H21 V21 H3 Z M3 9.5 H21 M8 3 V7 M16 3 V7 M7 13 H9 M11 13 H13 M15 13 H17 M7 17 H9 M11 17 H13")],
    "android": [("path", "M5 11 A7 7 0 0 1 19 11 Z M5 13 H19 V19 H5 Z M8 4.5 L6.5 2.5 M16 4.5 L17.5 2.5"), ("circle", 9, 8, 0.8), ("circle", 15, 8, 0.8)],
    "database": [("path", "M4 5.5 C4 2 20 2 20 5.5 C20 9 4 9 4 5.5 Z M4 5.5 V18.5 C4 22 20 22 20 18.5 V5.5 M4 12 C4 15.5 20 15.5 20 12")],
    "tor": [("circle", 12, 13, 8.5), ("circle", 12, 13, 5.2), ("circle", 12, 13, 2), ("path", "M12 4.5 C13 3 14.5 2.5 16 2.5")],
    "eye": [("path", "M2 12 C6 5 18 5 22 12 C18 19 6 19 2 12 Z"), ("circle", 12, 12, 3.2)],
    "broom": [("path", "M19.5 3 L11 11.5 M7 10.5 L13.5 17 M7 10.5 C4.5 11 3 13 2.5 21.5 C11 21 13 19.5 13.5 17 Z M5 15 L8 18")],
    "fire": [("path", "M12 21.5 C7.5 21.5 5 18.5 5 15 C5 10 10 8 9.5 2.5 C14 4.5 16 8.5 15 12 C16.5 11.5 17.5 10 17.5 8.5 C19.5 11 19.5 13.5 19 15.5 C18 19 15.5 21.5 12 21.5 Z")],
    "info": [("circle", 12, 12, 9), ("path", "M12 10.5 V17 M12 7 V7.5")],
    "text": [("path", "M4 5 H20 M12 5 V20 M8 20 H16")],
    "vpn": [("path", "M12 2.5 L20 5.5 V12 C20 17 16 20.3 12 21.5 C8 20.3 4 17 4 12 V5.5 Z"), ("circle", 12, 10.5, 2.3), ("path", "M12 12.8 V16.5")],
    "spell": [("path", "M3 15 L6.5 5 L10 15 M4.2 11.5 H8.8 M12.5 13.5 L16 17 L21.5 8.5")],
    "ruler": [("path", "M3 15.5 L15.5 3 L21 8.5 L8.5 21 Z M7.5 11 L9.5 13 M10.5 8 L12.5 10 M13.5 5 L15.5 7")],
    "vnc": [("path", "M2.5 4 H15 V13 H2.5 Z M9 15.5 H21.5 V20.5 H9 Z M18 13 V8 H12")],
    "shredder": [("path", "M5 10 H19 V14 H5 Z M7 3 H17 V10 M7 14 V21 M10 14 V19 M13 14 V21 M16 14 V18")],
}


def glyph(name, cx, cy, size, color, stroke=2.0, extra=""):
    """Place glyph `name` (24x24 art) centred at (cx, cy), `size` units wide."""
    s = size / 24
    sw = stroke / s
    tr = f'transform="translate({cx - size / 2:g},{cy - size / 2:g}) scale({s:g})"'
    parts = []
    for layer_w, op in ((sw * 2.6, 0.16), (sw, 1.0)):
        for item in G[name]:
            kind = item[0]
            common = f'fill="none" stroke="{color}" stroke-width="{layer_w:g}" stroke-opacity="{op}" stroke-linecap="round" stroke-linejoin="round"'
            if kind == "path":
                parts.append(f'<path d="{item[1]}" {common}/>')
            elif kind == "dash":
                parts.append(f'<path d="{item[1]}" {common} stroke-dasharray="{3 / 1:g} {2:g}"/>')
            elif kind == "circle":
                parts.append(f'<circle cx="{item[1]}" cy="{item[2]}" r="{item[3]}" {common}/>')
    return f'<g {tr} {extra}>' + "".join(parts) + "</g>"


def led(x, y, r=1.3):
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r * 2.2:g}" fill="{LED}" fill-opacity="0.25"/>'
            f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{LED}"/>')


# ------------------------------------------------------------------ the three bodies
def folder(accent=CYAN, emblem=None, emblem_color=None, edge=CYAN, open_=False):
    body = [(5, 13), (41, 13), (59, 31), (59, 54), (23, 54), (5, 36)]
    tab = [(46.5, 13), (59, 13), (59, 25.5)]
    if open_:
        # the state tab pops away from the body when the folder is open
        tab = [(x + 2.5, y - 2.5) for x, y in tab]
    tri = [(5, 42), (5, 54), (17, 54)]
    # the detached tab is the folder's state indicator: category colour, solid for special folders
    tab_fill = accent if emblem else "none"
    parts = [body_fill(body), f'<polygon points="{pts(body)}" fill="url(#sheen)"/>', glow_poly(body, edge, 1.8),
             glow_poly(tab, accent, 1.5, fill=tab_fill), f'<polygon points="{pts(tri)}" fill="{accent}"/>', glow_poly(tri, accent, 0.8, fill=accent),
             led(8.6, 50.4)]
    if open_:
        parts.append(glow_poly([(14, 22), (36, 22), (46, 32)], edge, 1.2, closed=False))
    if emblem:
        parts.append(glyph(emblem, 32.5, 33.5, 17, emblem_color or accent, 1.9))
    return svg("\n".join(parts))


def glow_path(d, color, w=1.6, op=1.0, cap="square", join="miter"):
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w * 2.6:g}" stroke-opacity="{0.16 * op:g}" stroke-linecap="{cap}" stroke-linejoin="{join}"/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w:g}" stroke-opacity="{op:g}" stroke-linecap="{cap}" stroke-linejoin="{join}"/>')


def arc_d(cx, cy, r, a0, a1):
    """SVG arc path between angles (degrees, 0 = 3 o'clock, clockwise)."""
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return f"M{x0:.2f} {y0:.2f} A{r} {r} 0 {large} 1 {x1:.2f} {y1:.2f}"


def label_paths(text, cx, cy, w, h, color):
    d = text_path(text, cx, cy, w, h)
    return (f'<path d="{d}" fill="{color}" fill-opacity="0.22" stroke="{color}" stroke-opacity="0.22" stroke-width="2.4"/>'
            f'<path d="{d}" fill="{color}"/>')


# ---- FILES: HUD data card (corner brackets like the splash screen, type label, segmented data bar)
def file(accent=CYAN, label=None, emblem=None, edge=None):
    x0, y0, x1, y1, L = 13, 5, 51, 59, 8
    parts = [f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="url(#bodyGrad)"/>',
             f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="url(#sheen)"/>',
             f'<rect x="{x0 + .5}" y="{y0 + .5}" width="{x1 - x0 - 1}" height="{y1 - y0 - 1}" fill="none" stroke="{ICE}" stroke-opacity="0.28" stroke-width="1"/>']
    for cx, cy, dx, dy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        parts.append(glow_path(f"M{cx} {cy + dy * L} V{cy} H{cx + dx * L}", accent, 2.4))
    # header telemetry: three short bars + status dot
    parts.append(f'<path d="M19 12 H25 M27.5 12 H30.5 M33 12 H34.5" stroke="{ICE}" stroke-opacity="0.45" stroke-width="1.6"/>')
    parts.append(f'<circle cx="45" cy="12" r="2.6" fill="{accent}" fill-opacity="0.25"/><circle cx="45" cy="12" r="1.3" fill="{accent}"/>')
    # segmented data bar (slanted cells, the window decoration's motif)
    for i in range(5):
        x = 19 + i * 5.6
        op = 1.0 if i < 3 else 0.3
        parts.append(f'<polygon points="{x},53 {x + 4},53 {x + 2.6},50 {x - 1.4},50" fill="{accent}" fill-opacity="{op}"/>')
    if emblem:
        parts.append(glyph(emblem, 32, 28, 17, accent, 1.8))
    if label:
        parts.append(label_paths(label, 32, 42 if emblem else 31.5, 30 if len(label) > 2 else 22, 7.5 if emblem else 11, accent))
    return svg("\n".join(parts))


# ---- APPS: splash-screen HUD ring; the outer arc segments carry brand colours when an app has them
# ---- APPS & DEVICES: free-standing neon-tube symbols (no container)
# Each stroke of the glyph is drawn like a neon sign tube: wide soft halo, a coloured tube whose
# colour runs along a gradient (brand colours for well-known apps), and a white-hot filament.
FACETS = ["#8fb4ff", "#5326c9", "#5a63f2", "#d29bf0", "#2c27b8", "#8a72e6"]


def _visible(col):
    """Brand colours too dark to glow on a dark panel get lifted towards ice."""
    r, g, b = (int(col[i:i + 2], 16) for i in (1, 3, 5))
    lum = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255
    if lum >= 0.22:
        return col
    k = 0.55
    return "#%02x%02x%02x" % tuple(int(c + (v - c) * k) for c, v in zip((r, g, b), (214, 246, 255)))


def _tube_defs(colors):
    colors = [_visible(c) for c in colors]
    if len(colors) == 1:
        colors = colors * 2
    stops = "".join(f'<stop offset="{i / (len(colors) - 1):.3f}" stop-color="{c}"/>' for i, c in enumerate(colors))
    # user-space gradients: bounding-box ones vanish on perfectly straight strokes (zero-area bbox)
    return colors, (f'<defs><linearGradient id="tube" gradientUnits="userSpaceOnUse" x1="2" y1="2" x2="22" y2="22">{stops}</linearGradient>'
                    f'<linearGradient id="tube64" gradientUnits="userSpaceOnUse" x1="6" y1="12" x2="58" y2="52">{stops}</linearGradient></defs>')


def neon_glyph(name, colors, size=48, cx=32, cy=32):
    s = size / 24
    tr = f'transform="translate({cx - size / 2:g},{cy - size / 2:g}) scale({s:g})"'
    halo = colors[0]
    layers = [  # (stroke, width in 64-units, opacity)
        (halo, 9.0, 0.10), (colors[-1], 5.2, 0.22), ("url(#tube)", 3.0, 1.0), ("#ffffff", 0.9, 0.75)]
    out = []
    for col, w, op in layers:
        sw = w / s
        common = f'fill="none" stroke="{col}" stroke-width="{sw:g}" stroke-opacity="{op}" stroke-linecap="round" stroke-linejoin="round"'
        for item in G[name]:
            if item[0] in ("path", "dash"):
                dash = ' stroke-dasharray="3 2"' if item[0] == "dash" else ""
                out.append(f'<path d="{item[1]}" {common}{dash}/>')
            elif item[0] == "circle":
                out.append(f'<circle cx="{item[1]}" cy="{item[2]}" r="{item[3]}" {common}/>')
    return f'<g {tr}>' + "".join(out) + "</g>"


def neon_label(text, colors):
    d = text_path(text, 32, 32, 50, 26)
    return (f'<path d="{d}" fill="none" stroke="{colors[0]}" stroke-opacity="0.12" stroke-width="7" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{colors[-1]}" stroke-opacity="0.25" stroke-width="3.6" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="url(#tube64)"/>'
            f'<path d="{d}" fill="none" stroke="#ffffff" stroke-opacity="0.55" stroke-width="0.7" stroke-linejoin="round"/>')


def chip(accent=CYAN, emblem=None, emblem_color=None, edge=None, label=None, logo=None, brand=None, name=None):
    import neondetail, neonglyphs
    cols = brand or [accent, MAGENTA]
    if emblem and emblem in neonglyphs.D:
        return neondetail.render(cols, neonglyphs.D[emblem], svg, _tube_defs, name=name)
    colors, defs_ = _tube_defs(cols)
    if label:
        return neondetail.render(cols, neonglyphs.monogram(label), svg, _tube_defs, extra=neon_label(label, colors))
    body = neon_glyph(emblem, colors) if emblem else ""
    return svg(defs_ + body + (logo or ""))


def facet(accent=CYAN, emblem=None, name=None):
    import neondetail, neonglyphs
    cols = ["#8fb4ff", "#7a5cff", "#d29bf0"]
    if emblem in neonglyphs.D:
        return neondetail.render(cols, neonglyphs.D[emblem], svg, _tube_defs, name=name)
    colors, defs_ = _tube_defs(cols)
    return svg(defs_ + neon_glyph(emblem, colors))


def drive(accent=CYAN, kind="hdd"):
    """Storage: an elongated faceted crystal bar with a light strip."""
    top = [(4, 32), (13, 20), (51, 20), (60, 32)]
    bot = [(60, 32), (51, 44), (13, 44), (4, 32)]
    parts = [f'<polygon points="{pts(top)}" fill="#8fb4ff" fill-opacity="0.55"/>',
             f'<polygon points="{pts(bot)}" fill="#2c27b8" fill-opacity="0.75"/>',
             f'<polygon points="18,24 46,24 50,30 14,30" fill="#070a16" fill-opacity="0.85"/>',
             glow_poly(top + bot[1:-1], ICE, 1.4),
             glow_path("M14 37 H42", accent, 2.4, cap="butt")]
    for x in range(20, 40, 4):
        parts.append(f'<path d="M{x} 25.5 L{x + 2} 28.5" stroke="{ICE}" stroke-opacity="0.5" stroke-width="1.1"/>')
    if kind == "ssd":
        parts.append(f'<path d="{text_path("NVME", 50, 37, 9, 4)}" fill="{accent}"/>')
    elif kind == "usb":
        parts.append(glyph("usb", 50, 37, 8, accent, 1.2))
    elif kind == "optical":
        parts.append(glyph("disc", 50, 37, 8, accent, 1.2))
    elif kind == "virtual":
        parts.append(glyph("cube", 50, 37, 8, accent, 1.2))
    return svg("\n".join(parts))


# ------------------------------------------------------------------ catalogue
def write(ctx, name, data):
    d = os.path.join(OUT, "scalable", ctx)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, name + ".svg"), "w") as f:
        f.write(data)


def alias(ctx, name, target):
    d = os.path.join(OUT, "scalable", ctx)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name + ".svg")
    if os.path.lexists(p):
        os.remove(p)
    os.symlink(target + ".svg", p)


PLACES = {
    # name: (accent, emblem, aliases)
    "folder": (CYAN, None, ["inode-directory:mimetypes", "folder-blue", "folder-cyan", "default-folder"]),
    "folder-open": (CYAN, None, ["folder-drag-accept", "folder-visiting"]),
    "user-home": (CYAN, "home", ["folder-home", "go-home:places"]),
    "user-desktop": (VIOLET, "monitor", ["folder-desktop", "desktop"]),
    "folder-documents": (VIOLET, "docs", ["folder-document", "folder-text"]),
    "folder-download": (CYAN, "download", ["folder-downloads"]),
    "folder-music": (MAGENTA, "music", ["folder-sound", "folder-audio"]),
    "folder-pictures": (MAGENTA, "picture", ["folder-images", "folder-image", "folder-photos", "folder-screenshots"]),
    "folder-videos": (MAGENTA, "video", ["folder-video", "folder-movies"]),
    "folder-templates": (VIOLET, "template", ["folder-txt"]),
    "folder-publicshare": (GREEN, "share", ["folder-public", "folder-share"]),
    "folder-network": (BLUE, "globe", ["folder-remote", "network-workgroup", "folder-remote-symbolic"]),
    "folder-cloud": (BLUE, "cloud", ["folder-dropbox", "folder-gdrive", "folder-onedrive", "folder-nextcloud", "folder-owncloud"]),
    "folder-git": (GREEN, "git", ["folder-github", "folder-gitlab", "folder-vcs"]),
    "folder-development": (GREEN, "code", ["folder-code", "folder-projects", "folder-script", "folder-src"]),
    "folder-games": (MAGENTA, "gamepad", ["folder-game"]),
    "folder-books": (VIOLET, "book", ["folder-library"]),
    "folder-favorites": (GOLD, "star", ["folder-bookmark", "folder-important", "folder-starred", "bookmarks"]),
    "folder-recent": (CYAN, "clock", ["document-open-recent:places", "folder-history"]),
    "folder-root": (RED, "hash", ["folder-red", "folder-system"]),
    "folder-locked": (RED, "lock", ["folder-encrypted", "folder-private", "folder-vault", "plasmavault"]),
    "folder-temp": (GOLD, "pulse", ["folder-tmp"]),
    "folder-backup": (GREEN, "updown", ["folder-sync"]),
    "folder-apps": (CYAN, "grid", ["folder-applications"]),
    "folder-android": (GREEN, "android", []),
    "folder-database": (GOLD, "database", ["folder-db"]),
    "folder-vm": (BLUE, "cube", ["folder-virtualbox"]),
    "folder-security": (RED, "shield", ["folder-kali", "folder-parrot"]),
    "folder-wallpaper": (MAGENTA, "picture", ["folder-wallpapers"]),
}

# trash keeps the folder grammar
TRASH = {"user-trash": (RED, "trash", ["trashcan_empty", "user-trash-empty"]),
         "user-trash-full": (RED, "trash-full", ["trashcan_full"])}

# mimetypes: name -> (accent, label, emblem)
CODE, TEXT, IMG, AUD, VID, ARC, DOC, EXE, FONT, MISC = CYAN, ICE, MAGENTA, VIOLET, "#ff5fd9", GOLD, RED, GREEN, ICE, "#8aa6c8"
MIME = {
    "text-x-generic": (TEXT, "TXT", None), "text-plain": (TEXT, "TXT", None), "text-markdown": (TEXT, "MD", None),
    "text-x-log": (TEXT, "LOG", None), "text-csv": (TEXT, "CSV", None), "text-x-readme": (TEXT, "READ", None),
    "text-x-python": (CODE, "PY", None), "text-x-python3": (CODE, "PY", None), "application-x-ipynb+json": (CODE, "NB", None),
    "application-x-shellscript": (EXE, "SH", None), "text-x-script": (EXE, "SH", None),
    "text-x-csrc": (CODE, "C", None), "text-x-c++src": (CODE, "C++", None), "text-x-chdr": (CODE, "H", None), "text-x-c++hdr": (CODE, "HPP", None),
    "text-x-java": (CODE, "JAVA", None), "application-x-java-archive": (ARC, "JAR", None),
    "application-javascript": (GOLD, "JS", None), "text-javascript": (GOLD, "JS", None), "application-x-javascript": (GOLD, "JS", None),
    "text-x-typescript": (BLUE, "TS", None), "application-typescript": (BLUE, "TS", None),
    "application-json": (GOLD, "{ }", None), "text-html": (MAGENTA, "HTML", None), "text-css": (BLUE, "CSS", None),
    "application-xml": (CODE, "XML", None), "text-xml": (CODE, "XML", None), "application-x-yaml": (CODE, "YML", None),
    "text-x-go": (CYAN, "GO", None), "text-rust": (RED, "RS", None), "text-x-rust": (RED, "RS", None),
    "application-x-php": (VIOLET, "PHP", None), "text-x-sql": (GOLD, "SQL", None), "application-sql": (GOLD, "SQL", None),
    "text-x-makefile": (EXE, "MAKE", None), "text-x-cmake": (EXE, "CMK", None), "text-x-dart": (BLUE, "DART", None),
    "text-x-patch": (GREEN, "DIFF", None), "text-x-kotlin": (VIOLET, "KT", None), "text-x-ruby": (RED, "RB", None),
    "image-x-generic": (IMG, None, "picture"), "image-png": (IMG, "PNG", "picture"), "image-jpeg": (IMG, "JPG", "picture"),
    "image-gif": (IMG, "GIF", "picture"), "image-svg+xml": (IMG, "SVG", "pen"), "image-webp": (IMG, "WEBP", "picture"),
    "image-x-xcf": (IMG, "XCF", "brush"), "image-vnd.adobe.photoshop": (IMG, "PSD", "brush"),
    "audio-x-generic": (AUD, None, "music"), "audio-mpeg": (AUD, "MP3", "music"), "audio-x-wav": (AUD, "WAV", "music"),
    "audio-flac": (AUD, "FLAC", "music"), "audio-ogg": (AUD, "OGG", "music"), "audio-x-vorbis+ogg": (AUD, "OGG", "music"),
    "video-x-generic": (VID, None, "film"), "video-mp4": (VID, "MP4", "play"), "video-x-matroska": (VID, "MKV", "play"),
    "video-webm": (VID, "WEBM", "play"), "video-x-msvideo": (VID, "AVI", "play"), "video-quicktime": (VID, "MOV", "play"),
    "application-pdf": (DOC, "PDF", None), "x-office-document": (VIOLET, "DOC", None), "application-msword": (VIOLET, "DOC", None),
    "application-vnd.openxmlformats-officedocument.wordprocessingml.document": (VIOLET, "DOCX", None),
    "application-vnd.oasis.opendocument.text": (VIOLET, "ODT", None),
    "x-office-spreadsheet": (GREEN, "XLS", None), "application-vnd.openxmlformats-officedocument.spreadsheetml.sheet": (GREEN, "XLSX", None),
    "application-vnd.oasis.opendocument.spreadsheet": (GREEN, "ODS", None),
    "x-office-presentation": (GOLD, "PPT", None), "application-vnd.openxmlformats-officedocument.presentationml.presentation": (GOLD, "PPTX", None),
    "application-vnd.oasis.opendocument.presentation": (GOLD, "ODP", None),
    "package-x-generic": (ARC, None, "box"), "application-zip": (ARC, "ZIP", None), "application-x-zip": (ARC, "ZIP", None),
    "application-x-tar": (ARC, "TAR", None), "application-x-compressed-tar": (ARC, "TGZ", None), "application-gzip": (ARC, "GZ", None),
    "application-x-xz": (ARC, "XZ", None), "application-x-xz-compressed-tar": (ARC, "TXZ", None), "application-x-7z-compressed": (ARC, "7Z", None),
    "application-x-rar": (ARC, "RAR", None), "application-vnd.rar": (ARC, "RAR", None), "application-x-bzip": (ARC, "BZ2", None),
    "application-vnd.debian.binary-package": (RED, "DEB", None), "application-x-deb": (RED, "DEB", None),
    "application-vnd.android.package-archive": (GREEN, "APK", None), "application-x-rpm": (RED, "RPM", None),
    "application-x-iso9660-image": (BLUE, "ISO", "disc"), "application-x-cd-image": (BLUE, "ISO", "disc"),
    "application-x-appimage": (EXE, "APP", None), "application-x-executable": (EXE, "BIN", None), "application-x-sharedlib": (EXE, "SO", None),
    "application-x-ms-dos-executable": (EXE, "EXE", None), "application-x-msi": (EXE, "MSI", None),
    "application-x-desktop": (CYAN, "LNK", None), "application-x-sqlite3": (GOLD, "DB", "database"), "application-vnd.sqlite3": (GOLD, "DB", "database"),
    "font-x-generic": (FONT, "Aa", None), "application-x-font-ttf": (FONT, "TTF", None), "font-ttf": (FONT, "TTF", None), "font-otf": (FONT, "OTF", None),
    "application-pgp-keys": (RED, "PGP", "key"), "application-x-pem-key": (RED, "KEY", "key"), "application-pkcs12": (RED, "P12", "key"),
    "application-x-bittorrent": (CYAN, "TOR", None), "text-vcard": (VIOLET, "VCF", None), "text-x-vcard": (VIOLET, "VCF", None),
    "text-calendar": (VIOLET, "ICS", "calendar"), "message-rfc822": (BLUE, "EML", "mail"), "application-x-trash": (RED, None, "trash"),
    "unknown": (MISC, "???", None), "application-octet-stream": (MISC, "BIN", None), "text-x-hex": (MISC, "HEX", None),
    "application-x-wireshark-capture": (BLUE, "PCAP", None), "application-vnd.tcpdump.pcap": (BLUE, "PCAP", None),
    "application-x-virtualbox-vdi": (BLUE, "VDI", "cube"), "application-x-qemu-disk": (BLUE, "QCOW", "cube"),
    "text-x-dockerfile": (BLUE, "DOCK", None), "application-toml": (CODE, "TOML", None), "text-x-lua": (BLUE, "LUA", None),
}

DEVICES = {
    "drive-harddisk": ("hdd", CYAN), "drive-harddisk-solidstate": ("ssd", MAGENTA), "drive-harddisk-system": ("ssd", MAGENTA),
    "drive-removable-media": ("usb", GREEN), "drive-removable-media-usb": ("usb", GREEN), "drive-removable-media-usb-pendrive": ("usb", GREEN),
    "drive-optical": ("optical", VIOLET), "drive-virtual": ("virtual", BLUE), "drive-harddisk-usb": ("usb", GREEN),
}
DEVICE_CHIPS = {
    "computer": ("monitor", CYAN), "computer-laptop": ("monitor", CYAN), "video-display": ("monitor", CYAN), "monitor": ("monitor", CYAN),
    "smartphone": ("phone", VIOLET), "phone": ("phone", VIOLET), "input-keyboard": ("keyboard", CYAN), "input-mouse": ("mouse", CYAN),
    "input-touchpad": ("touchpad", CYAN), "input-gaming": ("gamepad", MAGENTA), "audio-headphones": ("headphones", MAGENTA),
    "audio-speakers": ("speaker", MAGENTA), "audio-card": ("speaker", MAGENTA), "camera-web": ("webcam", VIOLET), "camera-photo": ("camera", VIOLET),
    "printer": ("printer", ICE), "network-wired": ("globe", BLUE), "network-wireless": ("wifi", BLUE), "battery": ("battery", GREEN),
    "media-flash": ("sd", GREEN), "media-flash-sd-mmc": ("sd", GREEN), "media-optical": ("disc", VIOLET), "network-server": ("server", BLUE),
    "bluetooth": ("bluetooth", BLUE), "media-removable": ("usb", GREEN), "scanner": ("printer", ICE),
}

# apps: icon name -> (accent, emblem or ("label", text))
APPS = {
    # system / files
    "system-file-manager": (CYAN, "home"), "org.kde.dolphin": (CYAN, "home"),
    "utilities-terminal": (GREEN, "terminal"), "org.kde.konsole": (GREEN, "terminal"), "xterm": (GREEN, "terminal"), "zutty": (GREEN, "terminal"),
    "utilities-root-terminal": (RED, "terminal"),
    "systemsettings": (CYAN, "gear"), "preferences-system": (CYAN, "gear"), "preferences-desktop": (CYAN, "gear"),
    "utilities-system-monitor": (GREEN, "pulse"), "org.kde.plasma-systemmonitor": (GREEN, "pulse"), "htop": (GREEN, "pulse"), "ksysguard": (GREEN, "pulse"),
    "plasma-discover": (VIOLET, "bag"), "org.kde.discover": (VIOLET, "bag"), "synaptic": (VIOLET, "box"),
    "spectacle": (MAGENTA, "crosshair"), "org.kde.spectacle": (MAGENTA, "crosshair"),
    "ark": (GOLD, "box"), "org.kde.ark": (GOLD, "box"), "partitionmanager": (CYAN, "database"),
    "kwalletmanager": (RED, "key"), "dialog-password": (RED, "key"), "org.gnome.seahorse.Application": (RED, "key"),
    "kfind": (CYAN, "search"), "plasma-search": (CYAN, "search"), "krunner": (CYAN, "search"),
    "klipper": (VIOLET, "docs"), "kmenuedit": (CYAN, "grid"), "kvantum": (VIOLET, "palette"), "kfontview": (ICE, "font"),
    "bleachbit": (GOLD, "broom"), "sweeper": (GOLD, "broom"), "hwinfo": (CYAN, "info"), "org.rnd2.cpupower_gui": (GREEN, "power"),
    "system-run": (GREEN, "play"), "system-log-out": (RED, "logout"), "kde": (CYAN, "sparkle"), "plasma": (CYAN, "sparkle"),
    "preferences-system-users": (CYAN, "users"), "preferences-system-time": (CYAN, "clock"), "preferences-desktop-locale": (CYAN, "globe"),
    "preferences-system-power-management": (GREEN, "battery"), "preferences-system-bluetooth": (BLUE, "bluetooth"),
    "preferences-desktop-font": (ICE, "font"), "preferences-desktop-font-installer": (ICE, "font"), "preferences-desktop-color": (MAGENTA, "palette"),
    "preferences-desktop-theme": (MAGENTA, "brush"), "preferences-desktop-theme-global": (MAGENTA, "brush"), "preferences-desktop-plasma-theme": (MAGENTA, "brush"),
    "preferences-desktop-theme-applications": (MAGENTA, "brush"), "preferences-desktop-theme-windowdecorations": (MAGENTA, "window"),
    "preferences-desktop-wallpaper": (MAGENTA, "picture"), "preferences-desktop-icons": (MAGENTA, "grid"), "preferences-desktop-cursors": (MAGENTA, "mouse"),
    "preferences-desktop-effects": (VIOLET, "sparkle"), "preferences-desktop-display": (CYAN, "monitor"), "preferences-desktop-display-randr": (CYAN, "monitor"),
    "preferences-desktop-display-color": (CYAN, "palette"), "preferences-desktop-keyboard": (CYAN, "keyboard"), "preferences-desktop-keyboard-shortcut": (CYAN, "keyboard"),
    "preferences-desktop-mouse": (CYAN, "mouse"), "preferences-desktop-touchpad": (CYAN, "touchpad"), "preferences-desktop-sound": (MAGENTA, "speaker"),
    "preferences-desktop-notification-bell": (VIOLET, "bell"), "preferences-desktop-accessibility": (CYAN, "access"),
    "preferences-desktop-virtual": (CYAN, "desktops"), "preferences-desktop-activities": (CYAN, "desktops"), "preferences-desktop-gaming": (MAGENTA, "gamepad"),
    "preferences-desktop-user-password": (RED, "key"), "preferences-desktop-filetype-association": (CYAN, "docs"),
    "preferences-desktop-default-applications": (CYAN, "grid"), "preferences-desktop-baloo": (CYAN, "search"), "preferences-desktop-tablet": (CYAN, "pen"),
    "preferences-desktop-touchscreen": (CYAN, "touchpad"), "preferences-desktop-thunderbolt": (GOLD, "power"), "preferences-desktop-feedback": (VIOLET, "chat"),
    "preferences-desktop-emoticons": (GOLD, "star"), "preferences-system-windows": (CYAN, "window"), "preferences-system-windows-actions": (CYAN, "window"),
    "preferences-system-tabbox": (CYAN, "desktops"), "preferences-system-splash": (MAGENTA, "sparkle"), "preferences-system-session-services": (CYAN, "server"),
    "preferences-system-network": (BLUE, "globe"), "preferences-system-network-connection": (BLUE, "wifi"), "preferences-system-network-proxy": (BLUE, "shield"),
    "preferences-system-login": (RED, "lock"), "preferences-security-firewall": (RED, "fire"), "preferences-smart-status": (GREEN, "database"),
    "preferences-web-browser-shortcuts": (BLUE, "orbit"), "preferences-desktop-keyboard-layout": (CYAN, "keyboard"),
    # internet
    "google-chrome": (BLUE, "orbit"), "firefox": (MAGENTA, "orbit"), "firefox-esr": (MAGENTA, "orbit"), "torbrowser": (VIOLET, "tor"),
    "org.onionshare.OnionShare": (VIOLET, "tor"), "anonsurf": (VIOLET, "eye"), "network-vpn": (BLUE, "vpn"), "qbittorrent": (CYAN, "updown"),
    "kmail": (BLUE, "mail"), "org.kde.kmail2": (BLUE, "mail"), "thunderbird": (BLUE, "mail"), "kaddressbook": (VIOLET, "users"),
    "org.remmina.Remmina": (BLUE, "vnc"), "tigervnc": (BLUE, "vnc"), "knetattach": (BLUE, "globe"), "network-server": (BLUE, "server"),
    "map-globe": (BLUE, "map"), "im-google": (BLUE, "chat"), "scrcpy": (GREEN, "phone"), "preferences-system-network-sharing": (BLUE, "share"),
    # dev
    "vscode": (BLUE, "code"), "code": (BLUE, "code"), "com.visualstudio.code": (BLUE, "code"), "co.anysphere.cursor": (ICE, "code"),
    "kate": (VIOLET, "pen"), "org.kde.kate": (VIOLET, "pen"), "kwrite": (CYAN, "pen"), "org.kde.kwrite": (CYAN, "pen"), "nvim": (GREEN, "code"),
    "mysql": (GOLD, "database"), "parrot_postgresql": (BLUE, "database"), "tools-report-bug": (RED, "bug"), "tools-check-spelling": (CYAN, "spell"),
    "parrot_apktool": (GREEN, "android"),
    # media / graphics / office
    "vlc": (GOLD, "play"), "mpv": (VIOLET, "play"), "juk": (MAGENTA, "music"), "org.kde.elisa": (MAGENTA, "music"),
    "gwenview": (MAGENTA, "picture"), "org.kde.gwenview": (MAGENTA, "picture"), "okular": (RED, "docs"), "org.kde.okular": (RED, "docs"),
    "org.gnome.Cheese": (VIOLET, "webcam"), "libreoffice-writer": (BLUE, "docs"), "libreoffice-startcenter": (GREEN, "grid"),
    "libreoffice-math": (VIOLET, "ruler"), "org.gnome.Yelp": (CYAN, "info"), "ktip": (GOLD, "info"), "xboard": (ICE, "gamepad"),
    "onboard": (CYAN, "keyboard"), "input-keyboard-virtual": (CYAN, "keyboard"), "printer": (ICE, "printer"),
    "zuluCrypt": (RED, "lock"), "zuluMount": (RED, "database"), "sirikali": (RED, "lock"), "security-medium": (RED, "shield"),
    "redshift-status-on": (GOLD, "sparkle"), "xorg": (CYAN, "window"), "xwaylandvideobridge": (CYAN, "window"), "plasmashell": (CYAN, "sparkle"),
    "kde-frameworks": (CYAN, "cube"), "plasma-browser-integration": (BLUE, "orbit"), "text-directory": (CYAN, "docs"),
    "window-new": (CYAN, "window"), "tab-new": (CYAN, "window"), "document-new": (ICE, "docs"),
    "wireshark": (BLUE, "pulse"), "org.wireshark.Wireshark": (BLUE, "pulse"), "burpsuite": (GOLD, "bug"), "metasploit-framework": (RED, "shield"),
    "kali-menu": (RED, "shield"), "parrot-menu": (CYAN, "shield"),
}


# well-known apps keep a hint of their brand: their colours become the outer ring segments
BRANDS = {
    "google-chrome": ["#ea4335", "#fbbc05", "#34a853", "#4285f4"],
    "chromium": ["#4285f4", "#34a853", "#fbbc05"],
    "firefox": ["#ff7139", "#e31587", "#9059ff"], "firefox-esr": ["#ff7139", "#e31587", "#9059ff"],
    "torbrowser": ["#7e4798", "#b38bd1"], "org.onionshare.OnionShare": ["#7e4798", "#b38bd1"],
    "vscode": ["#0078d4", "#23a9f2"], "code": ["#0078d4", "#23a9f2"], "com.visualstudio.code": ["#0078d4", "#23a9f2"],
    "co.anysphere.cursor": ["#f0f0f0", "#6f6f6f"],
    "vlc": ["#ff8800", "#ffffff"], "mpv": ["#691f69", "#c46ad2"],
    "qbittorrent": ["#2f67ba", "#72a6ea"], "thunderbird": ["#0a84ff", "#ff7139"],
    "libreoffice-writer": ["#2a6ed4"], "libreoffice-startcenter": ["#18a303", "#7fd16b"], "libreoffice-math": ["#7d3a96"],
    "wireshark": ["#1679a7", "#79c6ea"], "org.wireshark.Wireshark": ["#1679a7", "#79c6ea"],
    "burpsuite": ["#ff6633", "#ffa078"], "metasploit-framework": ["#2596cd", "#ffffff"],
    "org.remmina.Remmina": ["#36a3ed", "#9fd4fa"], "nvim": ["#57a143", "#0f7bc2"],
    "mysql": ["#00758f", "#f29111"], "parrot_postgresql": ["#336791", "#a9c7e6"],
    # KDE's own apps: KDE blue as the hint
    "org.kde.dolphin": ["#1d99f3", "#00e5ff"], "system-file-manager": ["#1d99f3", "#00e5ff"], "systemsettings": ["#1d99f3"],
    "kwrite": ["#1d99f3", "#00e5ff"], "kate": ["#1d99f3", "#7a5cff"], "okular": ["#e95420", "#1d99f3"],
    "gwenview": ["#1d99f3", "#ff2bd6"], "spectacle": ["#da4453", "#1d99f3"], "plasma-discover": ["#1d99f3", "#7a5cff"],
}
BRAND_KEYWORDS = {
    "steam": ["#1b2838", "#66c0f4"], "gimp": ["#5c5543", "#f1a23c"], "blender": ["#ea7600", "#265787"],
    "onlyoffice": ["#ff6f3d", "#55c1f1"], "discord": ["#5865f2"], "spotify": ["#1db954"], "telegram": ["#27a7e7"],
    "obs": ["#302e31", "#d8d8d8"], "krita": ["#3babff", "#ff3c8d"], "inkscape": ["#000000", "#ffffff"],
    "geany": ["#9b6dce", "#f2c94c"], "android-studio": ["#3ddc84", "#4285f4"], "virtualbox": ["#183a61", "#55a4dd"],
}


def brand_for(icon):
    if icon in BRANDS:
        return BRANDS[icon]
    low = icon.lower()
    return next((v for k, v in BRAND_KEYWORDS.items() if k in low), None)


def auto_mime():
    """Every mimetype icon name the fallback themes know, labelled from the real file extension."""
    exts = {}
    try:
        for line in open("/usr/share/mime/globs2"):
            if line.startswith("#"):
                continue
            _, mime, pat = line.strip().split(":", 2)
            if pat.startswith("*.") and "*" not in pat[2:] and mime not in exts:
                exts[mime] = pat[2:]
    except OSError:
        pass
    names = set()
    for d in ("~/.local/share/icons/candy-icons/mimetypes/scalable", "/usr/share/icons/breeze-dark/mimetypes/64",
              "/usr/share/icons/breeze/mimetypes/64", "/usr/share/icons/hicolor/scalable/mimetypes"):
        d = os.path.expanduser(d)
        if os.path.isdir(d):
            names.update(f.rsplit(".", 1)[0] for f in os.listdir(d) if f.endswith((".svg", ".png")))
    for mime in exts:  # also every mimetype the system can identify
        names.add(mime.replace("/", "-"))
    top_colors = {"text": TEXT, "image": IMG, "audio": AUD, "video": VID, "font": FONT, "model": BLUE,
                  "inode": CYAN, "message": BLUE, "x-office": VIOLET, "multipart": MISC}
    top_emblem = {"image": "picture", "audio": "music", "video": "play", "font": None, "model": "cube"}
    out = {}
    for name in sorted(names):
        if name in MIME or name.endswith("-symbolic"):
            continue
        top, _, sub = name.partition("-")
        mime = f"{top}/{sub}"
        ext = exts.get(mime)
        if top == "application":
            color = ARC if any(k in sub for k in ("zip", "tar", "compress", "archive", "rar", "7z", "bzip", "lz", "zstd", "cpio")) \
                else EXE if any(k in sub for k in ("executable", "script", "sharedlib", "object", "elf", "appimage")) \
                else DOC if any(k in sub for k in ("pdf", "postscript", "epub", "djvu")) \
                else VIOLET if any(k in sub for k in ("document", "word", "opendocument", "office", "rtf")) \
                else CODE
        else:
            color = top_colors.get(top, MISC)
        label = (ext or sub.replace("x-", "").split(".")[-1].split("+")[0]).upper()
        label = "".join(ch for ch in label if ch.isalnum())[:4] or "FILE"
        out[name] = (color, label, top_emblem.get(top))
    return out


def desktop_apps():
    """Installed launchers whose icon is a theme name (not a file path)."""
    cats = [("Security", RED), ("Development", GREEN), ("IDE", GREEN), ("WebBrowser", BLUE), ("Network", BLUE),
            ("AudioVideo", MAGENTA), ("Audio", MAGENTA), ("Video", MAGENTA), ("Graphics", MAGENTA), ("Game", MAGENTA),
            ("Office", VIOLET), ("Education", VIOLET), ("Settings", CYAN), ("System", CYAN), ("Utility", GOLD)]
    # names that are standard non-app icons (actions, places, devices, status...) must keep their meaning,
    # even when a launcher borrows them
    reserved = set()
    for ctxdir in os.listdir("/usr/share/icons/breeze-dark"):
        if ctxdir in ("apps",) or not os.path.isdir(f"/usr/share/icons/breeze-dark/{ctxdir}"):
            continue
        for root, _, fs in os.walk(f"/usr/share/icons/breeze-dark/{ctxdir}"):
            reserved.update(f.rsplit(".", 1)[0] for f in fs)
    for ctxdir in ("places", "mimetypes", "devices"):
        p = os.path.join(OUT, "scalable", ctxdir)
        if os.path.isdir(p):
            reserved.update(f.rsplit(".", 1)[0] for f in os.listdir(p))
    found = {}
    for d in ("/usr/share/applications", "~/.local/share/applications", "/var/lib/snapd/desktop/applications",
              "/var/lib/flatpak/exports/share/applications", "~/.local/share/flatpak/exports/share/applications"):
        d = os.path.expanduser(d)
        if not os.path.isdir(d):
            continue
        for root, _, fs in os.walk(d):
            for f in fs:
                if not f.endswith(".desktop"):
                    continue
                entry, in_main = {}, False
                try:
                    for line in open(os.path.join(root, f), errors="ignore"):
                        line = line.strip()
                        if line.startswith("["):
                            in_main = line == "[Desktop Entry]"
                        elif in_main and "=" in line:
                            k, v = line.split("=", 1)
                            entry.setdefault(k, v)
                except OSError:
                    continue
                icon, name = entry.get("Icon", ""), entry.get("Name", "")
                if not icon or "/" in icon or icon in APPS or icon in found or not name \
                        or icon in reserved or icon.endswith("-symbolic") or icon.endswith(".xpm"):
                    continue
                c = entry.get("Categories", "")
                color = next((col for key, col in cats if key in c.split(";")), CYAN)
                words = [w for w in name.replace("-", " ").replace("_", " ").split() if w[:1].isalnum()]
                mono = (words[0][0] + words[1][0]) if len(words) > 1 else name[:2]
                found[icon] = (color, mono.upper())
    return found


def logo_group():
    """blackarc logo (flat facets) scaled into a 64 box; QtSvg-safe (no filter)."""
    src = os.path.expanduser("~/.local/share/neoncore/logo/blackarc-flat.svg")
    txt = open(src).read()
    inner = txt[txt.index("<defs>"):txt.rindex("</svg>")]
    return inner, "40 300 944 524"


def main():
    if os.path.exists(OUT):
        import shutil
        shutil.rmtree(OUT)
    n = 0
    for name, (accent, emblem, aliases) in PLACES.items():
        write("places", name, folder(accent, emblem, open_=(name == "folder-open")))
        n += 1
        for a in aliases:
            ctx, _, target_ctx = a.partition(":")
            if target_ctx:
                # alias living in another context: write a real file (symlinks across dirs are fragile)
                write(target_ctx, ctx, folder(accent, emblem))
            else:
                alias("places", a, name)
    for name, (accent, emblem, aliases) in TRASH.items():
        write("places", name, folder(accent, emblem, edge=RED))
        for a in aliases:
            alias("places", a, name)
    for name, (accent, label, emblem) in MIME.items():
        write("mimetypes", name, file(accent, label, emblem))
        n += 1
    # inode-* are folders/links/devices, not files
    for name in ("inode-directory", "inode-mount-point", "inode-symlink"):
        write("mimetypes", name, folder(CYAN))
    for name, (accent, label, emblem) in auto_mime().items():
        if name.startswith("inode-") or os.path.exists(os.path.join(OUT, "scalable", "mimetypes", name + ".svg")):
            continue
        write("mimetypes", name, file(accent, label, emblem))
    for icon, (accent, mono) in desktop_apps().items():
        write("apps", icon, chip(accent, label=mono, emblem_color=ICE, brand=brand_for(icon)))
    for name, (kind, accent) in DEVICES.items():
        write("devices", name, drive(accent, kind))
    for name, (emblem, accent) in DEVICE_CHIPS.items():
        write("devices", name, facet(accent, emblem, name=name))
    # toolbar/menu action and status names keep their stock (fallback) icons until we design those sets
    actionish = set()
    for ctxdir in ("actions", "status", "emblems"):
        for root, _, fs in os.walk(f"/usr/share/icons/breeze-dark/{ctxdir}"):
            actionish.update(f.rsplit(".", 1)[0] for f in fs)
    for name, (accent, emblem) in APPS.items():
        if name in actionish:
            continue
        write("apps", name, chip(accent, emblem, emblem_color=ICE, brand=brand_for(name), name=name))
    # start-here: the blackarc logo, borderless
    inner, vb = logo_group()
    for name in ("start-here", "start-here-kde", "start-here-kde-plasma", "distributor-logo", "kde-start-here"):
        write("places", name, f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="64" height="64">{inner}</svg>\n')

    with open(os.path.join(OUT, "index.theme"), "w") as f:
        f.write("""[Icon Theme]
Name=NeonCore
Comment=NeonCore chamfered neon icons; falls back to candy-icons
Inherits=candy-icons,breeze-dark,hicolor
Example=folder
DisplayDepth=32
FollowsColorScheme=true
Directories=scalable/places,scalable/mimetypes,scalable/devices,scalable/apps,scalable/actions,scalable/status

[scalable/places]
Size=64
MinSize=8
MaxSize=512
Context=Places
Type=Scalable

[scalable/mimetypes]
Size=64
MinSize=8
MaxSize=512
Context=MimeTypes
Type=Scalable

[scalable/devices]
Size=64
MinSize=8
MaxSize=512
Context=Devices
Type=Scalable

[scalable/apps]
Size=64
MinSize=8
MaxSize=512
Context=Applications
Type=Scalable

[scalable/actions]
Size=24
MinSize=8
MaxSize=256
Context=Actions
Type=Scalable

[scalable/status]
Size=24
MinSize=8
MaxSize=256
Context=Status
Type=Scalable
""")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import neonactions
    made, total = neonactions.build(OUT)
    import neondetail
    print("detailed app art:", neondetail.build(write, svg, _tube_defs), "icon names")
    print("toolbar/tray:", made, "of", total, "breeze action/status names")
    counts = {c: len(os.listdir(os.path.join(OUT, "scalable", c))) for c in os.listdir(os.path.join(OUT, "scalable"))}
    print(counts)


main()

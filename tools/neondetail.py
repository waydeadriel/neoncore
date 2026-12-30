"""Detailed neon artwork for the most-used apps (overrides the simple glyph icons).

Same neon-tube language as the other free-standing app icons, but each icon is a small
illustration on the 64 grid: tinted glass panels for depth, gradient tubes, solid lit
details and white-hot dots.

Part kinds:
  ("glass", d)                 translucent gradient fill (no stroke)
  ("tube", d)                  neon tube in the icon's gradient
  ("ring", cx, cy, r)          circular tube in the gradient
  ("acc", d, color)            neon tube in a fixed colour
  ("accring", cx, cy, r, color)
  ("lit", d, color)            solid glowing fill
  ("dot", cx, cy, r)           white-hot dot
"""
import math
import re
import zlib


BLACKOUT = "#05070f"  # sign makers' black paint, where one tube passes another
ELECTRODE = "#1b2233"

# Real-sign details (researched): stacked wide/medium/tight glows, dark electrode caps where a tube
# ends, black-out gaps where tubes cross, a faint acrylic backer on standoffs, and on a few icons
# one unlit (dead) accent segment.
BACKER = ('<rect x="3.5" y="3.5" width="57" height="57" rx="4" fill="#ffffff" fill-opacity="0.035" '
          'stroke="#d6f6ff" stroke-opacity="0.16" stroke-width="0.6"/>'
          + "".join(f'<circle cx="{x}" cy="{y}" r="1.9" fill="{ELECTRODE}" stroke="#d6f6ff" stroke-opacity="0.45" stroke-width="0.5"/>'
                    f'<circle cx="{x}" cy="{y}" r="0.6" fill="#d6f6ff" fill-opacity="0.6"/>'
                    for x, y in ((7.5, 7.5), (56.5, 7.5), (7.5, 56.5), (56.5, 56.5))))


def _halo(tag, attrs, color, w):
    """Glow stages under the tube: wide feathered, medium, tight hot halo."""
    return [f'<{tag} {attrs} fill="none" stroke="{color}" stroke-width="{w * k:g}" stroke-opacity="{op}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
            for k, op in ((3.2, 0.09), (1.9, 0.2), (1.3, 0.45))]


def _tube(tag, attrs, paint, w):
    """Blackout gap, then the tube and its white-hot core."""
    return [f'<{tag} {attrs} fill="none" stroke="{BLACKOUT}" stroke-width="{w + 2.4:g}" stroke-opacity="0.9" stroke-linecap="round" stroke-linejoin="round"/>',
            f'<{tag} {attrs} fill="none" stroke="{paint}" stroke-width="{w:g}" stroke-linecap="round" stroke-linejoin="round"/>',
            f'<{tag} {attrs} fill="none" stroke="#ffffff" stroke-width="{w * 0.3:g}" stroke-opacity="0.75" stroke-linecap="round" stroke-linejoin="round"/>']


def _dead(tag, attrs, color, w):
    """An unlit tube: dark glass with only a trace of its colour."""
    return [f'<{tag} {attrs} fill="none" stroke="{BLACKOUT}" stroke-width="{w + 2.4:g}" stroke-opacity="0.9" stroke-linecap="round" stroke-linejoin="round"/>',
            f'<{tag} {attrs} fill="none" stroke="#2a3346" stroke-width="{w:g}" stroke-linecap="round" stroke-linejoin="round"/>',
            f'<{tag} {attrs} fill="none" stroke="{color}" stroke-width="{w * 0.35:g}" stroke-opacity="0.25" stroke-linecap="round"/>']


def _open_ends(d):
    """Endpoints of every open subpath in absolute M/L/H/V/C/A/Z path data."""
    toks = re.findall(r"[MLHVCAZ]|-?\d*\.?\d+", d)
    ends, cmd, i = [], None, 0
    x = y = sx = sy = 0.0
    closed = True
    while i < len(toks):
        t = toks[i]
        if t in "MLHVCAZ":
            cmd = t
            i += 1
            if t == "Z":
                closed = True
                x, y = sx, sy
            continue
        if cmd == "M":
            if not closed:
                ends += [(sx, sy), (x, y)]
            x, y = float(toks[i]), float(toks[i + 1]); i += 2
            sx, sy, closed, cmd = x, y, False, "L"
        elif cmd == "L":
            x, y = float(toks[i]), float(toks[i + 1]); i += 2
        elif cmd == "H":
            x = float(toks[i]); i += 1
        elif cmd == "V":
            y = float(toks[i]); i += 1
        elif cmd == "C":
            x, y = float(toks[i + 4]), float(toks[i + 5]); i += 6
        elif cmd == "A":
            x, y = float(toks[i + 5]), float(toks[i + 6]); i += 7
        else:
            i += 1
    if not closed:
        ends += [(sx, sy), (x, y)]
    return ends


def _electrodes(d, w):
    r = max(1.1, w * 0.62)
    return [f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{ELECTRODE}" stroke="#8a97ad" stroke-opacity="0.6" stroke-width="0.45"/>'
            for x, y in _open_ends(d)]


def _dead_index(parts, name):
    """On roughly one icon in eight, pick a thin secondary accent to show as an unlit tube."""
    if not name or zlib.crc32(name.encode()) % 8:
        return -1
    cands = [i for i, p in enumerate(parts) if p[0] == "acc" and len(p) > 3 and p[3] <= 1.8]
    return cands[zlib.crc32(name.encode()) % len(cands)] if cands else -1


def render(colors, parts, svg, tube_defs, extra="", name=None):
    colors, defs_ = tube_defs(colors)
    glass = "".join(f'<stop offset="{i / (len(colors) - 1):.3f}" stop-color="{c}"/>' for i, c in enumerate(colors))
    defs_ += (f'<defs><linearGradient id="glass" gradientUnits="userSpaceOnUse" x1="6" y1="6" x2="58" y2="58">{glass}'
              '</linearGradient></defs>')
    dead = _dead_index(parts, name)
    back, halos, front, caps = [BACKER], [], [], []
    for idx, p in enumerate(parts):
        k = p[0]
        if k == "glass":
            back.append(f'<path d="{p[1]}" fill="url(#glass)" fill-opacity="0.2"/>')
        elif k in ("tube", "acc"):
            attrs = f'd="{p[1]}"'
            w = (p[3] if len(p) > 3 else 2.6) if k == "acc" else 2.6
            col = p[2] if k == "acc" else colors[0]
            paint = p[2] if k == "acc" else "url(#tube64)"
            if idx == dead:
                front += _dead("path", attrs, col, w)
            else:
                halos += _halo("path", attrs, col, w)
                front += _tube("path", attrs, paint, w)
            caps += _electrodes(p[1], w)
        elif k in ("ring", "accring"):
            attrs = f'cx="{p[1]}" cy="{p[2]}" r="{p[3]}"'
            col = p[4] if k == "accring" else colors[0]
            halos += _halo("circle", attrs, col, 2.6)
            front += _tube("circle", attrs, p[4] if k == "accring" else "url(#tube64)", 2.6)
        elif k == "lit":
            front.append(f'<path d="{p[1]}" fill="{p[2]}" fill-opacity="0.25" stroke="{p[2]}" stroke-opacity="0.25" stroke-width="3"/>')
            front.append(f'<path d="{p[1]}" fill="{p[2]}"/>')
        elif k == "dot":
            front.append(f'<circle cx="{p[1]}" cy="{p[2]}" r="{p[3] * 2.4:g}" fill="#ffffff" fill-opacity="0.18"/>'
                         f'<circle cx="{p[1]}" cy="{p[2]}" r="{p[3]}" fill="#ffffff"/>')
    return svg(defs_ + "".join(back) + "".join(halos) + extra + "".join(front) + "".join(caps))


def gear_path(cx, cy, ro, ri, teeth, frac=0.42):
    pts = []
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        half = math.pi / teeth * frac
        for ang, r in ((a - half * 1.4, ri), (a - half, ro), (a + half, ro), (a + half * 1.4, ri)):
            pts.append(f"{cx + r * math.cos(ang):.2f} {cy + r * math.sin(ang):.2f}")
    return "M" + " L".join(pts) + " Z"


def arc(cx, cy, r, a0, a1):
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return f"M{x0:.2f} {y0:.2f} A{r} {r} 0 {large} 1 {x1:.2f} {y1:.2f}"


def pt(cx, cy, r, a):
    return f"{cx + r * math.cos(math.radians(a)):.2f} {cy + r * math.sin(math.radians(a)):.2f}"


GREEN, CYAN, MAGENTA, GOLD, RED, ICE = "#28ffaa", "#00e5ff", "#ff2bd6", "#ffd23f", "#ff406e", "#d6f6ff"

ART = {}

# Dolphin: a neon dolphin leaping over waves
ART["dolphin"] = (["#1d99f3", "#00e5ff"], [
    ("glass", "M8 35 C14 21 30 12 46 15 C51 16 55 19 57 23 C52 22 49 23 47 25 C40 24 30 28 22 35 L24 42 L18 37 L11 39 Z"),
    ("tube", "M8 35 C14 21 30 12 46 15 C51 16 55 19 57 23 C52 22 49 23 47 25 C40 24 30 28 22 35 L24 42 L18 37 L11 39 Z"),
    ("tube", "M31 17 L35 9 L39 16"),
    ("dot", 49, 19.5, 1.4),
    ("acc", "M5 50 C11 46 17 54 23 50 C29 46 35 54 41 50 C47 46 53 54 59 50", CYAN),
    ("acc", "M13 57 C18 54 23 60 28 57 C33 54 38 60 43 57", "#7a5cff", 2.0),
])

# Chrome: three brand segments, dividers, glowing core
_c = (32, 32)
ART["chrome"] = (["#4285f4", "#34a853"], [
    ("glass", f"M{pt(32, 32, 24, 0)} A24 24 0 1 1 {pt(32, 32, 24, 359.9)} Z"),
    ("acc", arc(32, 32, 24, 212, 328), "#ea4335", 3.0),
    ("acc", arc(32, 32, 24, 332, 448), "#fbbc05", 3.0),
    ("acc", arc(32, 32, 24, 92, 208), "#34a853", 3.0),
    ("acc", f"M{pt(32, 32, 9.5, -90)} L{pt(32, 32, 24, -30)}", ICE, 1.6),
    ("acc", f"M{pt(32, 32, 9.5, 30)} L{pt(32, 32, 24, 90)}", ICE, 1.6),
    ("acc", f"M{pt(32, 32, 9.5, 150)} L{pt(32, 32, 24, 210)}", ICE, 1.6),
    ("lit", f"M{pt(32, 32, 7.5, 0)} A7.5 7.5 0 1 1 {pt(32, 32, 7.5, 359.9)} Z", "#4285f4"),
    ("accring", 32, 32, 9.5, ICE),
    ("dot", 29.5, 29.5, 1.3),
])

# Konsole: terminal panel with title bar, prompt, cursor block and output lines
ART["konsole"] = (["#2ce38e", "#00e5ff"], [
    ("glass", "M6 10 H58 V54 H6 Z"),
    ("tube", "M6 10 H58 V54 H6 Z M6 18 H58"),
    ("dot", 11, 14, 1.2), ("dot", 16, 14, 1.2),
    ("acc", "M13 26 L21 32 L13 38", GREEN),
    ("lit", "M25 35 H34 V39 H25 Z", MAGENTA),
    ("acc", "M13 46 H30 M34 46 H44", CYAN, 1.6),
])

# System Settings: detailed gear, inner ring, slider marks
ART["settings"] = (["#1d99f3", "#00e5ff", "#7a5cff"], [
    ("glass", gear_path(32, 32, 26, 21, 10)),
    ("tube", gear_path(32, 32, 26, 21, 10)),
    ("ring", 32, 32, 11),
    ("acc", arc(32, 32, 16, 200, 340), MAGENTA, 1.6),
    ("acc", "M27 29 H37 M27 35 H37", ICE, 1.6),
    ("lit", "M31 26.5 H34 V31.5 H31 Z", MAGENTA),
    ("dot", 30, 35, 1.4),
])

# VS Code: the folded ribbon
ART["vscode"] = (["#23a9f2", "#0078d4"], [
    ("glass", "M44 7 L57 13 V51 L44 57 L19 34 L10 41 L6 38 V26 L10 23 L19 30 Z"),
    ("tube", "M44 7 L57 13 V51 L44 57 L19 34 L10 41 L6 38 V26 L10 23 L19 30 Z"),
    ("acc", "M44 7 V57 M44 21 L29 32 L44 43", ICE, 1.8),
    ("dot", 52, 15, 1.2),
])

# Cursor: an isometric cube with a pointer arrow
ART["cursor"] = (["#f0f0f0", "#8a8a8a"], [
    ("glass", "M32 6 L55 19 V45 L32 58 L9 45 V19 Z"),
    ("tube", "M32 6 L55 19 V45 L32 58 L9 45 V19 Z M9 19 L32 32 L55 19 M32 32 V58"),
    ("lit", "M34 22 L46 30 L40 31 L43 37 L41 38 L38 32 L34 36 Z", CYAN),
])

# Firefox: a flame-fox wrapped around a globe
ART["firefox"] = (["#ff7139", "#e31587", "#9059ff"], [
    ("glass", f"M{pt(32, 34, 17, 0)} A17 17 0 1 1 {pt(32, 34, 17, 359.9)} Z"),
    ("accring", 32, 34, 17, "#9059ff"),
    ("acc", "M15 34 H49 M32 17 C25 23 25 45 32 51 C39 45 39 23 32 17", "#b48cff", 1.4),
    ("tube", "M44 9 C56 17 60 33 53 45 C45 58 24 61 13 50 C6 43 5 33 9 25 C10 31 13 35 17 37 C15 29 19 20 27 16 C26 21 28 25 31 27 C33 20 38 14 44 9 Z"),
    ("lit", "M40 8 L44 3 L46 11 Z", "#ff7139"),
    ("dot", 25, 23, 1.2),
])

# GIMP: palette with paint wells and a brush
ART["gimp"] = (["#f1a23c", "#ffd23f"], [
    ("glass", "M30 8 C14 8 6 20 6 32 C6 46 17 56 29 56 C34 56 35 51 32 48 C29 45 31 41 36 41 H45 C53 41 58 36 58 28 C58 16 46 8 30 8 Z"),
    ("tube", "M30 8 C14 8 6 20 6 32 C6 46 17 56 29 56 C34 56 35 51 32 48 C29 45 31 41 36 41 H45 C53 41 58 36 58 28 C58 16 46 8 30 8 Z"),
    ("lit", f"M{pt(16, 30, 3.4, 0)} A3.4 3.4 0 1 1 {pt(16, 30, 3.4, 359.9)} Z", RED),
    ("lit", f"M{pt(22, 19, 3.4, 0)} A3.4 3.4 0 1 1 {pt(22, 19, 3.4, 359.9)} Z", GOLD),
    ("lit", f"M{pt(34, 16, 3.4, 0)} A3.4 3.4 0 1 1 {pt(34, 16, 3.4, 359.9)} Z", GREEN),
    ("lit", f"M{pt(46, 22, 3.4, 0)} A3.4 3.4 0 1 1 {pt(46, 22, 3.4, 359.9)} Z", CYAN),
    ("acc", "M60 46 L44 58", "#5c5543"), ("acc", "M41 58 L37 61 L39 57 Z", MAGENTA, 2.0),
])

# Blender: orbit rings, core, and the swept handle
ART["blender"] = (["#ea7600", "#f5a623"], [
    ("glass", f"M{pt(38, 35, 15, 0)} A15 15 0 1 1 {pt(38, 35, 15, 359.9)} Z"),
    ("ring", 38, 35, 15),
    ("tube", "M24 30 L6 30 L12 25 L26 24 M27 22 L14 13 L22 12 L33 20 M24 37 L10 43"),
    ("lit", f"M{pt(38, 35, 7, 0)} A7 7 0 1 1 {pt(38, 35, 7, 359.9)} Z", "#265787"),
    ("accring", 38, 35, 7, "#5fa8e8"),
    ("dot", 36, 33, 1.3),
])

# LibreOffice: page stack with the suite's three colour bars
ART["libreoffice"] = (["#18a303", "#7fd16b"], [
    ("glass", "M16 6 H40 L50 16 V56 H16 Z"),
    ("acc", "M11 12 V60 H43", ICE, 1.4),
    ("tube", "M16 6 H40 L50 16 V56 H16 Z M40 6 V16 H50"),
    ("acc", "M22 26 H44", "#2a6ed4", 3.0), ("acc", "M22 35 H44", "#18a303", 3.0), ("acc", "M22 44 H36", "#e8520f", 3.0),
])
ART["writer"] = (["#2a6ed4", "#5fa8e8"], [
    ("glass", "M14 6 H40 L50 16 V58 H14 Z"),
    ("tube", "M14 6 H40 L50 16 V58 H14 Z M40 6 V16 H50"),
    ("acc", "M20 26 H44 M20 33 H44 M20 40 H44 M20 47 H34", ICE, 1.6),
    ("lit", "M20 14 H33 V19 H20 Z", "#2a6ed4"),
])

# VLC: striped traffic cone on a base
ART["vlc"] = (["#ff8800", "#ffb347"], [
    ("glass", "M27 7 H37 L48 49 H16 Z"),
    ("tube", "M27 7 H37 L48 49 H16 Z"),
    ("acc", "M23 22 H41 M19 36 H45", "#ffffff", 3.4),
    ("glass", "M8 50 H56 L59 57 H5 Z"),
    ("tube", "M8 50 H56 L59 57 H5 Z"),
])

# KWrite: page with text and a crossing pen
ART["kwrite"] = (["#1d99f3", "#00e5ff"], [
    ("glass", "M10 8 H38 V56 H10 Z"),
    ("tube", "M10 8 H38 V56 H10 Z"),
    ("acc", "M16 18 H32 M16 25 H32 M16 32 H27 M16 39 H24", ICE, 1.6),
    ("acc", "M28 50 L30 41 L52 19 L58 25 L36 47 Z", MAGENTA, 2.2),
    ("acc", "M48 23 L54 29", ICE, 1.6),
    ("dot", 29, 49, 1.2),
])

# Spectacle: viewfinder corners around an aperture
_ap = "M" + " L".join(pt(32, 32, 12, 30 + 60 * i) for i in range(6)) + " Z"
ART["spectacle"] = (["#da4453", "#ff2bd6"], [
    ("tube", "M6 18 V6 H18 M46 6 H58 V18 M58 46 V58 H46 M18 58 H6 V46"),
    ("glass", _ap), ("tube", _ap),
    ("acc", " ".join(f"M{pt(32, 32, 12, 30 + 60 * i)} L{pt(32, 32, 5, 90 + 60 * i)}" for i in range(6)), ICE, 1.3),
    ("dot", 32, 32, 1.6),
    ("lit", "M50 11 L52 15 L56 16 L52 17 L50 21 L48 17 L44 16 L48 15 Z", GOLD),
])

# Okular: document under a lens with an eye
ART["okular"] = (["#e95420", "#ff9566"], [
    ("glass", "M8 6 H34 L42 14 V52 H8 Z"),
    ("acc", "M8 6 H34 L42 14 V52 H8 Z M14 16 H30 M14 23 H26", ICE, 1.5),
    ("glass", f"M{pt(38, 38, 14, 0)} A14 14 0 1 1 {pt(38, 38, 14, 359.9)} Z"),
    ("ring", 38, 38, 14),
    ("tube", "M48 48 L59 59"),
    ("acc", "M28 38 C32 32 44 32 48 38 C44 44 32 44 28 38 Z", ICE, 1.5),
    ("lit", f"M{pt(38, 38, 3, 0)} A3 3 0 1 1 {pt(38, 38, 3, 359.9)} Z", "#1d99f3"),
])

# Gwenview: stacked picture frames with mountains and sun
ART["gwenview"] = (["#1d99f3", "#ff2bd6"], [
    ("acc", "M14 8 H58 V42", ICE, 1.4),
    ("glass", "M6 16 H50 V56 H6 Z"),
    ("tube", "M6 16 H50 V56 H6 Z"),
    ("acc", "M6 48 L19 33 L30 45 L37 38 L50 50", MAGENTA, 2.4),
    ("lit", f"M{pt(38, 27, 4, 0)} A4 4 0 1 1 {pt(38, 27, 4, 359.9)} Z", GOLD),
])

# Arduino IDE: the infinity loop with minus and plus
ART["arduino"] = (["#00979d", "#62aeb2"], [
    ("glass", "M32 32 C24 20 6 20 6 32 C6 44 24 44 32 32 C40 20 58 20 58 32 C58 44 40 44 32 32 Z"),
    ("tube", "M32 32 C24 20 6 20 6 32 C6 44 24 44 32 32 C40 20 58 20 58 32 C58 44 40 44 32 32 Z"),
    ("acc", "M14 32 H23", ICE, 2.4), ("acc", "M41 32 H50 M45.5 27.5 V36.5", ICE, 2.4),
])

# Thonny: a bold T with a python coiled round its stem
ART["thonny"] = (["#ffd23f", "#3776ab"], [
    ("tube", "M12 12 H52 M32 12 V56"),
    ("acc", "M20 50 C20 40 44 44 44 34 C44 26 28 28 28 22", "#3776ab", 3.0),
    ("lit", f"M{pt(28, 21, 3, 0)} A3 3 0 1 1 {pt(28, 21, 3, 359.9)} Z", GOLD),
    ("dot", 27.5, 20.5, 0.9),
])

# icon names -> artwork
NAMES = {
    "org.kde.dolphin": "dolphin", "system-file-manager": "dolphin", "dolphin": "dolphin",
    "google-chrome": "chrome", "chromium": "chrome",
    "utilities-terminal": "konsole", "org.kde.konsole": "konsole", "konsole": "konsole",
    "systemsettings": "settings", "preferences-system": "settings", "preferences-desktop": "settings",
    "vscode": "vscode", "code": "vscode", "com.visualstudio.code": "vscode",
    "co.anysphere.cursor": "cursor", "cursor": "cursor",
    "firefox": "firefox", "firefox-esr": "firefox",
    "gimp": "gimp", "org.gimp.GIMP": "gimp",
    "blender": "blender", "org.blender.Blender": "blender",
    "libreoffice-startcenter": "libreoffice", "libreoffice-main": "libreoffice", "libreoffice-writer": "writer",
    "vlc": "vlc", "org.videolan.VLC": "vlc",
    "kwrite": "kwrite", "org.kde.kwrite": "kwrite",
    "spectacle": "spectacle", "org.kde.spectacle": "spectacle",
    "okular": "okular", "org.kde.okular": "okular",
    "gwenview": "gwenview", "org.kde.gwenview": "gwenview",
    "arduino-ide": "arduino", "arduino": "arduino",
    "thonny": "thonny",
}


def build(write, svg, tube_defs):
    for icon, art in NAMES.items():
        colors, parts = ART[art]
        write("apps", icon, render(colors, parts, svg, tube_defs, name=icon))
    return len(NAMES)

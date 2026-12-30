#!/usr/bin/env python3
"""Turn a transparent PNG into truecolor half-block (▀/▄) ANSI art for fastfetch's file-raw logo.

usage: logo2ansi.py IN.png COLUMNS OUT.txt
"""
import sys
from PIL import Image

src, cols, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
im = Image.open(src).convert("RGBA")
rows2 = round(im.height * cols / im.width / 2) * 2  # even pixel height: 2 pixels per text row
im = im.resize((cols, rows2), Image.LANCZOS)
px = im.load()
ALPHA = 100
lines = []
for y in range(0, rows2, 2):
    line = ""
    for x in range(cols):
        t, b = px[x, y], px[x, y + 1]
        ton, bon = t[3] >= ALPHA, b[3] >= ALPHA
        if ton and bon:
            line += f"\x1b[38;2;{t[0]};{t[1]};{t[2]}m\x1b[48;2;{b[0]};{b[1]};{b[2]}m▀\x1b[0m"
        elif ton:
            line += f"\x1b[38;2;{t[0]};{t[1]};{t[2]}m▀\x1b[0m"
        elif bon:
            line += f"\x1b[38;2;{b[0]};{b[1]};{b[2]}m▄\x1b[0m"
        else:
            line += " "
    lines.append(line.rstrip() if False else line)
open(out, "w").write("\n".join(lines) + "\n")
print(f"{cols}x{rows2 // 2} cells")

#!/usr/bin/env python3
"""Pre-render matrix-rain column strips for the NeonCore live wallpaper (low-CPU mode).

Each strip mirrors one column of the text rain: glyphs fade in from the tail,
with a near-white head, at one of three depths. File name: d<depth>-<c|m>-<n>.png
"""
import os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
FONT = subprocess.run(["fc-match", "-f", "%{file}", "Droid Sans Fallback"], capture_output=True, text=True).stdout
GLYPHS = "アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン0123456789"
CELL = 26
DEPTHS = [0.55, 0.75, 0.95]
COLORS = {"c": (0, 229, 255), "m": (255, 43, 214)}
HEAD = (232, 255, 255)
VARIANTS = 8
rnd = random.Random(7)

for di, depth in enumerate(DEPTHS):
    font = ImageFont.truetype(FONT, round(CELL * 0.82 * depth + 6))
    for ck, col in COLORS.items():
        for v in range(VARIANTS):
            length = 8 + rnd.randrange(16)
            im = Image.new("RGBA", (CELL, length * CELL), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            for i in range(length):
                a = ((i + 1) / length) ** 1.6 * depth
                c = HEAD if i == length - 1 else col
                d.text((CELL / 2, i * CELL + CELL / 2), rnd.choice(GLYPHS), font=font, fill=(*c, int(255 * a)), anchor="mm")
            im.save(os.path.join(OUT, f"d{di}-{ck}-{v}.png"), optimize=True)
print("strips:", len(os.listdir(OUT)))

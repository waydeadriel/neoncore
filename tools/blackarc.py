#!/usr/bin/env python3
"""Build the blackarc logo as a clean faceted vector.

Geometry was measured from the original at 1024x1024: two chevrons ("> <") around an X core,
centred on (512, 562). Each arm is split along a ridge into a lit and a shadowed facet, as in
the original's bevel, then given a soft neon glow.

usage: blackarc.py OUT_DIR    -> blackarc.svg (square), blackarc-wide.svg (cropped), blackarc-flat.svg (no filter)
"""
import os, sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
CX = 512

# colours sampled from the original
BLUE_LIGHT, BLUE_MID, BLUE_DARK = "#8fb4ff", "#5a63f2", "#2c27b8"
VIO_LIGHT, VIO_MID, VIO_DARK = "#d29bf0", "#8a72e6", "#5326c9"
EDGE = "#c9e6ff"


def mirror(pts):
    return [(2 * CX - x, y) for x, y in pts]


def poly(pts, fill, extra=""):
    d = " ".join(f"{x:g},{y:g}" for x, y in pts)
    return f'<polygon points="{d}" fill="{fill}" {extra}/>'


def chevron():
    tip_t, shoulder_t, elbow, shoulder_b, tip_b, notch = (70, 318), (325, 440), (432, 562), (325, 684), (66, 806), (300, 562)
    ridge = (366, 562)
    return [
        (poly([tip_t, shoulder_t, elbow, ridge], "url(#blueLit)")),
        (poly([tip_t, ridge, notch], BLUE_DARK)),
        (poly([tip_b, shoulder_b, elbow, ridge], "url(#blueMid)")),
        (poly([tip_b, ridge, notch], BLUE_DARK, 'opacity="0.85"')),
    ], [tip_t, shoulder_t, elbow, shoulder_b, tip_b, notch]


def core():
    c = (512, 562)
    tl, tr, br, bl = (342, 436), (682, 436), (686, 688), (338, 688)
    nt, nr, nb, nl = (512, 503), (553, 562), (512, 621), (471, 562)
    faces = [
        poly([tl, nt, c], "url(#vioLit)"), poly([tl, c, nl], VIO_DARK),
        poly([tr, nt, c], VIO_MID), poly([tr, c, nr], VIO_DARK, 'opacity="0.8"'),
        poly([br, nr, c], VIO_MID), poly([br, c, nb], "url(#vioLit)"),
        poly([bl, nb, c], VIO_DARK), poly([bl, c, nl], VIO_MID),
    ]
    return faces, [tl, nt, tr, nr, br, nb, bl, nl]


def build(viewbox, glow=True):
    left_faces, left_outline = chevron()
    right_faces = []
    for f in left_faces:
        # mirror each polygon's points
        import re
        pts = [tuple(map(float, p.split(","))) for p in re.search(r'points="([^"]+)"', f).group(1).split()]
        mp = " ".join(f"{x:g},{y:g}" for x, y in mirror(pts))
        right_faces.append(re.sub(r'points="[^"]+"', f'points="{mp}"', f))
    core_faces, core_outline = core()

    def outline(pts):
        d = " ".join(f"{x:g},{y:g}" for x, y in pts)
        return f'<polygon points="{d}" fill="none" stroke="{EDGE}" stroke-width="5" stroke-linejoin="round" opacity="0.75"/>'

    body = "\n    ".join(left_faces + right_faces + core_faces + [outline(left_outline), outline(mirror(left_outline)), outline(core_outline)])
    defs = f'''<defs>
    <linearGradient id="blueLit" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{BLUE_LIGHT}"/><stop offset="1" stop-color="#6f8dff"/>
    </linearGradient>
    <linearGradient id="blueMid" x1="0" y1="1" x2="1" y2="0">
      <stop offset="0" stop-color="#4b55ea"/><stop offset="1" stop-color="{BLUE_MID}"/>
    </linearGradient>
    <linearGradient id="vioLit" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{VIO_LIGHT}"/><stop offset="1" stop-color="#b384f0"/>
    </linearGradient>
    <filter id="glow" x="-20%" y="-30%" width="140%" height="160%">
      <feGaussianBlur in="SourceGraphic" stdDeviation="14" result="b"/>
      <feColorMatrix in="b" type="matrix" values="0 0 0 0 0.35  0 0 0 0 0.45  0 0 0 0 1  0 0 0 0.9 0" result="g"/>
      <feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>'''
    g_open = '<g filter="url(#glow)">' if glow else "<g>"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}">
  {defs}
  {g_open}
    {body}
  </g>
</svg>
'''


open(os.path.join(OUT, "blackarc.svg"), "w").write(build("12 82 1000 960"))
open(os.path.join(OUT, "blackarc-wide.svg"), "w").write(build("20 270 984 584"))
open(os.path.join(OUT, "blackarc-flat.svg"), "w").write(build("40 300 944 524", glow=False))
print("ok")

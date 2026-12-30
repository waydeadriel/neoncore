"""Recolour NeonCore status (tray) icons to the NeonCore HUD palette and add corner brackets.
Run on a fresh neonactions.py build or on the installed status dir; idempotent."""
import os, re, sys
D = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else "~/.local/share/icons/NeonCore/scalable/status")
MAIN, LINE, GOLD, WARN, ALERT = "#bfe8ff", "#4fb4ff", "#f2c14e", "#ffb02e", "#ff4a4a"
MAP = {"#d6f6ff": MAIN, "#00e5ff": LINE, "#ff2bd6": LINE, "#28ffaa": LINE, "#ffd23f": WARN, "#ff406e": ALERT}
BRACKET = ('<path id="hud-brackets" d="M0.8 4.5 V0.8 H4.5 M23.2 19.5 V23.2 H19.5" fill="none" '
           f'stroke="{LINE}" stroke-opacity="0.6" stroke-width="1.1" stroke-linecap="square"/>')
n = 0
for f in os.listdir(D):
    if not f.endswith(".svg"):
        continue
    p = os.path.join(D, f)
    s = open(p).read()
    if "hud-brackets" in s:
        continue
    for a, b in MAP.items():
        s = s.replace(a, b).replace(a.upper(), b)
    # fixed colours: don't let the colour scheme repaint the strokes
    s = s.replace('class="ColorScheme-Text" ', "").replace('stroke="currentColor"', f'stroke="{MAIN}"').replace('fill="currentColor"', f'fill="{MAIN}"')
    # charging bolt in gold
    s = re.sub(r'(<path d="M11\.8 5 L7\.8 12\.5[^"]*" fill=")[^"]*"', r'\g<1>' + GOLD + '"', s)
    s = s.replace("</svg>", BRACKET + "</svg>")
    open(p, "w").write(s)
    n += 1
print("recoloured", n)

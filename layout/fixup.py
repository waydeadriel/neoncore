#!/usr/bin/env python3
"""Place the NeonCore desktop widgets. Run while plasmashell is STOPPED.

Plasma ignores widget geometry set from layout scripts, so this writes it straight into
plasma-org.kde.plasma.desktop-appletsrc: the command deck fills the screen and the four
system-monitor graphs sit in the deck's 2x2 slot on the right. It also makes the graphs'
backgrounds transparent at the applet level (Plasma reads the hint from both groups).

usage: fixup.py WIDTHxHEIGHT      (logical screen size, e.g. 1829x1029 for 1920x1080 at 105 %)
"""
import os
import re
import sys

RC = os.environ.get("NEONCORE_APPLETSRC", os.path.expanduser("~/.config/plasma-org.kde.plasma.desktop-appletsrc"))
MONITORS = ["org.kde.plasma.systemmonitor.cpu", "org.kde.plasma.systemmonitor.memory",
            "org.kde.plasma.systemmonitor.net", "org.kde.plasma.systemmonitor.diskactivity"]
# slots in the deck's 1280x720 design space: x, y, w, h
SLOTS = {
    "org.kde.plasma.systemmonitor.cpu": (963, 67, 134, 168),
    "org.kde.plasma.systemmonitor.memory": (1108, 67, 134, 168),
    "org.kde.plasma.systemmonitor.net": (963, 246, 134, 134),
    "org.kde.plasma.systemmonitor.diskactivity": (1108, 246, 134, 134),
}
MIN_SIZE = {"org.kde.plasma.systemmonitor.cpu": (192, 240), "org.kde.plasma.systemmonitor.memory": (192, 240)}


def main():
    m = re.fullmatch(r"(\d+)x(\d+)", sys.argv[1] if len(sys.argv) > 1 else "")
    if not m:
        sys.exit(__doc__)
    W, H = int(m.group(1)), int(m.group(2))
    k = min(W / 1280, H / 720)
    snap = lambda v: int(round(v / 16.0)) * 16

    text = open(RC, encoding="utf-8").read()
    # applet id -> (containment id, plugin)
    applets = {}
    for cont, app, body in re.findall(r"^\[Containments\]\[(\d+)\]\[Applets\]\[(\d+)\]\n((?:(?!\[).*\n)*)", text, re.M):
        pm = re.search(r"^plugin=(.+)$", body, re.M)
        if pm:
            applets[app] = (cont, pm.group(1).strip())
    deck = [(a, c) for a, (c, p) in applets.items() if p == "org.neoncore.deck"]
    if not deck:
        sys.exit("fixup: no org.neoncore.deck widget found; run the layout script first")
    deck_id, cont = deck[0]

    geoms = ["Applet-%s:0,0,%d,%d,0;" % (deck_id, W, H)]
    for app, (c, plugin) in applets.items():
        if c != cont or plugin not in SLOTS:
            continue
        x, y, w, h = SLOTS[plugin]
        mw, mh = MIN_SIZE.get(plugin, (192, 192))
        geoms.append("Applet-%s:%d,%d,%d,%d,0;" % (app, snap(x * k), snap(y * k), max(mw, snap(w * k)), max(mh, snap(h * k))))
        # transparent background at the applet level too
        hdr = "[Containments][%s][Applets][%s]\n" % (c, app)
        i = text.index(hdr) + len(hdr)
        if "UserBackgroundHints=" not in text[i:text.find("\n[", i)]:
            text = text[:i] + "UserBackgroundHints=NoBackground\n" + text[i:]
    value = "".join(geoms)

    hdr = "[Containments][%s]\n" % cont
    i = text.index(hdr) + len(hdr)
    end = text.find("\n[", i)
    body = text[i:end]
    body = re.sub(r"^ItemGeometries[^=]*=.*\n?", "", body, flags=re.M)
    body = "ItemGeometries-%dx%d=%s\nItemGeometriesHorizontal=%s\n" % (W, H, value, value) + body
    text = text[:i] + body + text[end:]
    open(RC, "w", encoding="utf-8").write(text)
    print("fixup: placed deck %s and %d graphs for %dx%d" % (deck_id, len(geoms) - 1, W, H))


if __name__ == "__main__":
    main()

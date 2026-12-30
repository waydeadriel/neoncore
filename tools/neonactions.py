"""NeonCore toolbar (actions) and tray (status) icons.

Thin HUD line glyphs on a 24 grid: square caps and miter joins, one magenta accent
element per icon, a faint cyan underglow. The main stroke uses KDE's ColorScheme-Text
class so it flips to the highlighted-text colour on selected rows.

Names are matched by rules (regex -> glyph) against breeze-dark's action/status names;
anything not confidently matched is left to the fallback theme.
"""
import math, os, re

TEXT_COL, ACC, GLOW = "#d6f6ff", "#ff2bd6", "#00e5ff"
OK, WARN, BAD = "#28ffaa", "#ffd23f", "#ff406e"

HEAD = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">'
        f'<style id="current-color-scheme" type="text/css">.ColorScheme-Text {{ color:{TEXT_COL}; }}</style>')


def render(spec):
    glow, main, acc = [], [], []
    for item in spec:
        k = item[0]
        if k in ("m", "a", "f"):  # main stroke, accent stroke, faint main stroke
            d = item[1]
            if k != "a":
                glow.append(f'<path d="{d}" fill="none" stroke="{GLOW}" stroke-opacity="0.18" stroke-width="3.6" stroke-linejoin="miter"/>')
            if k == "a":
                acc.append(f'<path d="{d}" fill="none" stroke="{item[2] if len(item) > 2 else ACC}" stroke-width="1.7" stroke-linecap="square" stroke-linejoin="miter"/>')
            else:
                op = ' stroke-opacity="0.3"' if k == "f" else ""
                main.append(f'<path class="ColorScheme-Text" d="{d}" fill="none" stroke="currentColor" stroke-width="1.6"{op} stroke-linecap="square" stroke-linejoin="miter"/>')
        elif k == "mf":  # main fill
            main.append(f'<path class="ColorScheme-Text" d="{item[1]}" fill="currentColor"/>')
        elif k == "af":  # accent fill
            acc.append(f'<path d="{item[1]}" fill="{item[2] if len(item) > 2 else ACC}"/>')
        elif k == "c":  # main circle stroke
            _, cx, cy, r = item
            glow.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{GLOW}" stroke-opacity="0.18" stroke-width="3.6"/>')
            main.append(f'<circle class="ColorScheme-Text" cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="currentColor" stroke-width="1.6"/>')
        elif k == "ac":  # accent circle (filled)
            _, cx, cy, r = item[:4]
            col = item[4] if len(item) > 4 else ACC
            acc.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}"/>')
        elif k == "t":  # text glyph (pre-built path data)
            main.append(f'<path class="ColorScheme-Text" d="{item[1]}" fill="currentColor"/>')
    return HEAD + "".join(glow) + "".join(main) + "".join(acc) + "</svg>\n"


def rot(d, deg):
    """Rotate path data (absolute M/L/H/V/C/Z only) about (12,12)."""
    toks = re.findall(r"[MLHVCZ]|-?\d*\.?\d+", d)
    out, cmd, nums, x, y = [], None, [], 0, 0
    a = math.radians(deg)

    def tr(px, py):
        dx, dy = px - 12, py - 12
        return 12 + dx * math.cos(a) - dy * math.sin(a), 12 + dx * math.sin(a) + dy * math.cos(a)

    i = 0
    while i < len(toks):
        t = toks[i]
        if t in "MLHVCZ":
            cmd = t
            i += 1
            if t == "Z":
                out.append("Z")
            continue
        if cmd in "ML":
            x, y = float(toks[i]), float(toks[i + 1]); i += 2
            px, py = tr(x, y); out.append(f"{cmd}{px:.2f} {py:.2f}")
        elif cmd == "H":
            x = float(toks[i]); i += 1
            px, py = tr(x, y); out.append(f"L{px:.2f} {py:.2f}")
        elif cmd == "V":
            y = float(toks[i]); i += 1
            px, py = tr(x, y); out.append(f"L{px:.2f} {py:.2f}")
        elif cmd == "C":
            ps = [float(v) for v in toks[i:i + 6]]; i += 6
            c = [tr(ps[j], ps[j + 1]) for j in (0, 2, 4)]
            x, y = ps[4], ps[5]
            out.append("C" + " ".join(f"{u:.2f} {v:.2f}" for u, v in c))
    return " ".join(out)


ARROW = "M19 12 H5 M11 6 L5 12 L11 18"           # points left
CHEV = "M14.5 6 L8.5 12 L14.5 18"                 # points left
DCHEV = "M12 6 L6 12 L12 18 M18 6 L12 12 L18 18"


def arrow(deg, accent_tip=True):
    return [("m", rot("M19 12 H6", deg)), ("a", rot("M11 6 L5 12 L11 18", deg))] if accent_tip else [("m", rot(ARROW, deg))]


A = {}
# --- navigation
A["go-previous"] = arrow(0); A["go-next"] = arrow(180); A["go-up"] = arrow(90); A["go-down"] = arrow(270)
A["chev-left"] = [("m", CHEV)]; A["chev-right"] = [("m", rot(CHEV, 180))]; A["chev-up"] = [("m", rot(CHEV, 90))]; A["chev-down"] = [("m", rot(CHEV, 270))]
A["go-first"] = [("m", "M15 6 L9 12 L15 18"), ("a", "M6 5 V19")]; A["go-last"] = [("m", rot("M15 6 L9 12 L15 18", 180)), ("a", "M18 5 V19")]
A["go-top"] = [("m", rot("M15 6 L9 12 L15 18", 90)), ("a", "M5 6 H19")]; A["go-bottom"] = [("m", rot("M15 6 L9 12 L15 18", 270)), ("a", "M5 18 H19")]
A["go-home"] = [("m", "M3.5 12 L12 4.5 L20.5 12 M6 10 V19.5 H18 V10"), ("a", "M10 19.5 V14.5 H14 V19.5")]
A["double-left"] = [("m", DCHEV)]; A["double-right"] = [("m", rot(DCHEV, 180))]
# --- edit
A["plus"] = [("m", "M12 5 V19 M5 12 H19"), ("ac", 12, 12, 1.4)]
A["minus"] = [("m", "M5 12 H19"), ("ac", 19.5, 12, 1.4)]
A["close"] = [("m", "M6.5 6.5 L17.5 17.5 M17.5 6.5 L6.5 17.5")]
A["check"] = [("m", "M4 12.5 L9.5 18 L20 6.5"), ("ac", 20, 6.5, 1.4)]
A["undo"] = [("m", "M5 10 H15 C18 10 20 12 20 15 C20 18 18 20 15 20 H10"), ("a", "M9 6 L5 10 L9 14")]
A["redo"] = [("m", "M19 10 H9 C6 10 4 12 4 15 C4 18 6 20 9 20 H14"), ("a", "M15 6 L19 10 L15 14")]
A["copy"] = [("m", "M8 8 H20 V20 H8 Z"), ("a", "M4 16 V4 H16")]
A["cut"] = [("m", "M8.5 14.5 L17.5 3.5 M15.5 14.5 L6.5 3.5"), ("c", 7, 17.5, 2.8), ("c", 17, 17.5, 2.8)]
A["paste"] = [("m", "M6 5 H4 V21 H20 V5 H18"), ("a", "M8 3 H16 V7 H8 Z"), ("m", "M8 12 H16 M8 16 H13")]
A["delete"] = [("m", "M6 7 L7.5 21 H16.5 L18 7 M10 11 V17 M14 11 V17"), ("a", "M4 7 H20 M9 7 V3.5 H15 V7")]
A["edit"] = [("m", "M4 20 L5 15 L15.5 4.5 L19.5 8.5 L9 19 Z"), ("a", "M13.5 6.5 L17.5 10.5")]
A["clear"] = [("m", "M19.5 3 L11.5 11 M7 10.5 L13.5 17 M7 10.5 C4.5 11 3 13 2.5 21.5 C11 21 13 19.5 13.5 17 Z"), ("a", "M5 15 L8 18")]
A["select-all"] = [("f", "M3.5 3.5 H20.5 V20.5 H3.5 Z"), ("m", "M3.5 7 V3.5 H7 M17 3.5 H20.5 V7 M20.5 17 V20.5 H17 M7 20.5 H3.5 V17"), ("a", "M8 12 L11 15 L16 9")]
A["find"] = [("c", 10, 10, 6.3), ("a", "M14.7 14.7 L20.5 20.5")]
A["find-replace"] = [("c", 9, 9, 5.3), ("a", "M13 13 L17 17"), ("m", "M14 21 H21 M19 19 L21 21 L19 23")]
A["zoom-in"] = [("c", 10, 10, 6.3), ("m", "M14.7 14.7 L20.5 20.5"), ("a", "M10 7 V13 M7 10 H13")]
A["zoom-out"] = [("c", 10, 10, 6.3), ("m", "M14.7 14.7 L20.5 20.5"), ("a", "M7 10 H13")]
A["zoom-original"] = [("c", 10, 10, 6.3), ("m", "M14.7 14.7 L20.5 20.5"), ("a", "M8.5 7.5 V12.5 M11.5 7.5 V12.5")]
A["zoom-fit"] = [("m", "M3.5 8.5 V3.5 H8.5 M15.5 3.5 H20.5 V8.5 M20.5 15.5 V20.5 H15.5 M8.5 20.5 H3.5 V15.5"), ("a", "M8.5 8.5 H15.5 V15.5 H8.5 Z")]
A["fullscreen"] = [("m", "M3.5 9 V3.5 H9 M15 3.5 H20.5 V9 M20.5 15 V20.5 H15 M9 20.5 H3.5 V15"), ("ac", 12, 12, 1.5)]
A["restore-screen"] = [("m", "M9 3.5 V9 H3.5 M15 3.5 V9 H20.5 M20.5 15 H15 V20.5 M3.5 15 H9 V20.5"), ("ac", 12, 12, 1.5)]
A["refresh"] = [("m", "M19.5 12 C19.5 16 16.2 19.5 12 19.5 C7.8 19.5 4.5 16 4.5 12 C4.5 8 7.8 4.5 12 4.5 C14.5 4.5 16.5 5.6 18 7.5"), ("a", "M19 3 V8 H14")]
A["menu"] = [("m", "M4 6 H20 M4 12 H20"), ("a", "M4 18 H14")]
A["overflow"] = [("mf", "M3.4 10.4 H6.6 V13.6 H3.4 Z M10.4 10.4 H13.6 V13.6 H10.4 Z"), ("af", "M17.4 10.4 H20.6 V13.6 H17.4 Z")]
A["gear"] = [("m", "M10 3 H14 L14.6 5.6 L16.9 6.9 L19.4 6 L21.4 9.5 L19.4 11.3 V12.7 L21.4 14.5 L19.4 18 L16.9 17.1 L14.6 18.4 L14 21 H10 L9.4 18.4 L7.1 17.1 L4.6 18 L2.6 14.5 L4.6 12.7 V11.3 L2.6 9.5 L4.6 6 L7.1 6.9 L9.4 5.6 Z"), ("ac", 12, 12, 2.6)]
A["info"] = [("c", 12, 12, 9), ("m", "M12 10.5 V17"), ("ac", 12, 7.3, 1.3)]
A["help"] = [("c", 12, 12, 9), ("m", "M9.2 9.5 C9.2 6 14.8 6 14.8 9.5 C14.8 12 12 12 12 14.5"), ("ac", 12, 17.5, 1.3)]
A["warning"] = [("m", "M12 3 L22 20.5 H2 Z"), ("a", "M12 9.5 V14.5"), ("ac", 12, 17.5, 1.2)]
A["error"] = [("m", "M8 2.8 H16 L21.2 8 V16 L16 21.2 H8 L2.8 16 V8 Z"), ("a", "M8.8 8.8 L15.2 15.2 M15.2 8.8 L8.8 15.2", BAD)]
A["question"] = A["help"]
A["save"] = [("m", "M4 4 H17 L20 7 V20 H4 Z M8 14 H16 V20 H8 Z"), ("a", "M8 4 V9 H15 V4")]
A["save-as"] = [("m", "M4 4 H17 L20 7 V11 M11 20 H4 V4 M8 4 V9 H15 V4"), ("a", "M13 21 L14 18 L19.5 12.5 L21.5 14.5 L16 20 Z")]
A["doc-new"] = [("m", "M6 3 H14 L19 8 V21 H6 Z M14 3 V8 H19"), ("a", "M12.5 11.5 V17.5 M9.5 14.5 H15.5")]
A["doc-open"] = [("m", "M3 19.5 V4.5 H9 L11 6.5 H18 V9.5 M3 19.5 L6.5 9.5 H21.5 L18 19.5 Z"), ("a", "M12 17 V12.5 M10 14.5 L12 12.5 L14 14.5")]
A["doc-close"] = [("m", "M6 3 H14 L19 8 V21 H6 Z M14 3 V8 H19"), ("a", "M9.5 12 L15.5 18 M15.5 12 L9.5 18")]
A["doc-props"] = [("m", "M6 3 H14 L19 8 V21 H6 Z M14 3 V8 H19"), ("a", "M12.5 12.5 V18"), ("ac", 12.5, 10, 1)]
A["doc-recent"] = [("c", 12, 12, 9), ("m", "M12 7 V12"), ("a", "M12 12 L15.5 14")]
A["print"] = [("m", "M7 9 V3 H17 V9 M7 17 H3.5 V9 H20.5 V17 H17"), ("a", "M7 13.5 H17 V21 H7 Z")]
A["export"] = [("m", "M14 4 H4 V20 H20 V10"), ("a", "M11 13 L20.5 3.5 M14.5 3.5 H20.5 V9.5")]
A["import"] = [("m", "M14 4 H4 V20 H20 V10"), ("a", "M20.5 3.5 L11 13 M11 7 V13 H17")]
A["share"] = [("m", "M8 11 L16 7 M8 13 L16 17"), ("c", 5.8, 12, 2.5), ("c", 18.2, 5.8, 2.5), ("ac", 18.2, 18.2, 2.4)]
A["send"] = [("m", "M3 11 L21 3 L14 21 L11 13 Z"), ("a", "M11 13 L21 3")]
A["download"] = [("m", "M4 17 V21 H20 V17"), ("a", "M12 3 V15 M7 10 L12 15 L17 10")]
A["upload"] = [("m", "M4 17 V21 H20 V17"), ("a", "M12 15 V3 M7 8 L12 3 L17 8")]
A["bookmark"] = [("m", "M6 3 H18 V21 L12 16 L6 21 Z"), ("a", "M9.5 8 H14.5")]
A["bookmark-new"] = [("m", "M6 3 H18 V21 L12 16 L6 21 Z"), ("a", "M12 6 V12 M9 9 H15")]
A["star"] = [("m", "M12 2.8 L14.6 9 L21.3 9.4 L16.2 13.7 L17.8 20.3 L12 16.7 L6.2 20.3 L7.8 13.7 L2.7 9.4 L9.4 9 Z"), ("ac", 12, 12, 1.4)]
A["tag"] = [("m", "M3 12 V3 H12 L21 12 L12 21 Z"), ("ac", 7.5, 7.5, 1.6)]
A["link"] = [("m", "M8 12 L4.8 15.2 C3 17 5 21 8.8 19.2 L12 16 M16 12 L19.2 8.8 C21 7 19 3 15.2 4.8 L12 8"), ("a", "M9.5 14.5 L14.5 9.5")]
A["attach"] = [("m", "M20 11.5 L12 19.5 C9.8 21.7 6 21.7 4 19.5 C2 17.5 2 14 4 12 L12.5 3.5 C14 2 16.5 2 18 3.5 C19.5 5 19.5 7.5 18 9"), ("a", "M18 9 L10 17 C9 18 7.5 18 7 17 C6 16 6 15 7 14 L14 7")]
A["filter"] = [("m", "M3 4 H21 L14 12.5 V19 L10 21 V12.5 Z"), ("a", "M3 4 H21")]
A["sort"] = [("m", "M4 6 H11 M4 12 H9 M4 18 H7"), ("a", "M17 4 V20 M14 17 L17 20 L20 17")]
A["list"] = [("m", "M9 6 H20 M9 12 H20 M9 18 H20"), ("ac", 5, 6, 1.3), ("ac", 5, 12, 1.3), ("ac", 5, 18, 1.3)]
A["list-ordered"] = [("m", "M10 6 H20 M10 12 H20 M10 18 H20"), ("a", "M4 4.5 L5.5 3.5 V8.5 M4 15.5 H6.5 L4 20 H6.5")]
A["grid"] = [("m", "M4 4 H10 V10 H4 Z M14 14 H20 V20 H14 Z M4 14 H10 V20 H4 Z"), ("a", "M14 4 H20 V10 H14 Z")]
A["details"] = [("m", "M3 5 H21 M3 10 H21 M3 15 H21 M3 20 H21"), ("a", "M3 5 H8")]
A["split-h"] = [("m", "M3 4 H21 V20 H3 Z"), ("a", "M12 4 V20")]
A["split-v"] = [("m", "M3 4 H21 V20 H3 Z"), ("a", "M3 12 H21")]
A["sidebar"] = [("m", "M3 4 H21 V20 H3 Z"), ("a", "M8.5 4 V20")]
A["eye"] = [("m", "M2 12 C6 5 18 5 22 12 C18 19 6 19 2 12 Z"), ("ac", 12, 12, 2.8)]
A["eye-off"] = [("m", "M2 12 C6 5 18 5 22 12 C18 19 6 19 2 12 Z"), ("a", "M4 20 L20 4")]
A["preview"] = A["eye"]
A["calendar"] = [("m", "M3 5 H21 V21 H3 Z M3 9.5 H21 M8 3 V7 M16 3 V7"), ("ac", 8, 14, 1.2), ("ac", 12, 14, 1.2), ("ac", 16, 14, 1.2), ("ac", 8, 18, 1.2)]
A["clock"] = A["doc-recent"]
A["user"] = [("c", 12, 8, 4), ("m", "M4 21 C4 14.5 20 14.5 20 21"), ("ac", 12, 8, 1.3)]
A["users"] = [("c", 9, 7.5, 3.5), ("m", "M2.5 20 C2.5 14 15.5 14 15.5 20"), ("a", "M16.5 4.8 C19.5 5.5 19.5 10 16.5 10.6 M18 14 C20.5 14.5 21.5 16.5 21.5 19.5")]
A["lock"] = [("m", "M5 11 H19 V21 H5 Z M8 11 V7.5 C8 2.5 16 2.5 16 7.5 V11"), ("a", "M12 14.5 V17.5")]
A["unlock"] = [("m", "M5 11 H19 V21 H5 Z M8 11 V7.5 C8 3 14.5 2.3 15.6 6"), ("a", "M12 14.5 V17.5")]
A["key"] = [("c", 7.5, 12, 4.2), ("m", "M11.7 12 H21.5"), ("a", "M18.5 12 V15.5 M21.5 12 V14.5")]
A["mail"] = [("m", "M2.5 5.5 H21.5 V18.5 H2.5 Z"), ("a", "M2.5 5.5 L12 13 L21.5 5.5")]
A["power"] = [("m", "M6.6 6 C2.5 9.5 3.5 20 12 20.5 C20.5 20 21.5 9.5 17.4 6"), ("a", "M12 2.5 V11.5")]
A["reboot"] = [("m", "M19.5 12 C19.5 16 16.2 19.5 12 19.5 C7.8 19.5 4.5 16 4.5 12 C4.5 8 7.8 4.5 12 4.5 C14.5 4.5 16.5 5.6 18 7.5"), ("a", "M19 3 V8 H14 M12 9 V13")]
A["moon"] = [("m", "M20 14.5 C18.5 19.5 12 21.5 7.5 18.5 C3 15.5 2.7 8.5 7 5 C8 4.2 9 3.8 10 3.5 C8 7 9 12 12.5 14 C14.7 15.2 17.5 15.4 20 14.5 Z"), ("ac", 17, 6, 1.2), ("ac", 20, 9.5, 0.9)]
A["logout"] = [("m", "M14 3.5 H20.5 V20.5 H14"), ("a", "M10 7.5 L5.5 12 L10 16.5 M5.5 12 H16")]
A["window"] = [("m", "M3 4.5 H21 V19.5 H3 Z"), ("a", "M3 8.5 H21")]
A["win-min"] = [("m", "M5 17.5 H19")]
A["win-max"] = [("m", "M5 5 H19 V19 H5 Z"), ("a", "M5 8.5 H19")]
A["win-restore"] = [("m", "M5 9 H15 V19 H5 Z"), ("a", "M9 5 H19 V15")]
A["pin"] = [("m", "M8.5 3 H15.5 L14.5 9.5 L18.5 13.5 H5.5 L9.5 9.5 Z"), ("a", "M12 13.5 V21")]
A["new-tab"] = [("m", "M3 7 V20 H21 V7 H12 L10 4 H3 Z"), ("a", "M12 10.5 V16.5 M9 13.5 H15")]
A["new-window"] = [("m", "M3 4.5 H21 V19.5 H3 Z M3 8.5 H21"), ("a", "M12 11.5 V17.5 M9 14.5 H15")]
A["folder-new"] = [("m", "M3 5 H14 L20 11 V19 H9 L3 13 Z"), ("a", "M10.5 10 V16 M7.5 13 H13.5")]   # the NeonCore folder shape as a line glyph
A["terminal"] = [("m", "M2.5 4 H21.5 V20 H2.5 Z"), ("a", "M6.5 9 L10.5 12 L6.5 15 M12.5 16 H17.5")]
A["code"] = [("m", "M8 6 L2.5 12 L8 18 M16 6 L21.5 12 L16 18"), ("a", "M14 3.5 L10 20.5")]
A["image"] = [("m", "M3 4 H21 V20 H3 Z M3 16 L9 10 L14 15 L17 12 L21 16"), ("ac", 16, 8, 1.7)]
A["rotate-left"] = [("m", "M4.5 12 C4.5 16 7.8 19.5 12 19.5 C16.2 19.5 19.5 16 19.5 12 C19.5 8 16.2 4.5 12 4.5 C9.5 4.5 7.5 5.6 6 7.5"), ("a", "M5 3 V8 H10")]
A["rotate-right"] = A["refresh"]
A["flip-h"] = [("m", "M10 4 L3 19 H10 Z"), ("a", "M14 4 L21 19 H14 Z"), ("f", "M12 2 V22")]
A["flip-v"] = [("m", rot("M10 4 L3 19 H10 Z", 90)), ("a", rot("M14 4 L21 19 H14 Z", 90)), ("f", "M2 12 H22")]
A["crop"] = [("m", "M6 2 V18 H22"), ("a", "M2 6 H18 V22")]
A["draw-line"] = [("m", "M4 20 L20 4"), ("ac", 4, 20, 1.6), ("ac", 20, 4, 1.6)]
A["draw-rect"] = [("m", "M4 6 H20 V18 H4 Z"), ("ac", 4, 6, 1.4), ("ac", 20, 18, 1.4)]
A["draw-circle"] = [("c", 12, 12, 8), ("ac", 12, 4, 1.4)]
A["draw-text"] = [("m", "M5 5 H19 M12 5 V20 M9 20 H15"), ("a", "M5 5 V7.5 M19 5 V7.5")]
A["brush"] = [("m", "M13.5 3.5 L20.5 10.5 L11 20 L4 13 Z"), ("a", "M4 13 L2.5 21.5 L11 20")]
A["eraser"] = [("m", "M9 21 L3 15 L13 5 L21 13 L13 21 H21"), ("a", "M8 10 L16 18")]
A["color"] = [("m", "M5 19 L12 4 L19 19 M8 13 H16"), ("a", "M3 21.5 H21")]
A["align-left"] = [("m", "M3 5 H21 M3 13 H21"), ("a", "M3 9 H14 M3 17 H14")]
A["align-center"] = [("m", "M3 5 H21 M3 13 H21"), ("a", "M7 9 H17 M7 17 H17")]
A["align-right"] = [("m", "M3 5 H21 M3 13 H21"), ("a", "M10 9 H21 M10 17 H21")]
A["justify"] = [("m", "M3 5 H21 M3 9 H21 M3 13 H21"), ("a", "M3 17 H21")]
A["indent-more"] = [("m", "M11 5 H21 M11 12 H21 M3 19 H21"), ("a", "M3 7 L7 10 L3 13")]
A["indent-less"] = [("m", "M11 5 H21 M11 12 H21 M3 19 H21"), ("a", "M7 7 L3 10 L7 13")]
A["play"] = [("m", "M7 4 L19.5 12 L7 20 Z"), ("af", "M9.5 9 L14.5 12 L9.5 15 Z")]
A["pause"] = [("m", "M7 4.5 V19.5 M17 4.5 V19.5"), ("a", "M7 4.5 V8 M17 4.5 V8")]
A["stop"] = [("m", "M5.5 5.5 H18.5 V18.5 H5.5 Z"), ("af", "M9.5 9.5 H14.5 V14.5 H9.5 Z")]
A["record"] = [("c", 12, 12, 8), ("ac", 12, 12, 4.5)]
A["skip-fwd"] = [("m", "M5 5 L15 12 L5 19 Z"), ("a", "M19 5 V19")]
A["skip-back"] = [("m", "M19 5 L9 12 L19 19 Z"), ("a", "M5 5 V19")]
A["seek-fwd"] = [("m", "M3 6 L11 12 L3 18 Z"), ("a", "M12 6 L20 12 L12 18 Z")]
A["seek-back"] = [("m", "M21 6 L13 12 L21 18 Z"), ("a", "M12 6 L4 12 L12 18 Z")]
A["eject"] = [("m", "M4 15 L12 5 L20 15 Z"), ("a", "M4 19.5 H20")]
A["shuffle"] = [("m", "M3 17 H7 L15 7 H20 M3 7 H7 L9.5 10 M14 14 L15 17 H20"), ("a", "M17 4 L20 7 L17 10 M17 14 L20 17 L17 20")]
A["repeat"] = [("m", "M4 12 V9 C4 7 5.5 6 7.5 6 H20 M20 12 V15 C20 17 18.5 18 16.5 18 H4"), ("a", "M17 3 L20 6 L17 9 M7 15 L4 18 L7 21")]
A["sun"] = [("c", 12, 12, 4), ("a", "M12 2 V4.5 M12 19.5 V22 M2 12 H4.5 M19.5 12 H22 M4.9 4.9 L6.6 6.6 M17.4 17.4 L19.1 19.1 M4.9 19.1 L6.6 17.4 M17.4 6.6 L19.1 4.9")]
A["bell"] = [("m", "M6 17 V11 C6 7 8.8 4.5 12 4.5 C15.2 4.5 18 7 18 11 V17 Z M4 17 H20"), ("a", "M10 20.5 H14")]
A["bell-active"] = A["bell"] + [("ac", 18, 5.5, 2.6)]
A["bell-off"] = [("m", "M6 17 V11 C6 7 8.8 4.5 12 4.5 C15.2 4.5 18 7 18 11 V17 Z M4 17 H20"), ("a", "M3.5 3.5 L20.5 20.5")]
A["clipboard"] = [("m", "M6 5 H4 V21 H20 V5 H18"), ("a", "M8 3 H16 V7 H8 Z"), ("m", "M8 12 H16 M8 16 H13")]
A["bluetooth"] = [("m", "M6.5 7.5 L17 16.5 L12 21 V3 L17 7.5 L6.5 16.5")]
A["bluetooth-off"] = A["bluetooth"] + [("a", "M3.5 3.5 L20.5 20.5")]
A["bluetooth-on"] = A["bluetooth"] + [("ac", 19.5, 12, 1.5), ("ac", 4.5, 12, 1.5)]
A["ethernet"] = [("m", "M4 4 H20 V15 H4 Z M8 15 V20 H16 V15"), ("a", "M8 8 V11 M11 8 V11 M14 8 V11 M17 8 V11")]
A["airplane"] = [("m", "M12 2.5 C13 2.5 13.5 3.5 13.5 5 V9.5 L21 14 V16 L13.5 13.5 V18 L16 20 V21.5 L12 20.3 L8 21.5 V20 L10.5 18 V13.5 L3 16 V14 L10.5 9.5 V5 C10.5 3.5 11 2.5 12 2.5 Z")]
A["vpn"] = [("m", "M12 2.5 L20 5.5 V12 C20 17 16 20.3 12 21.5 C8 20.3 4 17 4 12 V5.5 Z"), ("a", "M12 13 V16.5"), ("ac", 12, 10.5, 2)]
A["shield-ok"] = [("m", "M12 2.5 L20 5.5 V12 C20 17 16 20.3 12 21.5 C8 20.3 4 17 4 12 V5.5 Z"), ("a", "M8.5 12 L11 14.5 L15.5 9.5", OK)]
A["update"] = [("c", 12, 12, 9), ("a", "M12 17 V7 M8 11 L12 7 L16 11")]
A["update-ok"] = [("c", 12, 12, 9), ("a", "M7.5 12.5 L10.5 15.5 L16.5 9", OK)]
A["sync"] = [("m", "M4.5 12 C4.5 8 7.8 4.5 12 4.5 C14.5 4.5 16.5 5.6 18 7.5 M19.5 12 C19.5 16 16.2 19.5 12 19.5 C9.5 19.5 7.5 18.4 6 16.5"), ("a", "M19 3 V8 H14 M5 21 V16 H10")]
A["ok-circle"] = [("c", 12, 12, 9), ("a", "M7.5 12.5 L10.5 15.5 L16.5 9", OK)]
A["offline"] = [("c", 12, 12, 9), ("a", "M5.6 5.6 L18.4 18.4")]
A["dot-online"] = [("c", 12, 12, 8), ("ac", 12, 12, 5, OK)]
A["dot-away"] = [("c", 12, 12, 8), ("ac", 12, 12, 5, WARN)]
A["dot-busy"] = [("c", 12, 12, 8), ("ac", 12, 12, 5, BAD)]
A["dot-off"] = [("c", 12, 12, 8)]
A["task"] = [("m", "M4 4 H20 V20 H4 Z"), ("a", "M8 12 L11 15 L16.5 9")]
A["keyboard"] = [("m", "M2.5 6.5 H21.5 V17.5 H2.5 Z"), ("a", "M5.5 9.7 H6.5 M8.5 9.7 H9.5 M11.5 9.7 H12.5 M14.5 9.7 H15.5 M17.5 9.7 H18.5 M7 14 H17")]
A["phone"] = [("m", "M7 2.5 H17 V21.5 H7 Z"), ("a", "M10.5 18.5 H13.5")]
A["network-globe"] = [("c", 12, 12, 9), ("m", "M3 12 H21"), ("a", "M12 3 C7.5 7 7.5 17 12 21 C16.5 17 16.5 7 12 3")]
A["cloud"] = [("m", "M7 19 H17 C20.5 19 21.5 14.5 18.5 11.5 C18 6.5 10.5 4.5 7.5 9 C3.5 8.5 1.5 13 4 16 C5 18 6 19 7 19 Z"), ("ac", 12, 14, 1.3)]
A["chat"] = [("m", "M3 4.5 H21 V16 H11 L6 20 V16 H3 Z"), ("a", "M7 9 H17 M7 12 H14")]
A["phone-call"] = [("m", "M5 3 H9 L10.5 7.5 L8 9.5 C9 12 12 15 14.5 16 L16.5 13.5 L21 15 V19 C21 20 20 21 19 21 C10 20.5 3.5 14 3 5 C3 4 4 3 5 3 Z"), ("a", "M15 3 C18 3.5 20.5 6 21 9")]
A["camera"] = [("m", "M2.5 8 H7.5 L9.5 5 H14.5 L16.5 8 H21.5 V19.5 H2.5 Z"), ("c", 12, 13.3, 3.8), ("ac", 18.5, 10.5, 1)]
A["screenshot"] = [("m", "M3.5 8.5 V3.5 H8.5 M15.5 3.5 H20.5 V8.5 M20.5 15.5 V20.5 H15.5 M8.5 20.5 H3.5 V15.5"), ("c", 12, 12, 3.5), ("ac", 12, 12, 1.2)]
A["globe-web"] = A["network-globe"]
A["home-dir"] = A["go-home"]
A["trash"] = A["delete"]
A["archive"] = [("m", "M3 8 H21 V20.5 H3 Z M3 8 L5 4 H19 L21 8"), ("a", "M9.5 12 H14.5")]
A["database"] = [("m", "M4 5.5 C4 2 20 2 20 5.5 C20 9 4 9 4 5.5 Z M4 5.5 V18.5 C4 22 20 22 20 18.5 V5.5"), ("a", "M4 12 C4 15.5 20 15.5 20 12")]
A["bug"] = [("m", "M8 8.5 H16 V15.5 C16 21 8 21 8 15.5 Z M8 12 H4 M16 12 H20 M8 16 H4.5 M16 16 H19.5"), ("a", "M12 8.5 V19.5 M9.5 8.5 L7.5 5 M14.5 8.5 L16.5 5")]
A["spell"] = [("m", "M3 15 L6.5 5 L10 15 M4.2 11.5 H8.8"), ("a", "M12.5 13.5 L16 17 L21.5 8.5")]
A["fonts"] = [("m", "M4.5 20.5 L12 3.5 L19.5 20.5"), ("a", "M7.5 14 H16.5")]
A["mic"] = [("m", "M9 3 H15 V13 H9 Z M12 18 V21.5 M8.5 21.5 H15.5"), ("a", "M5 11 C5 20 19 20 19 11")]
A["mic-off"] = A["mic"] + [("a", "M3.5 3.5 L20.5 20.5", BAD)]
A["speaker"] = [("m", "M3.5 9 H7.5 L12.5 5 V19 L7.5 15 H3.5 Z")]
A["headphones"] = [("m", "M4 16 V12 C4 1.5 20 1.5 20 12 V16"), ("a", "M3.5 13.5 H7.5 V20.5 H3.5 Z M16.5 13.5 H20.5 V20.5 H16.5 Z")]
A["usb"] = [("m", "M9 2.5 H15 V8 H9 Z M7 8 H17 V18 C17 20 15 21.5 12 21.5 C9 21.5 7 20 7 18 Z"), ("ac", 11, 5, 0.6), ("ac", 13, 5, 0.6)]
A["disk"] = [("m", "M2.5 7 H21.5 V17 H2.5 Z"), ("a", "M5.5 13.5 H12"), ("ac", 18, 12, 1.3)]
A["printer"] = A["print"]
A["battery-x"] = None  # parametric


def battery(level, charging=False, missing=False):
    spec = [("m", "M2.5 7.5 H18.5 V16.5 H2.5 Z M18.5 10 H21 V14 H18.5")]
    if missing:
        spec.append(("a", "M8 10.3 C8 8.5 13 8.5 13 10.3 C13 12 10.5 12 10.5 13.5"))
        spec.append(("ac", 10.5, 15, 0.8))
        return spec
    col = OK if level > 40 else WARN if level > 15 else BAD
    w = max(0.0, min(1.0, level / 100)) * 13
    if w > 0.3:
        spec.append(("af", f"M4 9 H{4 + w:.2f} V15 H4 Z", col))
    if charging:
        spec.append(("af", "M11.8 5 L7.8 12.5 H10.8 L9.8 19 L14 11 H11 Z", ACC))
    return spec


def wifi(level, locked=False, off=False):
    arcs = ["M8.6 15.5 C10.6 14 13.4 14 15.4 15.5", "M5.5 12.3 C9.3 9 14.7 9 18.5 12.3", "M2.5 9 C8 4 16 4 21.5 9"]
    lit = 0 if off else (3 if level >= 75 else 2 if level >= 50 else 1 if level >= 25 else 0)
    spec = [("m" if i < lit else "f", d) for i, d in enumerate(arcs)]
    spec.append(("ac", 12, 19, 1.4, ACC if not off else BAD))
    if off:
        spec.append(("a", "M4 4 L20 20", BAD))
    if locked:
        spec.append(("af", "M16.5 17.5 H22 V22 H16.5 Z M17.6 17.5 V16 C17.6 14 20.9 14 20.9 16 V17.5 H20 V16 C20 15 18.5 15 18.5 16 V17.5 Z", ACC))
    return spec


def volume(level, muted=False):
    spec = [("m", "M3.5 9 H7.5 L12.5 5 V19 L7.5 15 H3.5 Z")]
    if muted or level <= 0:
        spec.append(("a", "M15.5 9.5 L20.5 14.5 M20.5 9.5 L15.5 14.5", BAD if muted else ACC))
        return spec
    waves = ["M15.5 9 C17.3 10.5 17.3 13.5 15.5 15", "M18 6.5 C21.7 9 21.7 15 18 17.5"]
    n = 2 if level >= 66 else 1
    for i, d in enumerate(waves):
        spec.append(("a" if i < n else "f", d) if i < n else ("f", d))
    return spec


def mic(level, muted=False):
    if muted:
        return A["mic-off"]
    spec = [("m", "M9 3 H15 V13 H9 Z M12 18 V21.5 M8.5 21.5 H15.5"), ("m" if level else "f", "M5 11 C5 20 19 20 19 11")]
    h = 10 * max(0, min(1, level / 100))
    if h > 0.3:
        spec.append(("af", f"M10.2 {12 - h:.2f} H13.8 V12 H10.2 Z"))
    return spec


# ------------------------------------------------------------------ name rules
RULES = [
    (r"^(go|arrow)-(previous|left|back)(-view(-page)?)?$", "go-previous"), (r"^(go|arrow)-(next|right|forward)(-view(-page)?)?$", "go-next"),
    (r"^(go|arrow)-up(-search)?$", "go-up"), (r"^(go|arrow)-down(-search)?$", "go-down"),
    (r"^go-(first|start)(-view)?$", "go-first"), (r"^go-(last|end)(-view)?$", "go-last"), (r"^go-top$", "go-top"), (r"^go-bottom$", "go-bottom"),
    (r"^go-home$|^user-home$|^go-home-large$", "go-home"), (r"^go-parent-folder$", "go-up"), (r"^go-jump.*", "go-next"),
    (r"^(pan|draw-arrow|arrow)-(left|back)$", "go-previous"),
    (r"^(collapse|arrow-up-double)$", "chev-up"), (r"^(expand|arrow-down-double)$", "chev-down"),
    (r"^(list-add|add|value-increase|contact-new|zoom-in-large|kt-add.*|list-add-user)$", "plus"),
    (r"^(list-remove|remove|value-decrease|kt-remove.*)$", "minus"),
    (r"^(window-close|tab-close|dialog-close|application-exit|process-stop|edit-delete-remove|delete-sign|close|cancel|dialog-cancel|gtk-cancel)$", "close"),
    (r"^(dialog-ok(-apply)?|dialog-apply|object-select|checkmark|answer-correct|emblem-ok|ok|apply|gtk-apply|task-complete|checkbox)$", "check"),
    (r"^edit-undo.*", "undo"), (r"^edit-redo.*", "redo"), (r"^edit-copy.*", "copy"), (r"^edit-cut$", "cut"), (r"^edit-paste.*", "paste"),
    (r"^(edit-delete|edit-delete-shred|trash-empty|delete)$", "delete"), (r"^(user-trash|user-trash-full|edit-trash)$", "trash"),
    (r"^(edit-rename|document-edit|edit|editor|edit-entry|story-editor|document-sign|draw-freehand|draw-pen|tool_pen)$", "edit"),
    (r"^(edit-clear.*|edit-clear-all|edit-clear-history|kt-.*clear.*)$", "clear"),
    (r"^edit-select-all$|^edit-select$|^select-rectangular$", "select-all"),
    (r"^(edit-find|system-search|search|find|edit-find-user|edit-find-project|document-find)$", "find"), (r"^edit-find-replace$", "find-replace"),
    (r"^zoom-in$", "zoom-in"), (r"^zoom-out$", "zoom-out"), (r"^zoom-(original|1|100)$", "zoom-original"),
    (r"^zoom-(fit|fit-best|fit-page|fit-width|fit-height|select|to-selection)$", "zoom-fit"),
    (r"^view-fullscreen$|^fullscreen$", "fullscreen"), (r"^view-restore$|^view-fullscreen-exit$|^window-unfullscreen$", "restore-screen"),
    (r"^(view-refresh|reload|refresh|system-reboot-update|view-reload)$", "refresh"),
    (r"^(application-menu|open-menu|open-menu-symbolic|menu_new|hamburger-menu)$", "menu"),
    (r"^(overflow-menu|view-more|view-more-horizontal|application-menu-horizontal)$", "overflow"),
    (r"^(configure|settings-configure|preferences-other|configure-shortcuts|configure-toolbars|emblem-system|preferences|application-x-settings|document-properties-system)$", "gear"),
    (r"^(help-about|dialog-information|info|state-information|help-hint|documentinfo|kt-info-widget|showinfo|emblem-information)$", "info"),
    (r"^(help-contents|help-browser|dialog-question|help-faq|help-whatsthis|question|state-question)$", "help"),
    (r"^(dialog-warning|state-warning|emblem-warning|data-warning|security-low)$", "warning"),
    (r"^(dialog-error|state-error|emblem-error|data-error|error|security-low-error)$", "error"),
    (r"^document-save$", "save"), (r"^document-save-as(-template)?$", "save-as"), (r"^document-save-all$", "save"),
    (r"^(document-new|file-new|document-new-from-template)$", "doc-new"), (r"^(document-open|file-open|document-open-folder|fileopen)$", "doc-open"),
    (r"^document-close$", "doc-close"), (r"^document-properties$", "doc-props"), (r"^(document-open-recent|chronometer|appointment-new|view-history|clock|history)$", "doc-recent"),
    (r"^(document-print|document-print-preview|printer|print)$", "print"), (r"^document-export.*", "export"), (r"^document-import.*", "import"),
    (r"^(document-share|emblem-shared|share|kdeconnect-share|send-to)$", "share"), (r"^(document-send|mail-send|send|mail-reply-sender)$", "send"),
    (r"^(download|kt-download|folder-download-symbolic|go-down-skip|transfer-download|state-download|cloud-download)$", "download"),
    (r"^(upload|kt-upload|transfer-upload|cloud-upload|document-upload)$", "upload"),
    (r"^(bookmarks|bookmark|bookmarks-organize|bookmark-toolbar|bookmarks-bookmarked)$", "bookmark"), (r"^bookmark-new.*", "bookmark-new"),
    (r"^(favorite|starred|rating|emblem-favorite|non-starred|star-shape)$", "star"), (r"^(tag|tag-new|tag-edit|tags)$", "tag"),
    (r"^(insert-link|link|edit-link|emblem-symbolic-link|document-share-link)$", "link"), (r"^(mail-attachment|attachment|paperclip|insert-attachment)$", "attach"),
    (r"^(view-filter|filter|view-filter-symbolic|format-filter)$", "filter"),
    (r"^(view-sort.*|sort-name|view-sort-ascending|view-sort-descending|sort.*)$", "sort"),
    (r"^(view-list-details|view-list-tree|view-list-text|format-list-unordered|view-list)$", "list"), (r"^format-list-ordered$", "list-ordered"),
    (r"^(view-list-icons|view-grid|view-app-grid|view-group|view-catalog|view-media-lyrics)$", "grid"), (r"^(view-list-compact|view-compact)$", "details"),
    (r"^view-split-left-right$", "split-h"), (r"^view-split-top-bottom$", "split-v"), (r"^(sidebar-show|sidebar-expand|view-left-new|view-sidetree|sidebar-collapse|view-left-close)$", "sidebar"),
    (r"^(view-visible|visibility|view-preview|hint|eye|view-reveal|password-show-on)$", "eye"), (r"^(view-hidden|hide|password-show-off|view-conceal)$", "eye-off"),
    (r"^(view-calendar.*|office-calendar|calendar|appointment.*|date|view-calendar)$", "calendar"),
    (r"^(user|im-user|user-identity|system-users|contact|view-pim-contacts|user-properties|meeting-attending|im-user-online)$", "user"),
    (r"^(system-switch-user|view-process-users|group|users|meeting-organizer)$", "users"),
    (r"^(object-locked|lock|system-lock-screen|document-encrypt|security-high|password-copy)$", "lock"), (r"^(object-unlocked|unlock|document-decrypt)$", "unlock"),
    (r"^(dialog-password|password|kwalletmanager|view-certificate|document-encrypted|key)$", "key"),
    (r"^(mail-message|mail-unread|mail-read|mail-mark-read|mail-mark-unread|mail-message-new|mail|email|mail-folder-inbox|internet-mail|mail-receive)$", "mail"),
    (r"^(system-shutdown|application-exit-symbolic|power|system-shutdown-symbolic|gnome-shutdown)$", "power"), (r"^system-reboot$", "reboot"),
    (r"^(system-suspend|system-suspend-hibernate|system-hibernate|night-light|redshift-status-off|weather-clear-night|state-sleep|kstars_planets)$", "moon"),
    (r"^(system-log-out|exit|application-logout)$", "logout"),
    (r"^(window|window-duplicate|view-multiple-objects)$", "window"), (r"^window-minimize$", "win-min"), (r"^window-maximize$", "win-max"), (r"^window-restore$", "win-restore"),
    (r"^(window-pin|pin|window-unpin|pin-item|emblem-pin|unpin)$", "pin"), (r"^tab-new.*$", "new-tab"), (r"^window-new$", "new-window"),
    (r"^(folder-new|folder-add|document-new-folder)$", "folder-new"),
    (r"^(utilities-terminal|terminal|dialog-scripts|run-build|system-run|run-build-file)$", "terminal"), (r"^(code-context|code-function|text-x-script|code-class)$", "code"),
    (r"^(insert-image|image-x-generic|view-preview-image|viewimage|image)$", "image"),
    (r"^(object-rotate-left|rotation-allowed|transform-rotate-left)$", "rotate-left"), (r"^(object-rotate-right|transform-rotate)$", "rotate-right"),
    (r"^object-flip-horizontal$", "flip-h"), (r"^object-flip-vertical$", "flip-v"), (r"^(transform-crop|image-crop|crop|transform-crop-and-resize)$", "crop"),
    (r"^(draw-line|draw-path|draw-polyline)$", "draw-line"), (r"^(draw-rectangle|draw-square|insert-table)$", "draw-rect"),
    (r"^(draw-circle|draw-ellipse|draw-donut)$", "draw-circle"), (r"^(draw-text|insert-text|format-text-symbol|text-field|edit-select-text)$", "draw-text"),
    (r"^(draw-brush|format-stroke-color|draw-calligraphic|paint-brush|tool_brush)$", "brush"), (r"^(draw-eraser|tool_eraser|edit-eraser)$", "eraser"),
    (r"^(format-text-color|format-fill-color|color-picker|color-management|fill-color|color-fill)$", "color"),
    (r"^format-justify-left$|^format-align-left$", "align-left"), (r"^format-justify-center$|^format-align-center$", "align-center"),
    (r"^format-justify-right$|^format-align-right$", "align-right"), (r"^format-justify-fill$", "justify"),
    (r"^format-indent-more$", "indent-more"), (r"^format-indent-less$", "indent-less"),
    (r"^(media-playback-start|media-play|player-play|player_play|kt-start|run-build-install)$", "play"), (r"^(media-playback-pause|player-pause|kt-pause|state-pause)$", "pause"),
    (r"^(media-playback-stop|player-stop|kt-stop|process-stop-symbolic)$", "stop"), (r"^(media-record|record|media-record-symbolic)$", "record"),
    (r"^media-skip-forward$", "skip-fwd"), (r"^media-skip-backward$", "skip-back"), (r"^media-seek-forward$", "seek-fwd"), (r"^media-seek-backward$", "seek-back"),
    (r"^media-eject$", "eject"), (r"^media-playlist-shuffle$|^media-random-tracks-amarok$", "shuffle"), (r"^media-(playlist-repeat|repeat-all|repeat-single)$", "repeat"),
    (r"^(brightness-high|brightness-low|display-brightness|redshift-status-on|weather-clear|video-display-brightness|brightness-auto|contrast)$", "sun"),
    (r"^(notifications|notification-inactive|preferences-desktop-notification|notification-empty|notification|kt-set-max-upload-speed-bell)$", "bell"),
    (r"^(notification-active|notification-new|notifications-active)$", "bell-active"), (r"^(notifications-disabled|notification-disabled|notification-inactive-dnd)$", "bell-off"),
    (r"^(klipper|edit-paste-in-place|clipboard|klipper-symbolic)$", "clipboard"),
    (r"^(bluetooth|preferences-system-bluetooth|bluetooth-active|network-bluetooth)$", "bluetooth"), (r"^(bluetooth-disabled|bluetooth-offline|preferences-system-bluetooth-inactive|network-bluetooth-inactive)$", "bluetooth-off"),
    (r"^(bluetooth-activated|preferences-system-bluetooth-activated|bluetooth-paired|network-bluetooth-activated)$", "bluetooth-on"),
    (r"^(network-wired|network-wired-activated|network-connect|network-wired-connected)$", "ethernet"),
    (r"^(network-flightmode-on|airplane-mode|airplane-mode-symbolic|network-flightmode-off)$", "airplane"),
    (r"^(network-vpn|security-medium|network-vpn-symbolic)$", "vpn"), (r"^(security-high|state-ok-security)$", "shield-ok"),
    (r"^(update-low|update-medium|update-high|system-software-update|software-update-available|update)$", "update"),
    (r"^(update-none|software-update-urgent-none)$", "update-ok"), (r"^(state-sync|view-refresh-sync|emblem-synchronizing|folder-sync)$", "sync"),
    (r"^(state-ok|emblem-success|dialog-positive)$", "ok-circle"), (r"^(state-offline|network-offline|offline)$", "offline"),
    (r"^(user-online|user-available|im-user-online)$", "dot-online"), (r"^(user-away|user-away-extended|user-idle)$", "dot-away"),
    (r"^(user-busy|user-not-tracked)$", "dot-busy"), (r"^(user-offline|user-invisible)$", "dot-off"),
    (r"^(task-.*|view-task|view-task-add)$", "task"), (r"^(input-keyboard|input-keyboard-virtual|keyboard|preferences-desktop-keyboard)$", "keyboard"),
    (r"^(kdeconnect|smartphone|phone|kdeconnect-tray|kdeconnect-tray-on)$", "phone"),
    (r"^(network-workgroup|applications-internet|internet-web-browser|globe|web-browser|network-server)$", "network-globe"),
    (r"^(cloud|weather-overcast|folder-cloud)$", "cloud"), (r"^(dialog-messages|irc-channel-joined|im-message-new|chat|view-conversation-balloon)$", "chat"),
    (r"^(call-start|phone-call|call-incoming|dialer)$", "phone-call"), (r"^(camera-photo|camera-web|camera|insert-photo)$", "camera"),
    (r"^(spectacle|camera-ready|tool-screenshot|screenshot|preview-snapshot)$", "screenshot"),
    (r"^(archive-insert|archive-extract|package|archive)$", "archive"), (r"^(server-database|database)$", "database"),
    (r"^(tools-report-bug|debug-run|debugger|bug)$", "bug"), (r"^(tools-check-spelling|spellcheck)$", "spell"), (r"^(preferences-desktop-font|font|format-font-size-more)$", "fonts"),
    (r"^(audio-input-microphone|microphone|mic-ready|audio-input-microphone-high)$", "mic"),
    (r"^(audio-headphones|audio-headset)$", "headphones"), (r"^(drive-removable-media|media-removable|device-notifier|drive-removable-media-usb)$", "usb"),
    (r"^(drive-harddisk|disk-quota|kdf)$", "disk"),
]
COMPILED = [(re.compile(rx), g) for rx, g in RULES]


def classify(name):
    base = re.sub(r"(-symbolic)?(-rtl|-ltr)?$", "", name)
    m = re.match(r"^battery-(\d{3})(-charging)?$", base)
    if m:
        return battery(int(m.group(1)), bool(m.group(2)))
    m = re.match(r"^battery-(full|good|low|caution|empty)(-charging)?$", base)
    if m:
        lv = {"full": 100, "good": 70, "low": 25, "caution": 10, "empty": 0}[m.group(1)]
        return battery(lv, bool(m.group(2)))
    if base in ("battery-missing", "battery-ups", "battery"):
        return battery(80, missing=base == "battery-missing")
    m = re.match(r"^network-wireless(?:-connected)?-(\d{1,3})(-locked)?$", base)
    if m:
        return wifi(int(m.group(1)), locked=bool(m.group(2)))
    m = re.match(r"^network-wireless-signal-(none|weak|ok|good|excellent)(-secure)?$", base)
    if m:
        lv = {"none": 0, "weak": 25, "ok": 50, "good": 75, "excellent": 100}[m.group(1)]
        return wifi(lv, locked=bool(m.group(2)))
    if re.match(r"^network-wireless(-on|-connected|-hotspot|-acquiring|-activated|-symbolic)?$", base):
        return wifi(100)
    if re.match(r"^network-wireless-(disconnected|off|offline|disabled|available)$", base) or base == "network-wireless-0":
        return wifi(0, off=True)
    m = re.match(r"^audio-volume-(high|medium|low|muted|zero|off)(-blocking|-warning|-danger)?$", base)
    if m:
        lv = {"high": 100, "medium": 50, "low": 20, "muted": 0, "zero": 0, "off": 0}[m.group(1)]
        return volume(lv, muted=m.group(1) in ("muted", "off"))
    m = re.match(r"^microphone-sensitivity-(high|medium|low|muted|zero)$", base)
    if m:
        lv = {"high": 100, "medium": 60, "low": 30, "muted": 0, "zero": 0}[m.group(1)]
        return mic(lv, muted=m.group(1) == "muted")
    if base in ("audio-input-microphone-muted", "microphone-disabled"):
        return mic(0, muted=True)
    for rx, g in COMPILED:
        if rx.match(base):
            return A.get(g)
    return None


def build(out_dir):
    names = {}
    for ctx in ("actions", "status"):
        for root, _, fs in os.walk(f"/usr/share/icons/breeze-dark/{ctx}"):
            for f in fs:
                if f.endswith(".svg"):
                    names.setdefault(f[:-4], ctx)
    made = {"actions": 0, "status": 0}
    for name, ctx in sorted(names.items()):
        spec = classify(name)
        if not spec:
            continue
        d = os.path.join(out_dir, "scalable", ctx)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, name + ".svg"), "w") as fh:
            fh.write(render(spec))
        made[ctx] += 1
    return made, len(names)

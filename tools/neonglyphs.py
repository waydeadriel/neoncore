"""Detailed neon artwork per symbol, for every app/device icon that doesn't have its own art.

Parts use the neondetail.py vocabulary (glass / tube / ring / acc / accring / lit / dot) on the
64 grid; the tube gradient comes from the app's colours (brand or category), accents are fixed
NeonCore colours.
"""
import math

from neondetail import arc, gear_path, pt

I, M, GOLD, GREEN, RED, CY, VIO = "#d6f6ff", "#ff2bd6", "#ffd23f", "#28ffaa", "#ff406e", "#00e5ff", "#7a5cff"


def circ(cx, cy, r):
    return f"M{pt(cx, cy, r, 0)} A{r} {r} 0 1 1 {pt(cx, cy, r, 359.9)} Z"


def rect(x, y, w, h):
    return f"M{x} {y} H{x + w} V{y + h} H{x} Z"


def star(cx, cy, ro, ri, n=5, rot=-90):
    return "M" + " L".join(pt(cx, cy, ro if i % 2 == 0 else ri, rot + i * 180 / n) for i in range(2 * n)) + " Z"


def spark(cx, cy, r):
    return f"M{cx} {cy - r} L{cx + r * .3} {cy - r * .3} L{cx + r} {cy} L{cx + r * .3} {cy + r * .3} L{cx} {cy + r} L{cx - r * .3} {cy + r * .3} L{cx - r} {cy} L{cx - r * .3} {cy - r * .3} Z"


D = {}
D["access"] = [("glass", circ(32, 32, 25)), ("ring", 32, 32, 25), ("lit", circ(32, 15, 4.5), CY),
               ("tube", "M15 24 H49 M32 24 V38 L23 53 M32 38 L41 53"), ("dot", 31, 14, 1.2)]
D["android"] = [("glass", "M14 30 A18 18 0 0 1 50 30 Z"), ("tube", "M14 30 A18 18 0 0 1 50 30 Z M21 15 L16 8 M43 15 L48 8"),
                ("lit", circ(24, 23, 2.4), GREEN), ("lit", circ(40, 23, 2.4), GREEN),
                ("glass", rect(14, 34, 36, 20)), ("tube", rect(14, 34, 36, 20)), ("acc", "M8 36 V48 M56 36 V48 M24 54 V60 M40 54 V60", I, 2.4)]
D["bag"] = [("glass", "M10 22 H54 L49 58 H15 Z"), ("tube", "M10 22 H54 L49 58 H15 Z M22 22 V16 C22 5 42 5 42 16 V22"),
            ("acc", "M17 30 H47", M, 1.6), ("lit", star(32, 43, 7, 3), GOLD)]
D["battery"] = [("glass", rect(6, 20, 46, 24)), ("tube", rect(6, 20, 46, 24) + " M52 27 H58 V37 H52"),
                ("lit", rect(11, 25, 9, 14), GREEN), ("lit", rect(23, 25, 9, 14), GREEN), ("lit", rect(35, 25, 9, 14), "#1a8a5f"),
                ("acc", "M30 12 L25 22 H33 L28 32", M, 2.0)]
D["bell"] = [("glass", "M16 44 V30 C16 18 24 12 32 12 C40 12 48 18 48 30 V44 Z"), ("tube", "M16 44 V30 C16 18 24 12 32 12 C40 12 48 18 48 30 V44 M10 44 H54 M32 12 V7"),
             ("lit", circ(32, 51, 4), M), ("acc", arc(32, 30, 26, 200, 235) + " " + arc(32, 30, 26, 305, 340), CY, 1.8), ("dot", 25, 22, 1.2)]
D["bluetooth"] = [("glass", circ(32, 32, 26)), ("accring", 32, 32, 26, VIO), ("tube", "M20 20 L44 42 L32 54 V10 L44 22 L20 44"),
                  ("dot", 14, 32, 1.4), ("dot", 50, 32, 1.4)]
D["box"] = [("glass", rect(8, 22, 48, 34)), ("tube", rect(8, 22, 48, 34) + " M8 22 L14 10 H50 L56 22"),
            ("acc", "M26 32 H38", I, 2.6), ("lit", rect(16, 42, 14, 8), GOLD), ("acc", "M32 10 V22", M, 1.6)]
D["broom"] = [("tube", "M56 6 L33 29"), ("glass", "M23 27 L37 41 C30 50 18 56 6 58 C8 46 14 34 23 27 Z"),
              ("tube", "M23 27 L37 41 C30 50 18 56 6 58 C8 46 14 34 23 27 Z"), ("acc", "M14 44 L22 52 M19 37 L28 46", I, 1.5),
              ("lit", star(46, 44, 5, 2, 4), GOLD), ("dot", 52, 54, 1.2)]
D["brush"] = [("tube", "M57 6 L37 26"), ("acc", "M31 24 L40 33", I, 3.2),
              ("glass", "M31 24 L40 33 C36 44 26 51 10 53 C13 40 20 30 31 24 Z"), ("tube", "M31 24 L40 33 C36 44 26 51 10 53 C13 40 20 30 31 24 Z"),
              ("lit", "M10 53 C8 57 10 60 12 59 C14 58 13 55 10 53 Z", M)]
D["bug"] = [("glass", "M20 22 H44 V40 A12 12 0 0 1 20 40 Z"), ("tube", "M20 22 H44 V40 A12 12 0 0 1 20 40 Z M32 22 V52 M24 22 L19 12 M40 22 L45 12"),
            ("acc", "M20 30 H8 M44 30 H56 M20 40 H10 M44 40 H54", I, 1.8), ("lit", circ(26, 32, 2.6), RED), ("lit", circ(38, 38, 2.6), RED)]
D["chat"] = [("glass", "M6 8 H42 V32 H22 L12 40 V32 H6 Z"), ("tube", "M6 8 H42 V32 H22 L12 40 V32 H6 Z"),
             ("acc", "M28 38 H58 V56 H52 V62 L44 56 H28 Z", M, 2.0), ("dot", 16, 20, 1.6), ("dot", 24, 20, 1.6), ("dot", 32, 20, 1.6)]
D["clock"] = [("glass", circ(32, 32, 25)), ("ring", 32, 32, 25),
              ("acc", " ".join(f"M{pt(32, 32, 20, a)} L{pt(32, 32, 23, a)}" for a in range(0, 360, 30)), I, 1.4),
              ("tube", "M32 32 V16 M32 32 L42 38"), ("acc", "M32 32 L20 44", M, 1.4), ("dot", 32, 32, 1.8)]
D["code"] = [("glass", rect(10, 10, 44, 44)), ("tube", "M22 16 L8 32 L22 48 M42 16 L56 32 L42 48"),
             ("acc", "M38 8 L26 56", M, 2.6), ("dot", 32, 32, 1.2)]
D["crosshair"] = [("ring", 32, 32, 22), ("accring", 32, 32, 9, M), ("tube", "M32 4 V18 M32 46 V60 M4 32 H18 M46 32 H60"),
                  ("lit", circ(32, 32, 2.6), M), ("acc", arc(32, 32, 27, 300, 330), I, 1.4)]
D["cube"] = [("glass", "M32 6 L55 19 V45 L32 58 L9 45 V19 Z"), ("tube", "M32 6 L55 19 V45 L32 58 L9 45 V19 Z"),
             ("acc", "M9 19 L32 32 L55 19 M32 32 V58", I, 1.6), ("lit", "M32 6 L55 19 L32 32 L9 19 Z", "#5a63f2"), ("dot", 32, 19, 1.3)]
D["database"] = [("glass", "M10 14 C10 4 54 4 54 14 V50 C54 60 10 60 10 50 Z"),
                 ("tube", "M10 14 C10 4 54 4 54 14 C54 24 10 24 10 14 Z M10 14 V50 C10 60 54 60 54 50 V14"),
                 ("acc", "M10 26 C10 36 54 36 54 26 M10 38 C10 48 54 48 54 38", I, 1.4),
                 ("lit", circ(46, 32, 1.8), GREEN), ("lit", circ(46, 44, 1.8), CY)]
D["desktops"] = [("acc", rect(16, 8, 42, 30), I, 1.6), ("glass", rect(6, 22, 42, 30)), ("tube", rect(6, 22, 42, 30) + " M6 29 H48"),
                 ("lit", rect(12, 34, 14, 11), M), ("dot", 10, 25.5, 1)]
D["docs"] = [("glass", "M12 6 H38 L50 18 V58 H12 Z"), ("tube", "M12 6 H38 L50 18 V58 H12 Z M38 6 V18 H50"),
             ("acc", "M18 28 H44 M18 35 H44 M18 42 H34", I, 1.6), ("lit", circ(42, 50, 4), M)]
D["eye"] = [("glass", "M4 32 C14 14 50 14 60 32 C50 50 14 50 4 32 Z"), ("tube", "M4 32 C14 14 50 14 60 32 C50 50 14 50 4 32 Z"),
            ("accring", 32, 32, 10, M), ("lit", circ(32, 32, 4.5), "#1d99f3"), ("dot", 29.5, 29.5, 1.4)]
D["fire"] = [("glass", "M32 60 C19 60 12 51 12 41 C12 27 26 22 25 6 C38 12 44 22 42 32 C46 30 49 26 49 22 C55 30 55 38 53 44 C50 54 42 60 32 60 Z"),
             ("tube", "M32 60 C19 60 12 51 12 41 C12 27 26 22 25 6 C38 12 44 22 42 32 C46 30 49 26 49 22 C55 30 55 38 53 44 C50 54 42 60 32 60 Z"),
             ("acc", "M32 56 C25 56 22 50 23 44 C24 38 30 36 30 30 C36 34 40 40 39 46 C38 52 36 56 32 56 Z", GOLD, 2.0), ("dot", 32, 48, 1.6)]
D["font"] = [("glass", "M10 56 L32 8 L54 56 Z"), ("tube", "M10 56 L32 8 L54 56 M4 56 H18 M46 56 H60"), ("acc", "M19 40 H45", M, 2.8), ("dot", 32, 9, 1.3)]
D["gamepad"] = [("glass", "M16 18 H48 C58 18 62 46 54 46 C49 46 46 38 32 38 C18 38 15 46 10 46 C2 46 6 18 16 18 Z"),
                ("tube", "M16 18 H48 C58 18 62 46 54 46 C49 46 46 38 32 38 C18 38 15 46 10 46 C2 46 6 18 16 18 Z"),
                ("acc", "M19 23 V35 M13 29 H25", I, 2.4), ("lit", circ(43, 25, 2.4), M), ("lit", circ(49, 31, 2.4), CY),
                ("lit", circ(37, 31, 2.4), GOLD), ("lit", circ(43, 37, 2.4), GREEN)]
D["gear"] = [("glass", gear_path(32, 32, 26, 21, 10)), ("tube", gear_path(32, 32, 26, 21, 10)), ("ring", 32, 32, 10),
             ("acc", arc(32, 32, 15.5, 200, 340), M, 1.6), ("dot", 32, 32, 2)]
D["globe"] = [("glass", circ(32, 32, 24)), ("ring", 32, 32, 24),
              ("acc", "M8 32 H56 M12 20 H52 M12 44 H52 M32 8 C21 18 21 46 32 56 C43 46 43 18 32 8", I, 1.4),
              ("acc", arc(32, 32, 29, 200, 330), M, 1.8), ("lit", circ(56, 18, 2.6), M)]
D["grid"] = [("glass", rect(6, 6, 22, 22) + " " + rect(36, 36, 22, 22) + " " + rect(6, 36, 22, 22)),
             ("tube", rect(6, 6, 22, 22) + " " + rect(36, 36, 22, 22) + " " + rect(6, 36, 22, 22)),
             ("lit", rect(36, 6, 22, 22), M), ("dot", 47, 17, 1.6)]
D["home"] = [("glass", "M10 30 L32 10 L54 30 V56 H10 Z"), ("tube", "M4 34 L32 8 L60 34 M10 28 V56 H54 V28 M42 16 V8 H48 V22"),
             ("acc", "M26 56 V40 H38 V56", M, 2.2), ("lit", rect(16, 34, 7, 7), GOLD), ("lit", rect(41, 34, 7, 7), GOLD)]
D["info"] = [("glass", circ(32, 32, 25)), ("ring", 32, 32, 25), ("tube", "M32 28 V47 M27 47 H37"), ("lit", circ(32, 18, 3.2), M)]
D["key"] = [("glass", circ(18, 32, 12)), ("ring", 18, 32, 12), ("tube", "M30 32 H58 M50 32 V42 M57 32 V39"),
            ("accring", 18, 32, 4.5, M), ("dot", 15, 29, 1.2)]
D["keyboard"] = [("glass", rect(4, 16, 56, 32)), ("tube", rect(4, 16, 56, 32)),
                 ("acc", " ".join(f"M{x} 24 H{x + 4}" for x in range(9, 54, 7)) + " " + " ".join(f"M{x} 31 H{x + 4}" for x in range(12, 50, 7)), I, 2.2),
                 ("lit", rect(18, 37, 28, 5), M)]
D["lock"] = [("glass", rect(12, 28, 40, 30)), ("tube", rect(12, 28, 40, 30) + " M20 28 V18 C20 4 44 4 44 18 V28"),
             ("lit", circ(32, 40, 4), M), ("acc", "M32 43 V50", M, 2.6)]
D["logout"] = [("glass", rect(8, 6, 28, 52)), ("tube", "M36 14 V6 H8 V58 H36 V50"), ("acc", "M24 32 H58 M48 22 L58 32 L48 42", M, 2.8), ("dot", 28, 33, 1.4)]
D["mail"] = [("glass", rect(6, 14, 52, 36)), ("tube", rect(6, 14, 52, 36)), ("acc", "M6 14 L32 34 L58 14", I, 2.0), ("lit", circ(54, 14, 5.5), M)]
D["map"] = [("glass", "M6 14 L22 8 L42 14 L58 8 V50 L42 56 L22 50 L6 56 Z"), ("tube", "M6 14 L22 8 L42 14 L58 8 V50 L42 56 L22 50 L6 56 Z"),
            ("acc", "M22 8 V50 M42 14 V56", I, 1.2), ("acc", "M12 44 C20 30 30 42 36 30 C40 24 44 26 48 22", M, 1.8),
            ("lit", "M48 24 C44 19 44 13 48 12 C52 13 52 19 48 24 Z", GOLD)]
D["monitor"] = [("glass", rect(5, 8, 54, 36)), ("tube", rect(5, 8, 54, 36) + " M32 44 V54 M20 56 H44"),
                ("acc", "M11 16 H41 M11 22 H33 M11 28 H37", I, 1.3), ("lit", circ(53, 39, 1.6), GREEN)]
D["mouse"] = [("glass", "M32 10 C44 10 48 18 48 28 V42 C48 52 41 58 32 58 C23 58 16 52 16 42 V28 C16 18 20 10 32 10 Z"),
              ("tube", "M32 10 C44 10 48 18 48 28 V42 C48 52 41 58 32 58 C23 58 16 52 16 42 V28 C16 18 20 10 32 10 Z M16 28 H48"),
              ("acc", "M32 10 V28 M32 10 C32 4 38 2 44 2", I, 1.6), ("lit", rect(30, 15, 4, 8), M)]
D["music"] = [("acc", "M4 50 H60 M4 56 H60", I, 0.8), ("tube", "M24 46 V12 L54 6 V40"),
              ("lit", circ(18, 46, 6.5), M), ("lit", circ(48, 40, 6.5), M), ("acc", "M24 20 L54 14", I, 2.4)]
D["orbit"] = [("glass", circ(32, 32, 14)), ("ring", 32, 32, 14),
              ("acc", "M9 32 A23 9 -30 1 0 55 32 A23 9 -30 1 0 9 32", M, 2.0), ("lit", circ(50, 20, 3), GOLD), ("dot", 27, 27, 1.6)]
D["palette"] = [("glass", "M30 8 C14 8 6 20 6 32 C6 46 17 56 29 56 C34 56 35 51 32 48 C29 45 31 41 36 41 H45 C53 41 58 36 58 28 C58 16 46 8 30 8 Z"),
                ("tube", "M30 8 C14 8 6 20 6 32 C6 46 17 56 29 56 C34 56 35 51 32 48 C29 45 31 41 36 41 H45 C53 41 58 36 58 28 C58 16 46 8 30 8 Z"),
                ("lit", circ(16, 30, 3.4), RED), ("lit", circ(22, 19, 3.4), GOLD), ("lit", circ(34, 16, 3.4), GREEN), ("lit", circ(46, 22, 3.4), CY)]
D["pen"] = [("glass", "M12 52 L14 40 L44 10 L54 20 L24 50 Z"), ("tube", "M12 52 L14 40 L44 10 L54 20 L24 50 Z"),
            ("acc", "M39 15 L49 25", I, 2.0), ("acc", "M6 58 C16 56 28 60 40 56", M, 1.8), ("dot", 13, 51, 1.3)]
D["phone"] = [("glass", rect(16, 4, 32, 56)), ("tube", rect(16, 4, 32, 56)), ("acc", rect(20, 12, 24, 38), I, 1.2),
              ("lit", rect(28, 54, 8, 2.4), M), ("dot", 32, 8, 1.2)]
D["picture"] = [("glass", rect(6, 10, 52, 44)), ("tube", rect(6, 10, 52, 44)), ("acc", "M6 46 L20 30 L32 42 L40 34 L58 50", M, 2.4),
                ("lit", circ(42, 22, 4.5), GOLD)]
D["play"] = [("glass", circ(32, 32, 25)), ("ring", 32, 32, 25), ("tube", "M26 18 L46 32 L26 46 Z"), ("lit", "M29 26 L38 32 L29 38 Z", M)]
D["power"] = [("glass", circ(32, 34, 22)), ("tube", arc(32, 34, 22, -60, 240)), ("acc", "M32 6 V30", M, 3.2), ("dot", 32, 6, 1.6)]
D["printer"] = [("acc", "M18 22 V6 H46 V22", I, 1.8), ("glass", "M6 22 H58 V46 H6 Z"), ("tube", "M6 22 H58 V46 H48 M16 46 H6 V22"),
                ("acc", rect(16, 36, 32, 22), M, 2.0), ("lit", circ(51, 29, 2), GREEN)]
D["pulse"] = [("glass", rect(5, 10, 54, 44)), ("tube", rect(5, 10, 54, 44)),
              ("acc", "M8 34 H18 L23 20 L32 48 L38 30 L42 34 H56", GREEN, 2.4), ("dot", 23, 20, 1.3)]
D["ruler"] = [("glass", "M6 58 V6 L58 58 Z"), ("tube", "M6 58 V6 L58 58 Z M16 48 V30 L34 48 Z"),
              ("acc", " ".join(f"M6 {y} H{12 if y % 10 else 15}" for y in range(14, 56, 5)), I, 1.2)]
D["search"] = [("glass", circ(26, 26, 18)), ("ring", 26, 26, 18), ("tube", "M39 39 L58 58"),
               ("acc", arc(26, 26, 12, 200, 260), I, 1.8), ("lit", spark(50, 12, 6), M)]
D["server"] = [("glass", rect(10, 6, 44, 14) + " " + rect(10, 25, 44, 14) + " " + rect(10, 44, 44, 14)),
               ("tube", rect(10, 6, 44, 14) + " " + rect(10, 25, 44, 14) + " " + rect(10, 44, 44, 14)),
               ("acc", "M30 13 H46 M30 32 H46 M30 51 H46", I, 1.2),
               ("lit", circ(17, 13, 2), GREEN), ("lit", circ(17, 32, 2), CY), ("lit", circ(17, 51, 2), M)]
D["share"] = [("tube", "M18 30 L42 18 M18 34 L42 46"), ("glass", circ(14, 32, 8) + " " + circ(46, 15, 8) + " " + circ(46, 49, 8)),
              ("ring", 14, 32, 8), ("ring", 46, 15, 8), ("accring", 46, 49, 8, M), ("lit", circ(46, 49, 3), M), ("dot", 14, 32, 1.5), ("dot", 46, 15, 1.5)]
D["shield"] = [("glass", "M32 4 L54 12 V30 C54 44 44 54 32 60 C20 54 10 44 10 30 V12 Z"), ("tube", "M32 4 L54 12 V30 C54 44 44 54 32 60 C20 54 10 44 10 30 V12 Z"),
               ("acc", "M21 31 L29 39 L44 23", GREEN, 3.0), ("dot", 32, 10, 1.2)]
D["sparkle"] = [("glass", spark(30, 32, 24)), ("tube", spark(30, 32, 24)), ("lit", spark(52, 12, 7), M), ("lit", spark(52, 52, 4.5), GOLD), ("dot", 30, 32, 2)]
D["speaker"] = [("glass", "M8 24 H20 L34 12 V52 L20 40 H8 Z"), ("tube", "M8 24 H20 L34 12 V52 L20 40 H8 Z"),
                ("acc", arc(34, 32, 10, -50, 50) + " " + arc(34, 32, 19, -50, 50), M, 2.2), ("acc", arc(34, 32, 27, -40, 40), I, 1.2)]
D["spell"] = [("tube", "M6 42 L16 14 L26 42 M10 32 H22"), ("acc", "M32 14 V42 M32 14 H40 C46 14 46 27 40 27 H32 M40 27 C47 27 47 42 40 42 H32", I, 1.8),
              ("acc", "M36 52 L42 58 L58 40", GREEN, 2.8)]
D["star"] = [("glass", star(32, 33, 27, 11)), ("tube", star(32, 33, 27, 11)), ("lit", star(32, 34, 9, 4), GOLD), ("dot", 32, 8, 1.3)]
D["terminal"] = [("glass", rect(6, 10, 52, 44)), ("tube", rect(6, 10, 52, 44) + " M6 18 H58"), ("dot", 11, 14, 1.1), ("dot", 16, 14, 1.1),
                 ("acc", "M13 26 L21 32 L13 38", GREEN), ("lit", rect(25, 35, 9, 4), M), ("acc", "M13 46 H30 M34 46 H44", CY, 1.6)]
D["tor"] = [("glass", circ(32, 36, 22)), ("ring", 32, 36, 22), ("accring", 32, 36, 14, M), ("accring", 32, 36, 6.5, I),
            ("acc", "M32 14 C32 8 36 4 44 4 C42 8 38 10 34 10", GREEN, 2.0), ("dot", 32, 36, 1.6)]
D["touchpad"] = [("glass", rect(6, 8, 52, 48)), ("tube", rect(6, 8, 52, 48) + " M6 44 H58 M32 44 V56"),
                 ("acc", "M16 34 C22 22 32 30 40 18", M, 1.8), ("lit", circ(40, 18, 3), M)]
D["updown"] = [("tube", "M20 8 V54 M10 44 L20 56 L30 44"), ("acc", "M44 56 V10 M34 20 L44 8 L54 20", M, 2.6), ("dot", 20, 8, 1.4), ("dot", 44, 56, 1.4)]
D["users"] = [("glass", circ(24, 20, 9) + " M8 54 C8 36 40 36 40 54 Z"), ("ring", 24, 20, 9), ("tube", "M8 54 C8 36 40 36 40 54"),
              ("acc", arc(44, 22, 7, -110, 110) + " M46 38 C54 39 58 45 58 52", M, 2.0)]
D["vnc"] = [("glass", rect(4, 6, 32, 24)), ("tube", rect(4, 6, 32, 24)), ("acc", rect(28, 34, 32, 24), I, 1.8),
            ("acc", "M44 30 V18 H36", M, 2.0), ("lit", circ(44, 30, 2.4), M)]
D["vpn"] = [("glass", "M32 4 L54 12 V30 C54 44 44 54 32 60 C20 54 10 44 10 30 V12 Z"), ("tube", "M32 4 L54 12 V30 C54 44 44 54 32 60 C20 54 10 44 10 30 V12 Z"),
            ("lit", circ(32, 27, 5), M), ("acc", "M32 32 V44", M, 3.0), ("acc", arc(32, 30, 15, 200, 340), I, 1.2)]
D["webcam"] = [("glass", circ(32, 26, 19)), ("ring", 32, 26, 19), ("accring", 32, 26, 9, I), ("lit", circ(32, 26, 5), "#1d99f3"),
               ("tube", "M32 45 V54 M20 58 H44"), ("lit", circ(47, 14, 2), RED), ("dot", 30, 24, 1.3)]
D["wifi"] = [("tube", arc(32, 50, 40, 225, 315) + " " + arc(32, 50, 28, 225, 315)), ("acc", arc(32, 50, 16, 225, 315), M, 2.8), ("lit", circ(32, 50, 4), M)]
D["window"] = [("glass", rect(5, 9, 54, 46)), ("tube", rect(5, 9, 54, 46)), ("acc", "M5 19 H59", I, 1.6),
               ("lit", circ(11, 14, 1.8), M), ("lit", circ(17, 14, 1.8), GOLD), ("lit", circ(23, 14, 1.8), GREEN), ("acc", "M13 29 H41 M13 36 H33", I, 1.2)]
# device-only symbols
D["camera"] = [("glass", "M6 20 H18 L23 12 H41 L46 20 H58 V54 H6 Z"), ("tube", "M6 20 H18 L23 12 H41 L46 20 H58 V54 H6 Z"),
               ("ring", 32, 36, 12), ("accring", 32, 36, 6, M), ("lit", rect(49, 25, 5, 3), GOLD)]
D["disc"] = [("glass", circ(32, 32, 26)), ("ring", 32, 32, 26), ("accring", 32, 32, 7, I),
             ("acc", arc(32, 32, 18, 200, 250), M, 2.0), ("acc", arc(32, 32, 18, 20, 70), CY, 2.0), ("dot", 32, 32, 2)]
D["headphones"] = [("tube", "M10 40 V32 C10 6 54 6 54 32 V40"), ("glass", rect(6, 36, 12, 20) + " " + rect(46, 36, 12, 20)),
                   ("tube", rect(6, 36, 12, 20) + " " + rect(46, 36, 12, 20)), ("acc", arc(32, 46, 9, 225, 315) + " " + arc(32, 46, 15, 230, 310), M, 1.8)]
D["sd"] = [("glass", "M14 4 H40 L50 14 V60 H14 Z"), ("tube", "M14 4 H40 L50 14 V60 H14 Z"),
           ("lit", rect(19, 8, 4, 10), GOLD), ("lit", rect(26, 8, 4, 10), GOLD), ("lit", rect(33, 8, 4, 10), GOLD), ("acc", "M20 40 H44 M20 46 H36", I, 1.4)]
D["usb"] = [("acc", rect(22, 4, 20, 16), I, 2.0), ("lit", rect(27, 9, 4, 4), M), ("lit", rect(34, 9, 4, 4), M),
            ("glass", "M16 20 H48 V50 C48 56 42 60 32 60 C22 60 16 56 16 50 Z"), ("tube", "M16 20 H48 V50 C48 56 42 60 32 60 C22 60 16 56 16 50 Z"),
            ("lit", circ(32, 44, 2.2), GREEN)]


def monogram(label):
    """Detail for monogram apps: neon lettering on a baseline with sparks."""
    return [("acc", "M10 50 H54", M, 1.8), ("dot", 8, 50, 1.4), ("dot", 56, 50, 1.4), ("lit", spark(54, 12, 5), "#ffd23f")]

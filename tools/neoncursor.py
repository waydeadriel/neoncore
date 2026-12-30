#!/usr/bin/env python3
"""Recolor an Xcursor theme into a NeonCore one: dark fill, cyan edge, soft cyan glow.

usage: neoncursor.py SRC_THEME_DIR DST_THEME_DIR NAME
"""
import os, shutil, struct, sys
from PIL import Image, ImageFilter, ImageChops, ImageMath

SRC, DST, NAME = sys.argv[1], sys.argv[2], sys.argv[3]
FILL = (8, 12, 26)
EDGE = (0, 229, 255)
IMG_TYPE = 0xFFFD0002


def read_xcursor(data):
    magic, hsize, ver, ntoc = struct.unpack_from("<4sIII", data, 0)
    assert magic == b"Xcur"
    toc = [struct.unpack_from("<III", data, hsize + i * 12) for i in range(ntoc)]
    imgs = []
    for typ, sub, pos in toc:
        if typ != IMG_TYPE:
            continue
        _, _, _, _, w, h, xh, yh, delay = struct.unpack_from("<IIIIIIIII", data, pos)
        px = data[pos + 36: pos + 36 + w * h * 4]
        im = Image.frombuffer("RGBA", (w, h), px, "raw", "BGRA", 0, 1).copy()
        imgs.append(dict(size=sub, img=im, xhot=xh, yhot=yh, delay=delay))
    return imgs


def write_xcursor(imgs):
    n = len(imgs)
    hsize = 16
    out = bytearray(struct.pack("<4sIII", b"Xcur", hsize, 0x10000, n))
    pos = hsize + n * 12
    chunks = []
    for c in imgs:
        w, h = c["img"].size
        out += struct.pack("<III", IMG_TYPE, c["size"], pos)
        body = struct.pack("<IIIIIIIII", 36, IMG_TYPE, c["size"], 1, w, h, c["xhot"], c["yhot"], c["delay"])
        body += c["img"].tobytes("raw", "BGRA")
        chunks.append(body)
        pos += len(body)
    for b in chunks:
        out += b
    return bytes(out)


def recolor(im):
    """im holds premultiplied pixels. Map gray level (fill->outline) onto FILL->EDGE, add a glow."""
    r, g, b, a = im.split()
    lum = ImageChops.add(ImageChops.add(r.point(lambda v: v // 3), g.point(lambda v: v // 3)), b.point(lambda v: v // 3))
    # t = unpremultiplied brightness 0..255
    t = ImageMath.lambda_eval(lambda e: e["convert"](e["min"](e["lum"] * 255 / e["max"](e["a"], 1), 255), "L"), lum=lum, a=a)
    chans = [t.point(lambda v, k=k: int(FILL[k] + (EDGE[k] - FILL[k]) * v / 255)) for k in range(3)]
    out = Image.merge("RGBA", (*chans, a))
    # glow from the bright outline only
    edge = ImageChops.multiply(t.point(lambda v: 255 if v > 140 else 0), a)
    w = im.size[0]
    glow_a = edge.filter(ImageFilter.GaussianBlur(max(1.0, w / 24))).point(lambda v: min(255, int(v * 1.5)))
    glow = Image.new("RGBA", im.size, (*EDGE, 0))
    glow.putalpha(glow_a)
    glow.alpha_composite(out)
    # back to premultiplied
    gr, gg, gb, ga = glow.split()
    return Image.merge("RGBA", (ImageChops.multiply(gr, ga), ImageChops.multiply(gg, ga), ImageChops.multiply(gb, ga), ga))


def main():
    if os.path.exists(DST):
        shutil.rmtree(DST)
    shutil.copytree(SRC, DST, symlinks=True)
    cdir = os.path.join(DST, "cursors")
    files = [f for f in os.listdir(cdir) if not os.path.islink(os.path.join(cdir, f))]
    for i, f in enumerate(sorted(files)):
        p = os.path.join(cdir, f)
        with open(p, "rb") as fh:
            data = fh.read()
        try:
            imgs = read_xcursor(data)
        except AssertionError:
            continue
        for c in imgs:
            c["img"] = recolor(c["img"])
        with open(p, "wb") as fh:
            fh.write(write_xcursor(imgs))
        print(f"[{i + 1}/{len(files)}] {f}", flush=True)
    for meta in ("index.theme", "cursor.theme"):
        p = os.path.join(DST, meta)
        if os.path.exists(p):
            txt = open(p).read()
            lines = []
            for line in txt.splitlines():
                if line.startswith("Name="):
                    line = "Name=" + NAME
                elif line.startswith("Comment="):
                    line = "Comment=Neon cyan cursor recolored from Bibata Modern"
                elif line.startswith("Inherits=") and meta == "cursor.theme":
                    line = "Inherits=" + NAME
                lines.append(line)
            open(p, "w").write("\n".join(lines) + "\n")


main()

"""Equirectangular holo-earth texture: dark ocean, tinted land, cyan dot grid on land, thin coastline."""
import json, sys
from PIL import Image, ImageDraw, ImageFilter
src, out = sys.argv[1], sys.argv[2]
W, H = 2048, 1024
def xy(lon, lat): return ((lon + 180) / 360 * W, (90 - lat) / 180 * H)
mask = Image.new("L", (W, H), 0); md = ImageDraw.Draw(mask)
coast = Image.new("L", (W, H), 0); cd = ImageDraw.Draw(coast)
for f in json.load(open(src))["features"]:
    g = f["geometry"]
    polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
    for poly in polys:
        for k, ring in enumerate(poly):
            pts = [xy(*p) for p in ring]
            md.polygon(pts, fill=255 if k == 0 else 0)
            cd.line(pts + [pts[0]], fill=255, width=2)
img = Image.new("RGB", (W, H), (5, 22, 56))
# ocean: faint latitude banding
od = ImageDraw.Draw(img)
for y in range(0, H, 2):
    t = abs(y - H / 2) / (H / 2)
    c = int(56 - 18 * t)
    od.line([(0, y), (W, y + 1)], fill=(5, 22 + int(8 * (1 - t)), c))
land = Image.new("RGB", (W, H), (22, 96, 190))
img.paste(land, (0, 0), mask)
# dot grid on land
dots = Image.new("L", (W, H), 0); dd = ImageDraw.Draw(dots)
S, R = 7, 1.9
m = mask.load()
for y in range(S // 2, H, S):
    for x in range(S // 2 + (S // 2 if (y // S) % 2 else 0), W, S):
        if m[x, y] > 128: dd.ellipse([x - R, y - R, x + R, y + R], fill=255)
img.paste(Image.new("RGB", (W, H), (150, 232, 255)), (0, 0), dots)
glow = coast.filter(ImageFilter.GaussianBlur(3))
img.paste(Image.new("RGB", (W, H), (90, 200, 255)), (0, 0), glow.point(lambda v: int(v * 0.6)))
img.paste(Image.new("RGB", (W, H), (190, 240, 255)), (0, 0), coast)
img.save(out)
print("texture", out)

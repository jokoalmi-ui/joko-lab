#!/usr/bin/env python3
"""Recorte v5 (clamp bajo la base) — antes v4: banda del frasco + fondo de estudio 246 (Selfridges 2000x2000).
Sin sombra de suelo (la sombra queda FUERA de la banda -> alfa 0).
Banda 4 px alfa gradual, descontaminacion del blanco, GaussianBlur 1.8. Sin Min/MaxFilter."""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageStat

src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
w, h = im.size
px = im.load()


def L(p):
    return (p[0] * 299 + p[1] * 587 + p[2] * 114) // 1000


# 1. bbox del frasco (ignora sombra suave)
xs, ys = [], []
for y in range(0, h, 2):
    for x in range(0, w, 2):
        if L(px[x, y]) < 190:
            xs.append(x)
            ys.append(y)
bb = (min(xs), min(ys), max(xs) + 1, max(ys) + 1)
mx, my = 12, 12
band = (max(0, bb[0] - mx), max(0, bb[1] - my), min(w, bb[2] + mx), min(h, bb[3] + my))
bw, bh = band[2] - band[0], band[3] - band[1]
work = im.crop(band)

# 2. referencia de fondo (esquinas del recorte)
corners = [work.getpixel((3, 3)), work.getpixel((bw - 4, 3)), work.getpixel((3, bh - 4)), work.getpixel((bw - 4, bh - 4))]
bg = tuple(int(sum(c[i] for c in corners) / 4) for i in range(3))
bgl = L(bg)

# 3. flood fill del fondo exterior dentro de la banda
mark = work.copy()
d = ImageDraw.Draw(mark)
for pt in [(0, 0), (bw - 1, 0), (0, bh - 1), (bw - 1, bh - 1)]:
    if mark.getpixel(pt) != (255, 0, 255):
        ImageDraw.floodfill(mark, pt, (255, 0, 255), thresh=12)

mk = mark.load()
wp = work.load()
alpha = Image.new("L", (bw, bh), 255)
ap = alpha.load()
for y in range(bh):
    for x in range(bw):
        if mk[x, y] == (255, 0, 255):
            ap[x, y] = 0
        else:
            l = L(wp[x, y])
            if l > bgl - 55:
                ap[x, y] = int(max(0, min(255, (bgl - l) * 255 / 55)))
            else:
                ap[x, y] = 255

# 3b. CLAMP: fuera del cuerpo del frasco -> alfa 0 (mata la sombra de suelo y la lateral)
bx0, bx1 = bb[0] - band[0] - 2, bb[2] - band[0] + 2
by1 = bb[3] - band[1]
for y in range(bh):
    for x in range(bw):
        if x < bx0 or x > bx1 or y > by1:
            ap[x, y] = 0

# 4. descontaminacion del fondo en semitransparentes
outim = work.copy()
op = outim.load()
for y in range(bh):
    for x in range(bw):
        a = ap[x, y]
        if 0 < a < 255:
            f = a / 255.0
            r, g, b = wp[x, y]
            op[x, y] = (
                int(max(0, min(255, (r - bg[0] * (1 - f)) / f))),
                int(max(0, min(255, (g - bg[1] * (1 - f)) / f))),
                int(max(0, min(255, (b - bg[2] * (1 - f)) / f))),
            )

alpha = alpha.filter(ImageFilter.GaussianBlur(1.8))
outim.putalpha(alpha)

# 5. recorte con aire
ob = alpha.point(lambda p: 255 if p > 8 else 0).getbbox()
air = 24
box = (max(0, ob[0] - air), max(0, ob[1] - air), min(bw, ob[2] + air), min(bh, ob[3] + air))
outim = outim.crop(box)
outim.save(out)

a2 = outim.split()[3]
hist = a2.histogram()
semis = sum(hist[1:250])
tot = sum(hist[1:])
print("bg_ref L=%d  bbox_frasco=%s (%dx%d)  banda=%dx%d" % (bgl, bb, bb[2] - bb[0], bb[3] - bb[1], bw, bh))
print("guardado", out, outim.size, "| alfa semitransparente %.1f%% del objeto" % (100 * semis / max(1, tot)))

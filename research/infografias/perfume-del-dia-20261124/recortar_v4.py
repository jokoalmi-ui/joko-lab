#!/usr/bin/env python3
"""Recorte v4 para frascos CLAROS (plateado/blanco) sobre blanco puro.
El flood-fill desde las 4 esquinas da la silueta; NO se usa umbral de luminancia
(el frasco plateado tiene L>200 y se volveria translucido: fallo medido con v3,
alfa semitransparente 64,2%). Alfa binario + rampa de 1,2 px en el borde +
descontaminacion del blanco solo en la banda de borde.
"""
import sys
from PIL import Image, ImageDraw, ImageFilter

src, out = sys.argv[1], sys.argv[2]
thresh = int(sys.argv[3]) if len(sys.argv) > 3 else 12
im = Image.open(src).convert("RGB")
w, h = im.size

mark = im.copy()
for pt in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
    if mark.getpixel(pt) != (255, 0, 255):
        ImageDraw.floodfill(mark, pt, (255, 0, 255), thresh=thresh)

mk = mark.load()
alpha = Image.new("L", (w, h), 255)
ap = alpha.load()
for y in range(h):
    for x in range(w):
        if mk[x, y] == (255, 0, 255):
            ap[x, y] = 0

# rampa suave en el borde (sin MinFilter/MaxFilter)
alpha = alpha.filter(ImageFilter.GaussianBlur(1.2))

# descontaminacion del blanco en la banda semitransparente
rgb = im.load()
outim = im.copy()
op = outim.load()
ap = alpha.load()
for y in range(h):
    for x in range(w):
        a = ap[x, y]
        if 0 < a < 255:
            f = a / 255.0
            r, g, b = rgb[x, y]
            op[x, y] = (
                int(max(0, min(255, (r - 255 * (1 - f)) / f))),
                int(max(0, min(255, (g - 255 * (1 - f)) / f))),
                int(max(0, min(255, (b - 255 * (1 - f)) / f))),
            )
outim.putalpha(alpha)

bb = alpha.point(lambda p: 255 if p > 8 else 0).getbbox()
mx, my = 18, 18
box = (max(0, bb[0] - mx), max(0, bb[1] - my), min(w, bb[2] + mx), min(h, bb[3] + my))
outim = outim.crop(box)
outim.save(out)
print("bbox origen", bb, "-> guardado", out, outim.size)

a2 = outim.split()[3]
hist = a2.histogram()
semis = sum(hist[1:250])
tot = sum(hist[1:])
print("alfa semitransparente %.1f%% del objeto" % (100 * semis / max(1, tot)))
op2 = outim.load()
ow, oh = outim.size
# opacidad en el centro del frasco y en las esquinas del recorte
print("alpha centro", op2[ow // 2, oh // 2][3], "esquinas", op2[2, 2][3], op2[ow - 3, 2][3], op2[2, oh - 3][3], op2[ow - 3, oh - 3][3])
# residuo de fondo: pixeles opacos casi blancos (L>240) fuera del 10% central
g = outim.convert("L").load()
res = sum(1 for y in range(oh) for x in range(ow) if op2[x, y][3] > 200 and g[x, y] > 240)
print("opacos L>240: %.2f%% del recorte" % (100 * res / (ow * oh)))

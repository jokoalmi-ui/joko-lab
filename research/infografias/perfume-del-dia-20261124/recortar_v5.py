#!/usr/bin/env python3
"""Recorte v5 para frascos CLAROS sobre blanco puro.
v4 dejaba el filo del propio packshot (cristal/plateado a L~250) OPACO y pegado a la
silueta: el gate A5 midio delta L +46,2 con 84,3 % de filo visible (halo claro).
v5 anade, sobre v4: (1) erosion de 1 px de la silueta para eliminar el canto blanco del
packshot; (2) descontaminacion del blanco tambien en el anillo interior de 2 px
(opacos que aun arrastran blanco del fondo), con factor progresivo 0,80/0,92.
Sin MinFilter/MaxFilter (fabricaban dentado).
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
A = bytearray(w * h)
for y in range(h):
    row = y * w
    for x in range(w):
        A[row + x] = 0 if mk[x, y] == (255, 0, 255) else 255

# erosion 1 px (simultanea): quita el canto blanco del packshot
E = bytearray(A)
for y in range(1, h - 1):
    row = y * w
    for x in range(1, w - 1):
        i = row + x
        if A[i] and (not A[i - 1] or not A[i + 1] or not A[i - w] or not A[i + w]):
            E[i] = 0

alpha = Image.frombytes("L", (w, h), bytes(E)).filter(ImageFilter.GaussianBlur(1.4))

rgb = im.load()
outim = im.copy()
op = outim.load()
ap = alpha.load()
a2 = bytearray(alpha.tobytes())

# anillo interior de 2 px (opacos pegados al borde de la silueta erosionada)
ring = {}
for y in range(1, h - 1):
    row = y * w
    for x in range(1, w - 1):
        i = row + x
        if a2[i] < 250:
            continue
        d = 99
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if a2[i + dx + dy * w] < 16:
                d = 1
                break
        if d == 99:
            for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
                if a2[i + dx + dy * w] < 16:
                    d = 2
                    break
        if d < 99:
            ring[i] = 0.80 if d == 1 else 0.92

for y in range(h):
    for x in range(w):
        i = y * w + x
        a = ap[x, y]
        r, g, b = rgb[x, y]
        if 0 < a < 255:
            f = a / 255.0
            op[x, y] = (
                int(max(0, min(255, (r - 255 * (1 - f)) / f))),
                int(max(0, min(255, (g - 255 * (1 - f)) / f))),
                int(max(0, min(255, (b - 255 * (1 - f)) / f))),
            )
        elif i in ring:
            f = ring[i]
            op[x, y] = (int(r * f), int(g * f), int(b * f))
outim.putalpha(alpha)

bb = alpha.point(lambda p: 255 if p > 8 else 0).getbbox()
mx, my = 18, 18
box = (max(0, bb[0] - mx), max(0, bb[1] - my), min(w, bb[2] + mx), min(h, bb[3] + my))
outim = outim.crop(box)
outim.save(out)

a3 = outim.split()[3]
hist = a3.histogram()
semis = sum(hist[1:250])
tot = sum(hist[1:])
print("bbox origen", bb, "-> guardado", out, outim.size)
print("alfa semitransparente %.1f%% del objeto" % (100 * semis / max(1, tot)))
print("anillo tratado %d px" % len(ring))

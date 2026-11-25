#!/usr/bin/env python3
"""Recorte de Cuir-Curcuma (pack_A_oficial.png, RGBA) -> cuir_figura.png
Metodo 16-nov-2026 (Jubilation, cristal claro): el filo del cristal viene casi
blanco; alfa duro deja halo. Aqui el PNG YA trae alfa, asi que:
 1) descontaminacion del blanco en los semitransparentes (unpremultiply sobre 255)
 2) rampa de alfa suave (clip) para quitar el canto duro
 3) GaussianBlur 1.8 del alfa (nunca MinFilter/MaxFilter)
 4) recorte a bbox + margen de aire
Sin numpy: PIL puro.
"""
from PIL import Image, ImageFilter

SRC = "pack/pack_A_oficial.png"
OUT = "cuir_figura.png"
MARGIN = 46

im = Image.open(SRC).convert("RGBA")
im = im.crop((632 - MARGIN, 368 - MARGIN, 1384 + MARGIN, 1632 + MARGIN))
W, H = im.size
px = im.load()

soft = 0
grey = 0
for y in range(H):
    for x in range(W):
        r, g, b, a = px[x, y]
        if a == 0:
            continue
        if a < 250:
            soft += 1
            # unpremultiply sobre blanco: c = (c - (1-t)*255)/t
            t = a / 255.0
            inv = (1.0 - t) * 255.0
            r = max(0, min(255, int(round((r - inv) / t))))
            g = max(0, min(255, int(round((g - inv) / t))))
            b = max(0, min(255, int(round((b - inv) / t))))
            # rampa: apenas tocamos el alfa ya existente, solo el canto mas flojo
            na = int(round(255 * min(1.0, max(0.0, (a - 18) / 237.0))))
            px[x, y] = (r, g, b, na)
            if na < 250:
                grey += 1

# suavizado del alfa (1.8 px) conservando el RGB
alpha = im.getchannel("A").filter(ImageFilter.GaussianBlur(1.8))
im.putalpha(alpha)

vis = im.getbbox()
print(f"figura {im.size} bbox {vis} semitransparentes {soft} suavizados {grey}")
im.save(OUT, "PNG", optimize=True)
print("OK", OUT)

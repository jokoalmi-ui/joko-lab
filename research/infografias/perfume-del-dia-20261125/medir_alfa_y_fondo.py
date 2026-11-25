#!/usr/bin/env python3
"""Mide el alfa dentro del cuerpo del frasco y prepara el fondo oscurecido."""
from PIL import Image, ImageStat

im = Image.open("pack/pack_A_oficial.png").convert("RGBA")
a = im.getchannel("A")
for name, box in {
    "cuerpo (700-1300, 1150-1500)": (700, 1150, 1300, 1500),
    "lateral izq (660-760)": (660, 1150, 760, 1500),
    "lateral der (1265-1370)": (1265, 1150, 1370, 1500),
    "tapon (900-1120, 380-620)": (900, 380, 1120, 620),
    "etiqueta (760-1260, 900-1250)": (760, 900, 1120, 1250),
}.items():
    st = ImageStat.Stat(a.crop(box))
    print(f"alfa {name}: media {st.mean[0]:.1f}")

# fondo: v3 oscurecido 25 % (gain 0.75)
f = Image.open("cuir_fondo_v3.png").convert("RGB")
g = 0.75
f = f.point(lambda v: int(round(v * g)))
f.save("cuir_fondo_v3_d75.png", "PNG", optimize=True)
st = ImageStat.Stat(f.crop((360, 260, 680, 820)).convert("L"))
print(f"fondo d75 centro: media {st.mean[0]:.1f} desv {st.stddev[0]:.1f}")
st = ImageStat.Stat(f.convert("L"))
print(f"fondo d75 global: media {st.mean[0]:.1f}")

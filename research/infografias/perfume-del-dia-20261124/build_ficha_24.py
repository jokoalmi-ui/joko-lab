#!/usr/bin/env python3
"""Genera ficha_20261124.html (Lavish, Boadicea the Victorious) desde la ficha del 23-11.
Sustituciones fail-closed: cada patron debe aparecer EXACTAMENTE una vez.
No-retrofit: escribe fichero NUEVO, no toca la ficha del 23."""
import sys, pathlib

BASE = pathlib.Path.home() / "joko-lab/research/infografias/perfume-del-dia-20261123/ficha_20261123.html"
OUT = pathlib.Path.home() / "joko-lab/research/infografias/perfume-del-dia-20261124/ficha_20261124.html"
CSS = pathlib.Path.home() / ".hermes/skills/joko-lab/perfume-del-dia/templates/norma-legibilidad-v8.css"

html = BASE.read_text(encoding="utf-8")

REPL = [
    # assets
    ("background:url('x_for_men_fondo.png')", "background:url('lavish_fondo.png')"),
    ('<img class="frasco-figura" src="x_for_men_figura.png" alt="X for Men Clive Christian">',
     '<img class="frasco-figura" src="lavish_figura.png" alt="Lavish Boadicea the Victorious">'),
    ('<div class="reflejo"><img src="x_for_men_figura.png" alt=""></div>',
     '<div class="reflejo"><img src="lavish_figura.png" alt=""></div>'),
    # fecha / sello
    ('<div class="fecha-sep">LUNES · 23 NOVIEMBRE 2026</div>',
     '<div class="fecha-sep">MARTES · 24 NOVIEMBRE 2026</div>'),
    # hero texto
    ('<div class="casa">Clive Christian</div>', '<div class="casa">Boadicea the Victorious</div>'),
    ('<h1>X for Men</h1>', '<h1>Lavish</h1>'),
    ('<div class="sub">canela fría y musgo de roble</div>', '<div class="sub">limón, vetiver y nuez moscada</div>'),
    ('<div class="dh"><b>2001</b><span class="sep">·</span>Eau de Parfum (20 %)<span class="sep">·</span>Masculino<span class="sep">·</span>Oriental fougère</div>',
     '<div class="dh"><b>2019</b><span class="sep">·</span>Eau de Parfum<span class="sep">·</span>Unisex<span class="sep">·</span>Oriental especiada</div>'),
    ('<div class="dh">Perfumista: <b>Geza Schoen</b><span class="f">Fragrantica · Provenzano lo disputa</span></div>',
     '<div class="dh">Perfumista: <b>no revelado</b><span class="f">la casa no lo publica</span></div>'),
    ('<div class="dh">Longevidad <b>~10 h</b><span class="sep">·</span>Estela <b>intensa</b><span class="sep">·</span><b>565 €</b> / 100 ml<span class="f">eu.clivechristian.com · consultado 22-11-2026 · 50 ml: 360 € · ficha 23-11-2026</span></div>',
     '<div class="dh">Longevidad <b>~9 h</b><span class="sep">·</span>Estela <b>intensa</b><span class="sep">·</span><b>445,00 €</b> / 100 ml · <span class="f">ficha 24-11-2026 · perfumerialaura.com (consultado 23-11-2026) · oficial £370 boadiceaperfume.com</span></div>'),
    ('<span class="r-num">4,32</span>', '<span class="r-num">4,41</span>'),
    ('<span class="r-meta">≈1.900 votos · Fragrantica · consultado 22-11-2026</span>',
     '<span class="r-meta">173 votos · Fragrantica · consultado 23-11-2026</span>'),
    # piramide (JS capas)
    ("c1:'SALIDA', txt:'RUIBARBO · PIÑA · BERGAMOTA'", "c1:'SALIDA', txt:'LIMÓN · BERGAMOTA'"),
    ("c1:'CORAZÓN', txt:'IRIS · PAPRIKA · JASMÍN'", "c1:'CORAZÓN', txt:'NARANJA · NUEZ MOSCADA · ROSA'"),
    ("c1:'FONDO', txt:'CEDRO · CANELA · MUSGO · ÁMBAR'", "c1:'FONDO', txt:'VETIVER · SÁNDALO · CEDRO · ÁMBAR'"),
    # leyenda piramide
    ('<span class="not">ruibarbo, piña y bergamota</span>', '<span class="not">limón y bergamota — cítrico brillante</span>'),
    ('<span class="not">iris, paprika y jazmín — especiado seco</span>', '<span class="not">naranja, nuez moscada y rosa</span>'),
    ('<span class="not">cedro, canela, musgo de roble, ámbar, vetiver y vainilla</span>',
     '<span class="not">vetiver, sándalo, cedro, ámbar y pachulí</span>'),
    ('Pirámide: Fragrantica + web oficial · consultado 22-11-2026',
     'Pirámide: web oficial + Fragrantica · consultado 23-11-2026'),
    # inspiracion
    ('<p>Clive Christian presentó X for Men en 2001 dentro de la Original Collection, con una concentración del 20 % —más alta que un EDP corriente— y 178 ingredientes, según declara la propia casa. El relato oficial lo llama «el perfume masculino de la pareja perfecta» y lo ata a la historia de Marco Antonio y Cleopatra; la casa destaca cardamomo, jengibre, mantequilla de iris, jazmín y un fondo de musgo de roble, vetiver y vainilla sobre la canela. La pirámide que publica Fragrantica abre con ruibarbo, piña y bergamota, sigue con iris, paprika y jazmín, y cierra en cedro, canela, musgo, ámbar, vetiver, estirax y labdanum. La comunidad lo lee como un especiado seco: canela sin azúcar, bastante musgo y un aire amargo y fresco.</p>',
     '<p>Boadicea the Victorious es una casa británica de perfumería de autor, reconocible por sus frascos-escudo de estaño con nudo celta. Lavish figura en Fragrantica como lanzamiento de 2019 —Parfumo fecha en 2016 la edición Pewter, discrepancia que se declara— y la casa lo describe como un aroma construido sobre maderas, musgo y vetiver, no sobre lo dulce. La pirámide oficial abre con limón y bergamota, sigue con naranja, nuez moscada y rosa, y cierra en ámbar, cedro, sándalo, vetiver y pachulí. La comunidad lo lee como un cítrico-amaderado sobrio: el limón aguanta el tipo y el vetiver aparece seco, con la nuez moscada templando el conjunto.</p>'),
    ('— clivechristian.com [traducido] + Fragrantica · consultado 22-11-2026',
     '— boadiceaperfume.com [traducido] + Fragrantica + Parfumo · consultado 23-11-2026'),
    # alternativas
    ('<div class="alt-item"><span class="alt-n">Reckless</span><span class="alt-casa">Roja Parfums · 2010</span><span class="alt-rt">4,5/5 · Silloria</span><span class="alt-motivo">85 % match · más cálido y dulce</span></div>',
     '<div class="alt-item"><span class="alt-n">Grey Vetiver</span><span class="alt-casa">Tom Ford · 2009</span><span class="alt-rt">4,25/5</span><span class="alt-motivo">vetiver seco y cítrico · 8.837 votos</span></div>'),
    ('<div class="alt-item"><span class="alt-n">Monarch</span><span class="alt-casa">Vertus · 2017</span><span class="alt-rt">4,4/5 · Silloria</span><span class="alt-motivo">75 % match · más resinoso</span></div>',
     '<div class="alt-item"><span class="alt-n">Bois Impérial</span><span class="alt-casa">Essential Parfums · 2020</span><span class="alt-rt">4,16/5</span><span class="alt-motivo">maderas y ambroxan · 17.667 votos</span></div>'),
    ('<div class="alt-item"><span class="alt-n">X Twist Tabac</span><span class="alt-casa">Clive Christian · 2018</span><span class="alt-rt">4,33/5 · Silloria</span><span class="alt-motivo">75 % match · tabaco seco</span></div>',
     '<div class="alt-item"><span class="alt-n">Lunar Vetiver</span><span class="alt-casa">Amouroud · 2018</span><span class="alt-rt">4,40/5</span><span class="alt-motivo">vetiver especiado · 435 votos</span></div>'),
    ('Similitudes: Silloria «reminds me of» + Fragrantica · consultado 22-11-2026',
     'Similitudes: Parfumo «similar fragrances» + Fragrantica (ratings) · consultado 23-11-2026'),
    # cita comunidad
    ('<blockquote>“La canela aquí es una lectura más fría y sin azúcar: conserva el mordiente especiado pero no sus facetas golosas. También noto un incienso notable y bastante musgo de roble, que construyen una composición decididamente amarga, fresca y especiada.”</blockquote>',
     '<blockquote>“Tengo el Grey Vetiver y me parece bastante plano y sin interés; este es cítrico e interesante. Huele bien, sin duda: me lo pongo.”</blockquote>'),
    ('— Foro Basenotes, hilo de X for Men · [traducido] · consultado 22-11-2026',
     '— Fragrantica, reseña de timmybils · [traducido] · consultado 23-11-2026'),
    # pie
    ('<div class="clima">08-18 h: <b>8,8–14,4 °C</b> · media 12,3 · 0 % lluvia<br>amplitud 6,1 °C · banda fresca · especias y musgo para un lunes frío y seco</div>',
     '<div class="clima">08-18 h: <b>10,2–11,5 °C</b> · media 10,9 · 50 % lluvia<br>amplitud 2,8 °C · banda fresca · vetiver y nuez moscada para un martes húmedo</div>'),
    ('<div class="sprays">Sprays: <b>3</b> interior · <b>4</b> exterior<br><span class="donde">cuello y pecho · día fresco y seco · no en cerrado</span><br><span class="caveat-pie">aguanta hasta la noche</span></div>',
     '<div class="sprays">Sprays: <b>3</b> interior · <b>4</b> exterior<br><span class="donde">cuello y pecho · oficina y calle · frío húmedo</span><br><span class="caveat-pie">aguanta la jornada</span></div>'),
]

for old, new in REPL:
    n = html.count(old)
    if n != 1:
        sys.exit(f"ABORTA: patron aparece {n} veces (se esperaba 1): {old[:70]!r}")
    html = html.replace(old, new)

# Norma v8: reinyectar el CSS canónico vigente en el bloque del final del body
css = CSS.read_text(encoding="utf-8")
start = html.index('<style id="norma-sin-cajas-v8">')
end = html.index('</style>', start) + len('</style>')
html = html[:start] + '<style id="norma-sin-cajas-v8">\n' + css + '\n</style>' + html[end:]

OUT.write_text(html, encoding="utf-8")
print(f"OK {OUT} ({len(html)} chars)")

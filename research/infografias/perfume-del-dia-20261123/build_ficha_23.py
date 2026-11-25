#!/usr/bin/env python3
"""Ficha 2026-11-23 · X for Men (Clive Christian).
Sustituciones fail-closed sobre la base del 22-11. No toca la base."""
import re, sys, os

BASE = "/home/jokoalmi/joko-lab/research/infografias/perfume-del-dia-20261122/ficha_20261122.html"
OUT = "/home/jokoalmi/joko-lab/research/infografias/perfume-del-dia-20261123/ficha_20261123.html"

html = open(BASE, encoding="utf-8").read()
REPS = []


def rep(old, new):
    REPS.append((old, new))


# --- assets y fondo
rep("background:url('encre_noire_extreme_fondo.png')", "background:url('x_for_men_fondo.png')")
rep('<div class="reflejo"><img src="encre_noire_extreme_figura.png" alt=""></div>',
    '<div class="reflejo"><img src="x_for_men_figura.png" alt=""></div>')
rep('<img class="frasco-figura" src="encre_noire_extreme_figura.png" alt="Encre Noire a L\'Extreme Lalique">',
    '<img class="frasco-figura" src="x_for_men_figura.png" alt="X for Men Clive Christian">')

# --- hero
rep('<div class="fecha-sep">DOMINGO · 22 NOVIEMBRE 2026</div>',
    '<div class="fecha-sep">LUNES · 23 NOVIEMBRE 2026</div>')
rep('<div class="casa">Lalique</div>', '<div class="casa">Clive Christian</div>')
rep("<h1>Encre Noire à L'Extrême</h1>", "<h1>X for Men</h1>")
rep('<div class="sub">el vetiver que se vuelve tinta</div>',
    '<div class="sub">canela fría y musgo de roble</div>')
rep('<div class="dh"><b>2015</b><span class="sep">·</span>Eau de Parfum<span class="sep">·</span>Masculino<span class="sep">·</span>Amaderada aromática</div>',
    '<div class="dh"><b>2001</b><span class="sep">·</span>Eau de Parfum (20 %)<span class="sep">·</span>Masculino<span class="sep">·</span>Oriental fougère</div>')
rep('<div class="dh">Perfumista: <b>Nathalie Lorson</b></div>',
    '<div class="dh">Perfumista: <b>Geza Schoen</b><span class="f">Fragrantica · Provenzano lo disputa</span></div>')
rep('<div class="dh">Longevidad <b>~7 h</b><span class="sep">·</span>Estela <b>moderada</b><span class="sep">·</span><b>69,98 €</b> / 100 ml<span class="f">Perfumería Laura · consultado 21-11-2026 · ficha 22-11-2026</span></div>',
    '<div class="dh">Longevidad <b>~10 h</b><span class="sep">·</span>Estela <b>intensa</b><span class="sep">·</span><b>565 €</b> / 100 ml<span class="f">eu.clivechristian.com · consultado 22-11-2026 · 50 ml: 360 € · ficha 23-11-2026</span></div>')

# --- rating 4,32
rep('<span class="r-num">4,21</span>', '<span class="r-num">4,32</span>')
rep('<stop offset="21%" stop-color="#c9971c"/><stop offset="21%" stop-color="#d8d4c8"/>',
    '<stop offset="32%" stop-color="#c9971c"/><stop offset="32%" stop-color="#d8d4c8"/>')
rep('<span class="r-meta">8.491 votos · Fragrantica · consultado 21-11-2026</span>',
    '<span class="r-meta">≈1.900 votos · Fragrantica · consultado 22-11-2026</span>')

# --- pirámide (lista)
rep('<span class="not">humo y resina: ciprés, elemí y bergamota</span>',
    '<span class="not">ruibarbo, piña y bergamota</span>')
rep('<span class="not">el alma: dos vetiver, incienso e iris — tinta y ceniza</span>',
    '<span class="not">iris, paprika y jazmín — especiado seco</span>')
rep('<span class="not">el abrigo: sándalo, pachulí y benjuí</span>',
    '<span class="not">cedro, canela, musgo de roble, ámbar, vetiver y vainilla</span>')
rep('Pirámide: Fragrantica + Parfumo · consultado 21-11-2026',
    'Pirámide: Fragrantica + web oficial · consultado 22-11-2026')

# --- pirámide 3D
rep("{ w: 300, f:'#d99c26', t:'#f6cf66', l:'#a57112', c1:'SALIDA', txt:'CIPRÉS · ELEMÍ · BERGAMOTA' }",
    "{ w: 300, f:'#d99c26', t:'#f6cf66', l:'#a57112', c1:'SALIDA', txt:'RUIBARBO · PIÑA · BERGAMOTA' }")
rep("{ w: 420, f:'#177fa3', t:'#4fb6cd', l:'#0f5f7c', c1:'CORAZÓN', txt:'VETIVER HAITÍ · JAVA · INCIENSO' }",
    "{ w: 420, f:'#177fa3', t:'#4fb6cd', l:'#0f5f7c', c1:'CORAZÓN', txt:'IRIS · PAPRIKA · JASMÍN' }")
rep("{ w: 540, f:'#244c63', t:'#4d7f9e', l:'#142f40', c1:'FONDO', txt:'SÁNDALO · PACHULÍ · BENJUÍ' }",
    "{ w: 540, f:'#244c63', t:'#4d7f9e', l:'#142f40', c1:'FONDO', txt:'CEDRO · CANELA · MUSGO · ÁMBAR' }")

# --- inspiración
old_insp = re.search(r'<p>En octubre de 2015.*?</p>', html, re.S)
if not old_insp:
    sys.exit("FALLO: no encuentro el bloque <p> de Inspiración")
rep(old_insp.group(0),
    '<p>Clive Christian presentó X for Men en 2001 dentro de la Original Collection, con una concentración del 20 % —más alta que un EDP corriente— y 178 ingredientes, según declara la propia casa. El relato oficial lo llama «el perfume masculino de la pareja perfecta» y lo ata a la historia de Marco Antonio y Cleopatra; la casa destaca cardamomo, jengibre, mantequilla de iris, jazmín y un fondo de musgo de roble, vetiver y vainilla sobre la canela. La pirámide que publica Fragrantica abre con ruibarbo, piña y bergamota, sigue con iris, paprika y jazmín, y cierra en cedro, canela, musgo, ámbar, vetiver, estirax y labdanum. La comunidad lo lee como un especiado seco: canela sin azúcar, bastante musgo y un aire amargo y fresco.</p>')


rep('— Casa Lalique · Fragrantica y Parfumo [traducido] · consultado 21-11-2026',
    '— clivechristian.com [traducido] + Fragrantica · consultado 22-11-2026')

# --- alternativas
rep('<div class="alt-item"><span class="alt-n">Encre Noire</span><span class="alt-casa">Lalique · 2006</span><span class="alt-rt">4,14/5 · 26.276 votos</span><span class="alt-motivo">el original: más seco, menos resina</span></div>',
    '<div class="alt-item"><span class="alt-n">Reckless</span><span class="alt-casa">Roja Parfums · 2010</span><span class="alt-rt">4,5/5 · Silloria</span><span class="alt-motivo">85 % match · más cálido y dulce</span></div>')
rep('<div class="alt-item"><span class="alt-n">Memoir Man</span><span class="alt-casa">Amouage · 2010</span><span class="alt-rt">8,0/10 · 1.204 votos</span><span class="alt-motivo">más especiado y ahumado</span></div>',
    '<div class="alt-item"><span class="alt-n">Monarch</span><span class="alt-casa">Vertus · 2017</span><span class="alt-rt">4,4/5 · Silloria</span><span class="alt-motivo">75 % match · más resinoso</span></div>')
rep('<div class="alt-item"><span class="alt-n">Laudano Nero</span><span class="alt-casa">Tiziana Terenzi · 2014</span><span class="alt-rt">4,06/5 · 3.135 votos</span><span class="alt-motivo">resinoso, casi licoroso</span></div>',
    '<div class="alt-item"><span class="alt-n">X Twist Tabac</span><span class="alt-casa">Clive Christian · 2018</span><span class="alt-rt">4,33/5 · Silloria</span><span class="alt-motivo">75 % match · tabaco seco</span></div>')
rep('Similitudes: «Smells similar» de Parfumo · Fragrantica · consultado 21-11-2026',
    'Similitudes: Silloria «reminds me of» + Fragrantica · consultado 22-11-2026')

# --- cita comunidad
rep('<blockquote>“Huele básicamente a Encre Noire bañado un instante en maderas balsámicas húmedas —ciprés— y espolvoreado con virutas de lápiz y ceniza de incienso.”</blockquote>',
    '<blockquote>“La canela aquí es una lectura más fría y sin azúcar: conserva el mordiente especiado pero no sus facetas golosas. También noto un incienso notable y bastante musgo de roble, que construyen una composición decididamente amarga, fresca y especiada.”</blockquote>')
rep('— ColinM en Parfumo · comunidad [traducida] · 10-05-2016',
    '— Foro Basenotes, hilo de X for Men · [traducido] · consultado 22-11-2026')

# --- pie: clima de la ventana 08-18 del 23-11 (pronóstico) + dosis
rep('<div class="clima">08-18 h: <b>9,9–11,9 °C</b> · media 11,1 · 0 % lluvia<br>amplitud 5,3 °C · banda fresca · vetiver y resina para un domingo de niebla</div>',
    '<div class="clima">08-18 h: <b>8,8–14,4 °C</b> · media 12,3 · 0 % lluvia<br>amplitud 6,1 °C · banda fresca · especias y musgo para un lunes frío y seco</div>')
rep('<div class="sprays">Sprays: <b>3</b> interior · <b>4</b> exterior<br><span class="donde">cuello y pecho · día frío y seco · no en cerrado</span><br><span class="caveat-pie">retoca a media tarde</span></div>',
    '<div class="sprays">Sprays: <b>3</b> interior · <b>4</b> exterior<br><span class="donde">cuello y pecho · día fresco y seco · no en cerrado</span><br><span class="caveat-pie">aguanta hasta la noche</span></div>')

# --- leyenda del fondo
html = html.replace('FLUX.2 [klein] local', 'FLUX.2 [klein] local')

# aplicar fail-closed
for old, new in REPS:
    n = html.count(old)
    if n != 1:
        sys.exit("FALLO (%d ocurrencias): %s" % (n, old[:90]))
    html = html.replace(old, new)

assert 'encre_noire' not in html.lower(), "quedan referencias a la ficha anterior"
assert 'Lalique' not in html, "queda Lalique"
open(OUT, "w", encoding="utf-8").write(html)
print("OK ->", OUT, len(html), "bytes")

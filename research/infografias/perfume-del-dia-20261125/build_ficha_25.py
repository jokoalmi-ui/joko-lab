#!/usr/bin/env python3
"""Genera ficha_20261125.html desde la ficha del 24-11 (misma plantilla v5 + norma v8).

Fail-closed: cada patron debe aparecer EXACTAMENTE una vez en el HTML base.
Si alguno no aparece o aparece varias veces, aborta sin escribir.
No-retrofit: escribe un fichero NUEVO; no toca la ficha del 24.
"""
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "perfume-del-dia-20261124" / "ficha_20261124.html"
OUT = Path(__file__).resolve().parent / "ficha_20261125.html"
CSS = Path("/home/jokoalmi/.hermes/skills/joko-lab/perfume-del-dia/templates/norma-legibilidad-v8.css")

REPL = [
    # --- assets ---
    ("url('lavish_fondo.png')",
     "url('cuir_fondo_v3_d75.png')"),
    ('<img class="frasco-figura" src="lavish_figura.png" alt="Lavish Boadicea the Victorious">',
     '<img class="frasco-figura" src="cuir_figura.png" alt="Cuir Curcuma Affinessence">'),
    ('<div class="reflejo"><img src="lavish_figura.png" alt=""></div>',
     '<div class="reflejo"><img src="cuir_figura.png" alt=""></div>'),
    # --- cabecera ---
    ('<div class="fecha-sep">MARTES · 24 NOVIEMBRE 2026</div>',
     '<div class="fecha-sep">MIÉRCOLES · 25 NOVIEMBRE 2026</div>'),
    # --- hero ---
    ('<div class="casa">Boadicea the Victorious</div>',
     '<div class="casa">Affinessence</div>'),
    ("<h1>Lavish</h1>",
     "<h1>Cuir Curcuma</h1>"),
    ('<div class="sub">limón, vetiver y nuez moscada</div>',
     '<div class="sub">cúrcuma, leche dorada y cuero</div>'),
    ('<b>2019</b><span class="sep">·</span>Eau de Parfum<span class="sep">·</span>Unisex<span class="sep">·</span>Oriental especiada</div>',
     '<b>2017</b><span class="sep">·</span>Eau de Parfum<span class="sep">·</span>Unisex<span class="sep">·</span>Cuero especiado</div>'),
    ('Perfumista: <b>no revelado</b><span class="f">la casa no lo publica</span>',
     'Perfumista: <b>Alexandra Carlin</b><span class="f">con Sophie Bruneau · affinessence.com</span>'),
    ('<div class="dh">Longevidad <b>~9 h</b><span class="sep">·</span>Estela <b>intensa</b><span class="sep">·</span><b>445,00 €</b> / 100 ml · <span class="f">ficha 24-11-2026 · perfumerialaura.com (consultado 23-11-2026) · oficial £370 boadiceaperfume.com</span></div>',
     '<div class="dh">Longevidad <b>~6 h</b><span class="sep">·</span>Estela <b>moderada</b><span class="sep">·</span><b>279,00 €</b> / 100 ml · <span class="f">ficha 25-11-2026 · affinessence.com (consultado 24-11-2026) · duración: reseñas Fragrantica y Parfumo</span></div>'),
    ('<span class="r-num">4,41</span>',
     '<span class="r-num">4,29</span>'),
    ('<stop offset="32%" stop-color="#c9971c"/><stop offset="32%" stop-color="#d8d4c8"/>',
     '<stop offset="29%" stop-color="#c9971c"/><stop offset="29%" stop-color="#d8d4c8"/>'),
    ('<span class="r-meta">173 votos · Fragrantica · consultado 23-11-2026</span>',
     '<span class="r-meta">207 votos · Fragrantica · consultado 24-11-2026</span>'),
    # --- 01 · piramide (leyenda) ---
    ('<span class="lab" style="color:#a57112;">Salida</span><span class="not">limón y bergamota — cítrico brillante</span>',
     '<span class="lab" style="color:#a57112;">Salida</span><span class="not">cúrcuma de Kerala y nota láctea</span>'),
    ('<span class="not">naranja, nuez moscada y rosa</span>',
     '<span class="not">mirra, sándalo y pachulí</span>'),
    ('<span class="not">vetiver, sándalo, cedro, ámbar y pachulí</span>',
     '<span class="not">cuero de plena flor, benzoíno e iris</span>'),
    ('<span class="fuente-line" style="margin-top:4px;">Pirámide: web oficial + Fragrantica · consultado 23-11-2026</span>',
     '<span class="fuente-line" style="margin-top:4px;">affinessence.com + Fragrantica · sin pirámide clásica · consultado 24-11-2026</span>'),
    # --- 01 · piramide (losas SVG) ---
    ("{ w: 300, f:'#d99c26', t:'#f6cf66', l:'#a57112', c1:'SALIDA', txt:'LIMÓN · BERGAMOTA' },",
     "{ w: 300, f:'#d99c26', t:'#f6cf66', l:'#a57112', c1:'SALIDA', txt:'CÚRCUMA · NOTA LÁCTEA' },"),
    ("{ w: 420, f:'#177fa3', t:'#4fb6cd', l:'#0f5f7c', c1:'CORAZÓN', txt:'NARANJA · NUEZ MOSCADA · ROSA' },",
     "{ w: 420, f:'#177fa3', t:'#4fb6cd', l:'#0f5f7c', c1:'CORAZÓN', txt:'MIRRA · SÁNDALO · PACHULÍ' },"),
    ("{ w: 540, f:'#244c63', t:'#4d7f9e', l:'#142f40', c1:'FONDO', txt:'VETIVER · SÁNDALO · CEDRO · ÁMBAR' }",
     "{ w: 540, f:'#244c63', t:'#4d7f9e', l:'#142f40', c1:'FONDO', txt:'CUERO · BENZOÍNO · IRIS' }"),
    # --- 02 · inspiracion ---
    ('<p>Boadicea the Victorious es una casa británica de perfumería de autor, reconocible por sus frascos-escudo de estaño con nudo celta. Lavish figura en Fragrantica como lanzamiento de 2019 —Parfumo fecha en 2016 la edición Pewter, discrepancia que se declara— y la casa lo describe como un aroma construido sobre maderas, musgo y vetiver, no sobre lo dulce. La pirámide oficial abre con limón y bergamota, sigue con naranja, nuez moscada y rosa, y cierra en ámbar, cedro, sándalo, vetiver y pachulí. La comunidad lo lee como un cítrico-amaderado sobrio: el limón aguanta el tipo y el vetiver aparece seco, con la nuez moscada templando el conjunto.</p>',
     '<p>Affinessence es una casa francesa de perfumería de autor que renunció a la pirámide clásica: cada perfume se construye sobre una sola fase —salida, corazón o fondo— y Cuir Curcuma pertenece a la colección Base Notes. Lanzado en 2017, es el primer perfume que usa cúrcuma de Kerala como nota principal, realzada por una nota láctea que reproduce el «turmeric latte», la leche dorada que se bebe en India desde hace milenios. Alrededor, mirra, sándalo y pachulí; encima, un cuero de plena flor que se impone. La comunidad lo lee como un cuero especiado más lácteo que animal: la cúrcuma sale casi fotográfica y el cuero aparece fino y cálido, sin estridencias.</p>'),
    ('<span class="fuente-line">— boadiceaperfume.com [traducido] + Fragrantica + Parfumo · consultado 23-11-2026</span>',
     '<span class="fuente-line">— affinessence.com [traducido] + Fragrantica + Parfumo · consultado 24-11-2026</span>'),
    # --- 03 · alternativas ---
    ('<div class="alt-item"><span class="alt-n">Grey Vetiver</span><span class="alt-casa">Tom Ford · 2009</span><span class="alt-rt">4,25/5</span><span class="alt-motivo">vetiver seco y cítrico · 8.837 votos</span></div>',
     '<div class="alt-item"><span class="alt-n">Santal Carmin</span><span class="alt-casa">Atelier Cologne · 2014</span><span class="alt-rt">4,10/5</span><span class="alt-motivo">sándalo y cuero cálido · 1.621</span></div>'),
    ('<div class="alt-item"><span class="alt-n">Bois Impérial</span><span class="alt-casa">Essential Parfums · 2020</span><span class="alt-rt">4,16/5</span><span class="alt-motivo">maderas y ambroxan · 17.667 votos</span></div>',
     '<div class="alt-item"><span class="alt-n">Turmeric Latte</span><span class="alt-casa">Lush · 2019</span><span class="alt-rt">4,29/5</span><span class="alt-motivo">cúrcuma y leche · 1.676 votos</span></div>'),
    ('<div class="alt-item"><span class="alt-n">Lunar Vetiver</span><span class="alt-casa">Amouroud · 2018</span><span class="alt-rt">4,40/5</span><span class="alt-motivo">vetiver especiado · 435 votos</span></div>',
     '<div class="alt-item"><span class="alt-n">Dior Homme</span><span class="alt-casa">Dior · 2005</span><span class="alt-rt">4,42/5</span><span class="alt-motivo">iris y cuero suave · 3.915</span></div>'),
    ('<span class="fuente-line" style="margin-left:44px;">Similitudes: Parfumo «similar fragrances» + Fragrantica (ratings) · consultado 23-11-2026</span>',
     '<span class="fuente-line" style="margin-left:44px;">Similitudes: Fragrantica «reminds me of» + Parfumo (ratings) · consultado 24-11-2026</span>'),
    # --- 04 · comunidad ---
    ('<blockquote>“Tengo el Grey Vetiver y me parece bastante plano y sin interés; este es cítrico e interesante. Huele bien, sin duda: me lo pongo.”</blockquote>',
     '<blockquote>“Huele a cuero suave empapado en leche dorada. Es acogedor y bastante lineal, pero no lo llamaría aburrido: para mí es el perfume de confort perfecto de otoño e invierno, sobre todo para quien no es de gourmands.”</blockquote>'),
    ('<span class="fuente-line">— Fragrantica, reseña de timmybils · [traducido] · consultado 23-11-2026</span>',
     '<span class="fuente-line">— Parfumo, reseña de Comicopera · [traducido] · consultado 24-11-2026</span>'),
    # --- pie ---
    ('<div class="clima">08-18 h: <b>10,2–11,5 °C</b> · media 10,9 · 50 % lluvia<br>amplitud 2,8 °C · banda fresca · vetiver y nuez moscada para un martes húmedo</div>',
     '<div class="clima">08-18 h: <b>4,0–9,6 °C</b> · media 7,0 · 73 % lluvia<br>amplitud 5,6 °C · banda fría · cúrcuma y cuero para un miércoles lluvioso</div>'),
    ('<div class="sprays">Sprays: <b>3</b> interior · <b>4</b> exterior<br><span class="donde">cuello y pecho · oficina y calle · frío húmedo</span><br><span class="caveat-pie">aguanta la jornada</span></div>',
     '<div class="sprays">Sprays: <b>3</b> interior · <b>4</b> exterior<br><span class="donde">cuello y pecho · oficina y calle · frío y lluvia</span><br><span class="caveat-pie">confort de invierno</span></div>'),
]


def main() -> int:
    html = BASE.read_text(encoding="utf-8")

    # quitar la inyeccion v8 del fichero base: se reinyecta fresca desde el template
    html, n = re.subn(r'<style id="norma-sin-cajas-v8">.*?</style>', "", html, flags=re.S)
    if n != 1:
        print(f"ABORTA: bloques v8 encontrados = {n} (esperado 1)")
        return 1

    for i, (old, new) in enumerate(REPL, 1):
        c = html.count(old)
        if c != 1:
            print(f"ABORTA: patron {i} aparece {c} veces (esperado 1): {old[:70]!r}")
            return 1
        html = html.replace(old, new)

    css = CSS.read_text(encoding="utf-8")
    if "</body>" not in html:
        print("ABORTA: no hay </body>")
        return 1
    html = html.replace("</body>", f'<style id="norma-sin-cajas-v8">\n{css}\n</style>\n</body>')

    OUT.write_text(html, encoding="utf-8")
    print(f"OK {OUT.name} · {len(html)} bytes · {len(REPL)} sustituciones fail-closed · CSS v8 {len(css)} B")
    return 0


if __name__ == "__main__":
    sys.exit(main())

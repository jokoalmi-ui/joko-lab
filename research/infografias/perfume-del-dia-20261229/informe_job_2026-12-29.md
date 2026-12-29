---
title: "Informe del job — ficha 2026-12-29 (XJ 1861 Naxos, Xerjoff)"
type: informe-job
---

# Informe del job — ficha 2026-12-29 (XJ 1861 Naxos, Xerjoff)

Corrida: **lunes 28-12-2026, arranque 20:01 CET** (ventana de entrega 20:00–23:59 ✓).
FECHA_USO: **2026-12-29** (martes). `date -d '+1 day' +%F` → 2026-12-29.
`date` literal a las 20:01: `lunes 28-12-2026 20:01 CET`. `date` literal a las 20:26: `lunes 28-12-2026 20:26 CET`.

## Paso 0 — procesos instaurados

`grep -nE "IMPLEMENTADO|CORRECCIÓN" 04-operations/backlogs/pendientes.md | tail -8` (salida literal, recortada a 160 car por línea):

```
44:- 2026-09-17 09:12 — ⏳ PENDIENTE PARA DESPUÉS DE LAS 12:00 (petición explícita del usuario: «Programalo para después de las 12», por ahorro en la franja cara
150:- 2026-09-20 07:54 — CORRECCIÓN (propia, mismo día): al reportar el carrusel `Dc6xPq-kdO1` se dieron cifras de estrellas (awesome 507.858 /
164:- 2026-09-20 08:14 — CORRECCIÓN (bug real en tool propio, no reportado por el usuario): `tools/saludo_perfume.py` NO era determinista por fecha, pese a lo q
174:  (3) CORRECCIÓN DE DIAGNÓSTICO — la poda 75 KB → ~29 KB del 08-14 sep NO era una pérdida anónima: la CABECERA de la propia skill la declara («compactada 08
488:## 2026-09-29 21:26:20 CEST — ANOTADO (con CORRECCIÓN PROPIA): las dos cifras del `AGENTS.md` de `joko-lab` — una era correcta y la que fallaba era mi infor
1915:## 2026-11-08 - IMPLEMENTADO: reflejo/sombra del frasco desactivados en la plantilla canónica
1922:_Registrado 2026-11-08 por append aditivo con backup previo. Marca: IMPLEMENTADO-REflejo-SOMBRA-20261108._
```

`find ~/.hermes/skills -maxdepth 3 -name SKILL.md -newermt "-2 days"` → **sin salida** (ninguna skill del flujo modificada en 48 h).

## Paso 0B — checkpoint de idempotencia

```
sqlite3 ~/perfume-ia/data/coleccion.db "SELECT id,perfume_id,clima_temp,substr(nota_personal,1,60) FROM uso_diario WHERE fecha='2026-12-29' AND clima_temp IS NOT NULL AND UPPER(COALESCE(nota_personal,'')) NOT LIKE 'PLANIFICADO%';"
```
→ **0 filas**. Sin PNG final (`perfume_del_dia_v5_*.png`) en la carpeta del día → la ficha NO estaba hecha: se genera.

## Paso 1 — ventana de uso (pronóstico, no observación)

Agenda (`grep "^2026-12-29" ~/perfume-ia/data/agenda-turnos.txt`) → **sin líneas** (sus entradas terminan el 2026-12-20).
Se aplica la línea comentada del encabezado: `# salida laborable vigente (15-dic-2026): laborables 05:00 · sab/dom 08:00` → **martes laborable → salida 05:00 → ventana 05-09**.
**Declarado: sin turno en agenda; ventana por salida vigente 05-09.**

`python3 tools/ventana_perfume.py --fecha 2026-12-29 --ventana 05-09 --json` (literal, campos de `ventana.json`):
```
ventana: 05-09 · fecha: 2026-12-29 · coords [43.3054,-2.9754] · consultado 2026-12-28 20:17:45 CET+0100
fuente: open-meteo hourly apparent_temperature
sens_min 10.7 · sens_media 11.2 · sens_max 11.8 · dia_min 8.4 · dia_max 14.3
amplitud_real 5.9 · amplitud_sensacion 6.7 · humedad_media 80 · lluvia_max 20
banda fresco · buscar "amaderado / especiado suave" · amplitud_banda media · dosis 3-4
tramos: manana 05-06 sens 11.6 (fresco, 3-4) · tarde 07-09 sens 10.9 (fresco, 3-4)
```
Es **pronóstico a un día** (open-meteo), no observación.

## Paso 1bis — filtro de temporada

`/usr/bin/python3 tools/candidatos_ficha.py --fecha 2026-12-29 --media 11.2 --json candidatos.json --incluir-fuera` (literal, primeras líneas):
```
FECHA 2026-12-29 | estacion efectiva: invierno (calendario)
POOL ESTRICTO: 57 con la estacion del dia (compat=2) | adyacentes reservados 52 | bloqueados 160 | en exclusion 51 | sin temporada 7

-- top 12 (2=misma estacion, 1=misma mitad; solo el 2 es pool estricto):
  2 Naxos                          Xerjoff        compat=2 banda=medio  sin_usar=67 decant=disponible
  2 Torino21                       Xerjoff        compat=2 banda=medio  sin_usar=74 decant=None
  2 Bogoss Vibrant Leather         Zara           compat=2 banda=calido sin_usar=163 decant=None
  2 #All Night Long                Ramón Monegal  compat=2 banda=calido sin_usar=None decant=disponible
  2 Agape Special                  Thauy          compat=2 banda=frio   sin_usar=None decant=disponible
  2 Al Bashiq                      Nabeel         compat=2 banda=calido sin_usar=None decant=disponible
  2 Alhambra Oud                   Ramón Monegal  compat=2 banda=calido sin_usar=None decant=disponible
  2 Althair (Parfums de Marly)     Parfums de Mar compat=2 banda=None   sin_usar=None decant=disponible
```
**Sin AVISO RELAJACION** (pool estricto 57 ≥ 8): se elige del pool estricto.

PUERTA (id 1045), literal de `verificar_temporada.py --fecha 2026-12-29 --perfume-id 1045 --media 11.2`:
```
FECHA 2026-12-29 | estacion efectiva: invierno (calendario)
PERFUME 1045 Naxos
TEMPORADA declarada: otoño,invierno -> ['otono', 'invierno']
VEREDICTO OK (compat=2): es de la estacion efectiva del dia
```
`EXIT=0`. **Elegido: 1045 · XJ 1861 Naxos (Xerjoff)** — encaje con la banda *fresco* (ámbar dulce/especiado, cálido moderado), decant disponible y 67 días sin usar (>60).

## Paso 2 — BD (`coleccion.db`)

- id 1045 · Naxos · Xerjoff (Turín) · EDP · unisex · familia **Oriental** · longevidad 7 h · estela moderada · temporada `otoño,invierno` · `rango_termico`: indice 0.0375, banda **medio** · posee **ambos** (botella + decant 194 disponible).
- Últimos usos: 2026-10-23 (id 115) y 2026-10-08 (id 99) → **67 días** ≥ 60 ⇒ puede volver.
- Notas en BD: Lavanda, Bergamota, Limón, Incienso, Jazmín sambac, Miel, Canela, Cachemira, Vainilla, Hoja de tabaco, Haba tonka.

## Paso 3 — pirámide oficial y alternativas

Pirámide (notas oficiales, `perfumeriajulia.es` y `xerjoff.com`; consultado 28-12-2026):
- Salida: lavanda, bergamota, limón e incienso de Omán
- Corazón: jazmín sambac, miel, canela y cachemira
- Fondo: vainilla, hoja de tabaco y haba tonka

Datos: 2015 · Chris Maurice · 4,49/5 con **22.758 votos** en Fragrantica (id 30529) · **245,00 € / 100 ml** en Perfumería Julia (consultado 28-12-2026).

Alternativas "si te gusta, prueba" (Fragrantica, consultado 28-12-2026):
- Tobacco Vanille — Tom Ford · 2007 · 4,16/5 · 33.169 votos
- Le Male Elixir — Jean Paul Gaultier · 2023 · 4,50/5 · 27.843 votos · 59,95 €/100 ml (perfumeriajulia.ad, consultado 28-12-2026)
- Italia — Rayhaan · 2025 · 4,35/5 · 1.747 votos · 91 % de 366 votos lo ven parecido

Cita comunidad (Fragrantica, reseña destacada, [traducida]): «Tu ropa necesitará un lavado para quitarle el olor, y no sé por qué alguien no querría vestir así: es, con toda la razón, el perfume de nicho más votado de Fragrantica de todos los tiempos.»

## Paso 4 — packshot

- Fuente: PNG **con transparencia real** del CDN del retailer (`cdn.shopify.com/s/files/1/0632/0327/8938/files/listing-naxos-eau-de-parfum-100ml.png`), 590×774. `curl` a xerjoff.com devolvió `local_rate_limited`; la tienda española no sirvió imagen (0 URLs) → se cambió de fuente.
- Limpieza decidida el 28-12: bbox alfa (128,64,463,724) traía cola/sombra semitransparente; se puso **alfa 0 en todas las filas posteriores a la última fila opaca** y en los semitransparentes fuera del rango x opaco ±4 px → bbox (147,64,443,718), **590×774** (margen ≥64 px en los 4 lados).
- Medición de luminancias del packshot (solo alpha≥200): dark<90 → 528 px (media 61,6); mid → 15.826 px (media 175,8); light>200 → 111.876 px (media 227,4).
- A5 del gate: `naxos_frasco.png · filo 6 px · delta L +68.1 · visibles 83.3% (5 px, 5 muy visibles)`; A7: `590x774 · margen 8 px limpio en los 4 lados`.

## Paso 4B — fondo (FLUX.2 [klein] 4B, ComfyUI, GPU)

Generados con `tools/gen_fondo_klein.py <prompt> <out> --seed 42 --steps 20 --size 1024` (exit 0 las tres veces):
- `cand_a_s42.png` (bodegón de mañana de invierno, luz direccional desde la izquierda) → L región escogida med 161
- `cand_b_s42.png` (interior oscuro con luz de vela) → `region mean 9.5 med 9.5`
- `cand_c_s42.png` (interior en penumbra) → L región med 50
- Variantes de tono medidas sobre `cand_a`: factor 0.7 → fondo contiguo L 119,6 (**tapón 1.59:1 · cuerpo 3.44:1**); factor 0.85 → fondo contiguo **143,1** (**tapón 2.19:1 · cuerpo 2.50:1**). Se eligió **0.85** (`naxos_fondo_d15.png`) por equilibrio de las dos cifras (mínimo 2,19 frente a 1,59).
- **Declarado**: el fondo se aclaró/oscureció con `ImageEnhance.Brightness` sobre el PNG de klein, sin tocar velo ni CSS (norma v8 sin cajas). Visión sobre el fondo suelto (`naxos_fondo_d15.png`, `vision_analyze`): escena de manta gris de lana, lavanda seca y vela encendida sobre madera junto a ventana con nieve; **TEXTO: no** (solo señala «marco de la ventana» como elemento de la escena: es el marco real de la ventana, no texto ni recuadro gráfico).

## Paso 5 — puertas (salidas literales)

`validar_ficha_preenvio.py ficha_20261229_naxos.html --fecha 2026-12-29`:
```
[OK   ] 03 Fecha                         dia/mes en la ficha
[OK   ] 04 Anio                          2026
[OK   ] 05 Concentracion                 etiqueta presente
[OK   ] 06 Genero                        etiqueta presente
[OK   ] 07 Familia                       dulce
[OK   ] 08 Perfumista                    fila presente (permite "no revelado")
[OK   ] 09 Rating comunidad              4,49 · votos
[OK   ] 10 Piramide completa             svg=6 lab=3
[OK   ] 11 Longevidad                    horas presentes
[OK   ] 12 Estela                        a
[OK   ] 13 Precio 100 ml                 245 € / 100 ml
[OK   ] 14 Si te gusta, prueba           3 alternativas
[OK   ] 15 Cita comunidad                “Tu ropa necesitará un lavado para...
[OK   ] 16 QR Fragrantica                qr_fragrantica.png
[OK   ] 17 Pie completo                  10,7–11,8 °C · media · lluvia · nota fondo
[OK   ] A1 Assets existen                4 locales, 0 ausentes []
[OK   ] A2 Sin restos de prueba          ninguno referenciado
[AVISO] A3 Fondo ampliado x1.41          naxos_fondo_d15.png 1024x1024 -> sin ampliacion notable
[AVISO] A4 Precio con fecha de consulta  2026-12-29 en la linea de precio: 29-12-2026
[AVISO] A5 Recorte sin halo              naxos_frasco.png · filo 6 px · delta L +68.1 · visibles 83.3% (5 px, 5 muy visibles)
[OK   ] A7 Figura no a sangre            naxos_frasco.png 590x774 · margen 8 px limpio en los 4 lados
[OK   ] A8 Sin reflejo ni sombra CSS     reflejo y sombra-suelo ocultos (2/2 declarados), sin drop-shadow
[OK   ] A6 Linea donde/ocasion           39 car · 229 px · 1 linea(s) · hueco QR 67 px
[OK   ] E1 Altura (contenido real)       1440 px (body 1440, borde real 1440, fuentes loaded, img 3/3)  [limite 1440]
[OK   ] E2 Pie dentro de la tarjeta      pie bottom 1390 px · aire 50 px

campos            : 17/17
FALTA             : 0   []
AVISO             : 3   ['A3 Fondo ampliado x1.41', 'A4 Precio con fecha de consulta', 'A5 Recorte sin halo']
veredicto         : ENVIAR (con avisos)
```

`norma_legibilidad.py ficha_20261229_naxos.html --png perfume_del_dia_v5_naxos.png --json norma.json`:
```
NORMA LEGIBILIDAD v8 (sin cajas) — ficha_20261229_naxos.html
  nodos medidos       70   (inventario 70)
  R1 px < 12          0
  R2 bajo 3,0:1       0
  R3 avisos 3-4,5:1   0
  R4 alto             NO MEDIDO aqui -> lo comprueba validar_ficha_preenvio.py
  peor nodo           3.37:1  12.0px  CORAZÓN  [[object.SVGAnimatedString]]
  AVISOS 3-4,5:1      ninguno
VEREDICTO NORMA CUMPLE
```
`AVISOS 3-4,5:1` = **ninguno**.

`qa_maqueta.py ficha_20261229_naxos.html`:
```
QA MAQUETA — ficha_20261229_naxos.html   (70 textos)
  sin fallos de maqueta
VEREDICTO MAQUETA OK
```
Verificación extra del skill: los tres `.alt-n` miden **h 19 px** y van a paso constante de 33 px (y = 1011, 1044, 1077 en `inv.json`).
Render: `render_html.sh … 1080 1440` → 1080×1440, 2.352.243 B, md5 **a6a23625353e558e51cc32a170c29952**; segundo render → **md5 idéntico** (2 de 2).

### Visibilidad del frasco (medida)

`medir_visibilidad_frasco.py perfume_del_dia_v5_naxos.png --html ficha_20261229_naxos.html --json vis.json` (literal):
```
figura             : naxos_frasco.png  (590x774)  [528 px tapon / 111867 px cuerpo]
rect del frasco    : x 45-359  y 99-511  (314x412)
fondo contiguo     : L mediana 143.1
tapon              : L 88.4  -> contraste 2.19:1
cuerpo             : L 226.3  -> contraste 2.50:1
pixeles claros     : 17095 de 129368  -> 13.2 %  (L>225 dentro del rect)
```
**Declaración obligatoria del chequeo**: `Visibilidad del frasco (medida)`: fondo_L 143,1 · tapón 2,19:1 · cuerpo 2,50:1 · claros 13,2 % (dato, no puerta).
Sin verificación visual de la ficha compuesta: el modelo de visión local se descargó (`Model unloaded by user or API request`) y no se recargó.

**Aviso de comparación con la última ficha aprobada** (28-12: fondo L 114,6 · tapón 2,89:1 · cuerpo 3,64:1): las dos cifras bajan (tapón −0,70 · cuerpo −1,14) porque el frasco de Naxos es muy claro (med 227) y el fondo se subió a L 143 para que el tapón dejara de hundirse (con L 119,6 medía tapón 1,59:1). Variante alternativa medida: fondo L 119,6 → tapón 1,59:1 · cuerpo 3,44:1. Se entrega la variante equilibrada; decide el usuario si prefiere la otra.

## Paso 6 — envío

`bash tools/enviar-ficha-telegram.sh <png> "<saludo>" canal` (literal):
```
AVISO: el saludo no empieza por «Buenos días» (regla del lab 01-sep-2026).
caption exacto: Mañana te espera XJ 1861 Naxos, de Xerjoff: lavanda, bergamota y miel sobre tabaco, vainilla y haba tonka, para los 11 grados de la salida.
destino       : telegram:-1003968087263
sent
EXIT=0
```
(El AVISO es esperado: entrega en víspera, saludo de noche.)

## Paso 7 — registro

Backup: `cp coleccion.db coleccion.db.BACKUP.20261228_naxos` (524.288 B).
`sqlite3 coleccion.db ".read <sql>"` → rc=0. Verificado por contenido:
```
187|1045|2026-12-29|11.2|ventana 05-09: sens 10,7-11,8 media 11,2; dia 8,4-|otro|diario|[VAL: sin respuesta aun | ventana 05-09]
```
**uso_diario id 187**.

## Ficheros del día (`~/joko-lab/research/infografias/perfume-del-dia-20261229/`)

`ficha_20261229_naxos.html` · `perfume_del_dia_v5_naxos.png` · `naxos_frasco.png` · `naxos_fondo_d15.png` · `qr_fragrantica.png` · `build_ficha.py` · `gen_qr.py` · `candidatos.json` + `candidatos_log.txt` · `ventana.json` · `puerta_temporada.txt` · `inv.json` · `norma.json` · `vis.json` · `informe_job_2026-12-29.md`.

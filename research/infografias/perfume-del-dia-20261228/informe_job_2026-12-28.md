---
title: "Informe del job — ficha perfume del día 2026-12-28 (entregada en víspera)"
type: informe-job
---

# Informe del job — ficha perfume del día 2026-12-28 (entregada en víspera)

- Corrida: cron `ficha-perfume-diaria`, arranque real **domingo 27-12-2026 20:49 CET** (dentro de la ventana 20:00-23:59).
- FECHA_USO: **2026-12-28** (lunes), tomada de `date -d '+1 day' +%F`.
- Perfume: **Alexandria II** (Xerjoff, 2012, EDP) · id BD **1044** · `uso_diario` id **186**.
- Carpeta: `~/joko-lab/research/infografias/perfume-del-dia-20261228/`.

## Paso 0
- Skills del flujo sin cambios en las últimas 48 h (mtime: perfume-del-dia 26-12 15:23; perfume-ia 22-11; infografia-html 22-11).
- Backlog revisado: último cierre 2026-12-24 (ficha 12-25, id 1130); sin cambios posteriores del flujo.

## Paso 1 — Ventana de uso (PRONÓSTICO, no observación)
Agenda `~/perfume-ia/data/agenda-turnos.txt`: **sin línea para 2026-12-28** (lunes sin turno).
Se usa la línea comentada del encabezado `# salida laborable vigente: 05:00` → ventana **05-09**.

`ventana_perfume.py --fecha 2026-12-28 --ventana 05-09 --json`:
- coords 43.3054, -2.9754 · open-meteo hourly apparent_temperature · consultado 2026-12-27 20:48:39 CET
- sens_min 12.4 · sens_media **12.7** · sens_max 13.2 · dia_min 12.9 · dia_max 14.7
- hora_max 15:00 · hora_sens_max 10:00 · amplitud_real 1.8 · amplitud_sensacion 1.6
- humedad_media 85 · lluvia_max 30
- banda **fresco** · buscar «amaderado / especiado suave» · amplitud_banda **estrecha** · dosis **3-4** · tramos []

## Paso 1bis — Filtro de temporada
`candidatos_ficha.py --fecha 2026-12-28 --media 12.7 --incluir-fuera` → estacion_efectiva invierno, pool_modo estricto:
- pool_estricto **58** · adyacentes_reservados 51 · bloqueados_temporada 160 · excluidos_por_uso 51 · sin_temporada 1 · min_pool 8 (sin AVISO RELAJACION).
- Candidato elegido del pool estricto: **id 1044** Alexandria II (Parfum) / Xerjoff — última aparición en `uso_diario` 2026-10-24 (65 días, ≥60), posee botella, decant disponible.

Puerta `verificar_temporada.py --fecha 2026-12-28 --perfume-id 1044 --media 12.7` (literal):
```
FECHA 2026-12-28 | estacion efectiva: invierno (calendario)
PERFUME 1044 Alexandria II (Parfum)
TEMPORADA declarada: otoño,invierno -> ['otono', 'invierno']
VEREDICTO OK (compat=2): es de la estacion efectiva del dia
EXIT=0
```

## Paso 4 — Packshot
- Fuente: `nasopia.com` (PNG RGBA 750×750, alfa real; semi 0.4 %) → `nas_1_14.png`. Descartados: pj_88445.jpg (funda de cuero, no el frasco), xerjoff.com (curl devuelve 18 bytes).
- Recorte por alfa: bbox (226,43,523,707) → 297×664 → escalado a alto 473 + PAD 26 → `alex_frasco.png` (264×525, a255 46.0 %, semi 1.3 %, 0 opacos en margen de 8 px).
- `vision_analyze` sobre la ficha final: describe el frasco como «vidrio granate/ámbar oscuro, hombros y cuello dorados, tapón dorado puntiagudo, placa con una «X» y base blanca con el monograma «A II»».
- QR local con `gen_qr.py` → `qr_fragrantica.png` (328×328, v4) a `https://www.fragrantica.com/perfume/xerjoff/alexandria-ii-17786.html`.

## Paso 4B — Fondo
- FLUX.2 [klein] 4B, seed 42, 20 pasos, 1024², vía `tools/gen_fondo_klein.py` (ComfyUI 0.37.0, 40.0 s). Sidecar: `alexandria_ii_fondo.png.json`.
- 4 descartes previos (todos medidos o vistos): (1) 1er prompt incluía una botella en el bodegón → `vision_analyze` veía DOS botellas; (2) 2º sin botella salió con «THE» y letras en el lomo de un libro; (3) prueba de luz lateral (seeds 42/7) → región del frasco L 16/13 (demasiado oscura: el tapón desaparece contra negro); (4) `cand_bg2_s42` región L 79 (tapón 1.7:1). Elegido `cand_bg2_s7` → copiado a `alexandria_ii_fondo.png`.
- `vision_analyze` sobre el PNG elegido: «No veo ninguna letra, palabra, número, etiqueta, botella ni formas deformes» (escena: canela, lavanda seca, pétalos, tela, bandeja de latón, vela, mesa de nogal).
- Sin velo (v8) y sin oscurecido (gain 1.0).

## Medición de visibilidad del frasco (medida, sin umbrales)
```
geometria del DOM  : .frasco-figura -> x 98 y 99 w 207 h 412 (CSS)  x1.00 = 98,99,207,412 px del PNG
=== VISIBILIDAD DEL FRASCO (medido) ===
ficha              : perfume_del_dia_v5_alexandria_ii.png  (1080x1440)
figura             : alex_frasco.png  (264x525)  [33864 px tapon / 17469 px cuerpo]
rect del frasco    : x 98-305  y 99-511  (207x412)
fondo contiguo     : L mediana 114.6
tapon              : L 45.0  -> contraste 2.89:1
cuerpo             : L 224.7  -> contraste 3.64:1
pixeles claros     : 5333 de 85284  -> 6.3 %  (L>225 dentro del rect)

(sin umbrales: esto es medicion, no veredicto; usa --min-claros / --min-contraste)
json -> vis.json
EXIT=0
```
Comparativa con referencias: 17-oct tapón 3,92:1 / cuerpo 3,16:1 / fondo L 116,8 · 18-oct tapón 2,07:1 / cuerpo 3,78:1 / fondo L 113,7. Hoy **tapón 2,89:1 · cuerpo 3,64:1 · fondo L 114,6**.

## Puerta 1 — norma_legibilidad.py (v8 sin cajas)
```
NORMA LEGIBILIDAD v8 (sin cajas) — ficha_20261228_alexandria_ii.html
  nodos medidos       70   (inventario 70)
  R1 px < 12          0
  R2 bajo 3,0:1       0
  R3 avisos 3-4,5:1   0
  R4 alto             NO MEDIDO aqui -> lo comprueba validar_ficha_preenvio.py
  peor nodo           3.10:1  28.0px  lavanda, canela y manzana sobre oud, sán  [sub]
  AVISOS 3-4,5:1      ninguno
VEREDICTO NORMA CUMPLE
EXIT=0
```
AVISOS 3-4,5:1: **ninguno** (línea literal del instrumento).

## Puerta 2 — qa_maqueta.py
```
QA MAQUETA — ficha_20261228_alexandria_ii.html   (70 textos)
  sin fallos de maqueta
VEREDICTO MAQUETA OK
EXIT=0
```

## Puerta 3 — validar_ficha_preenvio.py (--fecha 2026-12-28)
```
=== GATE PRE-ENVIO · ficha_20261228_alexandria_ii.html ===
[OK   ] 01 Titulo                        Alexandria II
[OK   ] 02 Casa                          XERJOFF · TURÍN
[OK   ] 03 Fecha                         dia/mes en la ficha
[OK   ] 04 Anio                          2026
[OK   ] 05 Concentracion                 etiqueta presente
[OK   ] 06 Genero                        etiqueta presente
[OK   ] 07 Familia                       especiad
[OK   ] 08 Perfumista                    fila presente (permite "no revelado")
[OK   ] 09 Rating comunidad              4,23 · votos
[OK   ] 10 Piramide completa             svg=6 lab=3
[OK   ] 11 Longevidad                    horas presentes
[OK   ] 12 Estela                        a
[OK   ] 13 Precio 100 ml                 545 € / 100 ml
[OK   ] 14 Si te gusta, prueba           3 alternativas
[OK   ] 15 Cita comunidad                “Alexandria II está sin duda entre...
[OK   ] 16 QR Fragrantica                qr_fragrantica.png
[OK   ] 17 Pie completo                  12,4–13,2 °C · media · lluvia · nota fondo
[OK   ] A1 Assets existen                4 locales, 0 ausentes []
[OK   ] A2 Sin restos de prueba          ninguno referenciado
[AVISO] A3 Fondo ampliado x1.41          alexandria_ii_fondo.png 1024x1024 -> sin ampliacion notable
[AVISO] A4 Precio con fecha de consulta  2026-12-28 en la linea de precio: 28-12-2026
[AVISO] A5 Recorte sin halo              alex_frasco.png · filo 246 px · delta L -13.4 · visibles 13.0% (32 px, 19 muy visibles)
[OK   ] A7 Figura no a sangre            alex_frasco.png 264x525 · margen 8 px limpio en los 4 lados
[OK   ] A8 Sin reflejo ni sombra CSS     reflejo y sombra-suelo ocultos (2/2 declarados), sin drop-shadow
[OK   ] A6 Linea donde/ocasion           39 car · 229 px · 1 linea(s) · hueco QR 64 px
[OK   ] E1 Altura (contenido real)       1440 px (body 1440, borde real 1440, fuentes loaded, img 3/3)  [limite 1440]
[OK   ] E2 Pie dentro de la tarjeta      pie bottom 1390 px · aire 50 px

campos            : 17/17
FALTA             : 0   []
AVISO             : 3   ['A3 Fondo ampliado x1.41', 'A4 Precio con fecha de consulta', 'A5 Recorte sin halo']
veredicto         : ENVIAR (con avisos)
EXIT=0
```
17/17 campos, FALTA 0. Avisos: A3 (fondo a ×1,41), A4 (fecha de ficha 28-12-2026 junto al precio), A5 (recorte sin halo, filo 246 px).

## Envío
`bash tools/enviar-ficha-telegram.sh <png> "Mañana te espera Alexandria II, de Xerjoff: oud, sándalo y vainilla sobre lavanda y canela, para los 12 grados de la salida." canal` → **sent** (EXIT=0), 27-12-2026 20:47. `[AVISO]` del wrapper por no empezar por «Buenos días» (esperado: entrega en víspera).

## Registro
- Backup: `~/perfume-ia/data/coleccion.db.BACKUP.20261227_ficha`.
- `uso_diario` id **186** (perfume_id 1044, fecha 2026-12-28, clima_temp 12.7, clima_desc «ventana 05-09: sens 12,4-13,2 media 12,7; dia 12,9-14,7; lluvia 30%; humedad 85%», animo otro, ocasion diario, `[VAL: sin respuesta aun | ventana 05-09]`).
- BD: `perfumes.año` de 1044 rellenado a **2012** (Fragrantica id 17786). Sin dato y no tocado: precio, volumen_ml, verificada.
- Observación para backlog: `perfumes.notas_personales` de 1044 contiene notas de OTRO perfume («Arándano Rojo, Kumquat, Frambuesa, Mora, Jazmín, Mango, Blossom, Quantum, Haba Tonka, Bean, Vainilla»); la pirámide real está en `perfume_notas` (12 filas, correctas). No se sobrescribe sin OK.
- `04-operations/backlogs/pendientes.md`: entrada añadida (backup `pendientes.md.bak-20261227-ficha-1044`).

## Respuesta al canal (4 líneas)
```
**Ficha 2026-12-28** · Alexandria II (Xerjoff) · ventana 05-09 (12,7 °C) · 3-4 sprays · puertas 3/3 OK · uso_diario id 186
Pendiente: nada
Detalle: research/infografias/perfume-del-dia-20261228/informe_job_2026-12-28.md
```

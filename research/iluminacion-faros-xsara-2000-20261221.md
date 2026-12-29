---
title: "Iluminación de faros delanteros — Citroën Xsara ≈ año 2000"
type: research
---

# Iluminación de faros delanteros — Citroën Xsara ≈ año 2000

Consulta: 21-12-2026, 20:27 CET
Petición literal: «investiga profundamente como se puede mejorar la iluminación de los focos delanteros de un Zxara antiguo del año 2000»

Nota de contexto: el único informe previo del usuario sobre un Xsara en `~/joko-lab/research/` es `analisis-neumaticos-185-65-r14-xsara-20261124.md` (Xsara de 1999, 185/65 R14 86H, ~60 km/día de autopista). No está verificado que sea el mismo coche ni que «Zxara» = Citroën Xsara; se asume por el nombre y se marca como hipótesis.

---

## 1. Lo primero: qué faro lleva (cambia toda la estrategia)

Datos de fuentes públicas (no verificado en el coche del usuario):

- **Fase 1 (1997–2000, N5)**: faros alargados; en la mayoría de versiones **una bombilla H4** por faro (cruce y carretera en la misma bombilla: al poner largas se apagan las cortas). Algunos acabados (Exclusive) y versiones llevaban **doble óptica H7 + H7** (las cortas siguen encendidas con las largas). [xsarausuarios.es; Wikipedia ES «Citroën Xsara»]
- **Fase 2 (desde 11/09/2000, 7A/AMO2)**: faros grandes en forma de lágrima, con antiniebla (H3) e intermitente integrados; según km77, la cubierta «no es de cristal tallado» y dan «un 20 por ciento más de luz que los anteriores». Listados de recambios (Autodoc) para Xsara 2000-2005: **cruce H7, carretera H1**; hay listados que para años inmediatamente anteriores al 09/2000 indican faro doble con H7.
- Incluso dentro de la fase 1 hay mezcla: un listado de recambios da «faro doble, H7» para el Xsara N1 con fecha de construcción hasta 09/2000 y «H1» para la carretera desde 2001.

**ACTUALIZACIÓN (21-12-2026, 20:35 CET): el usuario confirma que su Xsara es fase 1** (la carrocería primera, la más antigua). Queda pendiente el faro concreto dentro de la fase 1: ver sección 10.

Chequeo rápido en el coche (sin desmontar):
- Faro alargado y plano = fase 1; faro alto en forma de lágrima con antiniebla dentro = fase 2.
- Bombilla con **3 patillas y casquillo P43t = H4**; con **2 patillas y casquillo PX26d = H7**.

---

## 2. Diagnóstico eléctrico: medir tensión en el portalámparas

Base física (Daniel Stern Lighting, tabla de salida frente a tensión): la luz de una halógena varía aproximadamente con **V^3,4**.
- 12,8 V → 1.000 lm (referencia de la tabla, bombilla nominal de 1.000 lm)
- 11,5 V → 695 lm (−30 %)
- 13,5 V → ~1.200 lm (+20 % sobre 12,8 V y ~+70 % sobre 11,5 V)

Medición real documentada en un **Xsara de 1998** (doble H7), con motor en marcha y luces de cruce puestas: **11,3–11,5 V en el portalámparas**; tras instalar relés: **13,4–13,5 V**. Es un solo caso (brico de drive2.ru), condiciones no estandarizadas, pero coincide con la física del circuito. En la fase 2 parte del circuitaje va por la BSM (caja de servicio motor con relés), así que ahí la ganancia puede ser menor: por eso hay que medir antes de gastar.

Medición propuesta (multímetro, solo lectura): tensión entre los dos contactos del conector de la bombilla de cruce con motor a ~2.000 rpm y luces encendidas. Si sale <13,0 V con batería sana, el relé extra es la mejora con mejor relación coste/luz.

---

## 3. Mejora de cableado con relés (el «arnés» de luces)

Brico Xsara de referencia (drive2.ru, Xsara 1998): 2 relés de 30 A, 2 portafusibles de 10 A, cable de **2,5 mm²**, llevados desde batería hasta el compartimento del motor; los relés reciben la señal de mando del conector original y la corriente de trabajo va directa de batería (con fusible) a las bombillas.

Ventajas:
- Sube la tensión en bombilla (ver punto 2).
- Descarga de corriente la palanca/commodo de luces. En Xsara el conjunto **COM2000** (palanca + mando) tiene fallos documentados en foros (xsarausuarios.es: luces de cruce que parpadean o no van; reparación o sustitución, «unos 400 €»). Un foro también reporta relés averiados en la caja del capó de un Xsara 2.0 HDi 110.
- Es reversible y no es reforma (sigue siendo la misma bombilla y la misma fuente luminosa).

---

## 4. Bombillas: opciones legales y datos medidos

Halógenas premium legalmente equivalentes (misma categoría H4/H7, ECE R37, misma potencia 55/60 W):

- **Osram Night Breaker 220 H4**: ficha Osram — duración B3 **80 / 200 h** (filamento 1 / 2), Tc **160 / 400 h**; reclama hasta +220 %.
- **Philips RacingVision GT200 H4**: +200 %, duración **400 h** (ficha idealo; Oscaro: 27,30 € el par H4, 1500 lm; idealo: 39,90 € la unidad); catálogo Philips: vida útil Tc H4/H7 = 400/250 h.
- **Philips X-tremeVision Pro150**: +150 %, hasta 450 h (catálogo Philips), alternativa con más vida.

Medición con fotómetro (vídeo de YouTube, un solo probador, condiciones no estandarizadas, a 3 m):
- Osram Night Breaker 220: ~3.100 lux, estable tras 40 min (lecturas 3.080–3.100, oscilaciones 2.990–3.010).
- Philips RacingVision GT200: 3.260 lux nueva; 3.040 lux tras 40 min (pierde ~80–170 lux); segunda medición posterior 3.280 lux.
- Recomendación del probador: la más barata de las dos.

Advertencia: los porcentajes de fabricante (+150 %, +200 %, +220 %) son frente al mínimo legal, no ganancias reales homogéneas.

Otras opciones:
- **Bombillas de mayor potencia (100/80 W, 130/90 W)**: no legales para uso en vía pública (no llevan homologación de categoría para ese uso), riesgo de quemar parábola y de sobrecarga; descartar.
- **Kit HID/xenón no homologado**: ilegal (reforma; ITV desfavorable), dispersión y deslumbramiento; descartar.
- **Lámparas LED de sustitución**: ver punto 5. NO están autorizadas para el Xsara en las listas publicadas.

---

## 5. LED de sustitución: marco legal y comprobación hecha

- Applus ITV (resumen del Manual de Reformas): sustituir lámparas por repuestos LED homologados según **Reglamento UN 37** en faros homologados para incandescencia **no es reforma**, si la lámpara está autorizada para ese vehículo y ese faro concreto.
- Manual de Procedimiento de Inspección de ITV **v7.9 (aplicable desde 01-01-2026)**: fuente luminosa incompatible con el proyector / no autorizada → defecto. Dupesan (30-11-2026): hace falta certificado de recambio equivalente y guardarlo o poder aportarlo.
- Comprobación hecha hoy:
  - Lista de compatibilidad **Philips Ultinon Pro6000 ES** (PDF Philips, 2025): hay 16 entradas de Citroën; **ninguna es Xsara** (búsqueda insensible a mayúsculas en el texto del PDF: 0 coincidencias).
  - Lista de compatibilidad **Osram LED** (PDF 2024): **0 coincidencias** con Xsara.
- Conclusión: montar LED H4/H7 homologado de esas gamas en el Xsara no está respaldado por listas de compatibilidad → riesgo de defecto en ITV. Revisar fecha de listas si se quisiera usar; no basarse en el marketing.

---

## 6. Óptica y estado del faro

- Fase 1: cubierta de **vidrio tallado**; no se amarillea, pero la parábola interior puede estar quemada u opaca (el vidrio solo se limpia). Si la parábola está mate, la solución es faro nuevo o usado bueno, no bombilla.
- Fase 2: cubierta transparente «no de cristal tallado» (km77) = **policarbonato**, que amarillea y se vuelve opaco con el sol. Opciones: pulir con kit (papel de lija 800-3000 + pulimento + sellante UV, ~15–30 €) o faro nuevo. Un pulido recupera transparencia pero no el reflector.
- Limpiar el conector y comprobar la masa del faro (corrosión en el punto de masa).
- Sustituir bombillas en pareja, y de paso las de posición y las largas (mismo tiempo de uso).
- Regulación de altura: existe regulador manual en el faro; haz mal regulado da menos luz útil aunque la bombilla sea mejor; en ITV se comprueba el corte del haz.

---

## 7. Cambio de faro / retrofit de doble H7

- Pasar de H4 a doble H7 (fase 1) exige faro, cableado, conectores H7 y mando de luces; en foros se describe como cambio posible y con mejora visible («tallado» vs «transparente», Forocoches caso 206), pero no es reforma trivial a efectos legales y no compensa frente a la vía 2+3+4.
- Poner faros de fase 2 en un fase 1: cambia carrocería/paragolpes y anclajes; no verificado como intercambio directo.
- Fase 2 tiene antinieblas H3 integrados: para iluminación cercana/manchones en lluvia pueden ayudar, no para alcanzar velocidad alta.

---

## 8. Discrepancias y límites de los datos

- Xsara fase 1 H4 vs doble H7: xsarausuarios.es describe H4 como norma en Xsara I y doble H7 en Exclusive; listados de recambios indican doble H7 también antes de 09/2000. **No verificado para el coche del usuario.**
- Año: usuario dice 2000; informe de neumáticos previo dice 1999. Sin verificar si es el mismo coche y cuál es su fase real.
- Mediciones lux y test de 40 min: un video, sin condiciones de laboratorio.
- Dato de 11,3→13,4 V: un solo brico, un Xsara 1998.
- Listas de compatibilidad LED: fechas 2024 (Osram) y 2025-12 (Philips); no son certificados de homologación, solo listas de compatibilidad publicadas.

---

## 9. Plan recomendado en orden de coste/beneficio

1. Identificar fase y bombilla (foto de un faro o del casquillo sirve).
2. Medir tensión en el portalámparas de cruce con motor en marcha (multímetro).
3. Si <13,0 V: relés 2×30 A + fusibles 10 A por lado + cable 2,5 mm² (kit o brico Xsara); repetir la medición.
4. Bombillas nuevas en pareja: Osram NB220 o Philips GT200 (la más barata de las dos), o X-tremeVision Pro150 si se quiere más vida.
5. Estado de la óptica: limpiar conector/masa; si es fase 2 y hay amarilleo, pulir; si la parábola está quemada, faro nuevo.
6. Regulación del haz.
7. LED solo si algún fabricante publica compatibilidad expresa para Xsara + número de homologación del faro; con el certificado en el coche.

---

## 10. Fase 1 confirmada por el usuario (21-12-2026, 20:35 CET)

Dentro de la fase 1 hay **tres configuraciones de faro** según los catálogos de bombillas de fabricantes:

HELLA, «Complete Application» (Xsara N1, 04/97 → 04/05):
- Dual reflector **early models**: H1, H1, H3 (cruce, carretera y antiniebla).
- Dual reflector **late models**: H7, H7, H3.
- Xsara Break (N2) single reflector: H4, H4, H1.
- Xsara Coupé (N0) single reflector: aparece en el PDF sin fila completa en el extracto consultado.

Bosch, lámparas incandescentes (Xsara/Coupé/Break 97-):
- Sencillo: H4, H4, H1 (cruce, carretera, antiniebla).
- Doble Variante 1: H7, H7, H1.
- Doble Variante 2: H1, H1, H1.

Foros (xsarausuarios.es): el Xsara I normal lleva H4 para cruce y carretera; el acabado Exclusive lleva faro de doble parábola (H7 + H7) y su mando enciende las dos a la vez; hay usuarios de Xsara I con dos H7 y otros con H4. Resumen: **en fase 1 el reparto no es único**; hay que mirar el faro.

Cómo distinguirlos en 10 segundos:
- Una sola bombilla por faro, casquillo con 3 patillas = H4 (faro sencillo).
- Dos bombillas por faro = doble óptica; 2 patillas cada una: H7 (variante 1) o H1 (variante 2). El antiniebla (cubierta/parachoques, H1) es independiente.

Consecuencias prácticas para fase 1:
- La cubierta es de **vidrio tallado** (no amarillea; se limpia). El degradado posible está **dentro**: reflector/parábola mate o quemada, que es lo que hace que un faro viejo alumbre poco. Comprobar con la bombilla fuera, linterna dentro: si el cromado está gris/oscuro o desconchado, la solución es faro nuevo.
- Faros nuevos de recambio localizados hoy: TYC H4 20-0034-05-2 (izq.) **71,49 €** y 20-0033-05-2 (der.) **70,99 €** en AUTODOC; ALKAR ~49,49–50,49 € (otras listas); doble H7/H1/H3 TYC 20-6258-05-2 **104,99 €** (AUTODOC, Xsara N1). Usados en Wallapop: 40–70 €.
- Bombilla H4: Osram NB220 H4 (B3 **80 / 200 h** por filamento; Tc 160 / 400 h) → ojo: la vida B3 del filamento de cruce es corta; Philips GT200 H4: 400 h, +200 %, 27,30–39,90 €; X-tremeVision Pro150 H4: hasta 450 h, +150 %.
- Bombilla doble óptica: 2×H7 por faro (4 bombillas). Las de carretera (H1/H7) se usan poco: ahí vale una estándar; el gasto gordo va en el cruce.
- Arnés de relés en H4: un relé por filamento y lado (o dos por lado, cruce + carretera) con fusible propio; el conector original solo manda señal. En doble óptica: 2 relés (uno por lado) para cruce y opcionalmente 2 para carretera.
- Led: mismas conclusiones (no hay Xsara en las listas Philips/Osram consultadas; con reflector de 26 años y vidrio tallado, además, el haz LED suele quedar peor repartido).

Lo que falta para cerrar el plan: saber si el faro tiene 1 bombilla (H4) o 2 (doble óptica) — una foto del faro o del casquillo lo decide.

---

## 11. Faro propuesto por el usuario: 6204R5 (21-12-2026)

Enlace y datos de la ficha del producto (extraídos de la página compartida):
- «6204R5 | Faro delantero CITROEN Xsara Fase 1 1997-2000 izquierdo» — «FARO DELANTERO CITROEN XSARA 1997-2000 OPTICA SIMPLE / IZQUIERDO», **50,17 € IVA incluido**.
- Lado: izquierdo (conductor). Regulación: **eléctrica**. **Tipo de lámpara: H4**. Característica: **óptica simple**.
- Referencias cruzadas: OE 6204R5; Autolux 095201I; Jumasa 38011055; Prasco CI4204804; Alkar 2745363.
- Fabricante: el campo aparece vacío en la página.

Comprobaciones de esa referencia:
- 6204R5 es el **número OEM de Citroën** para ese faro (buycarparts: «OEM Number CITROËN 6204R5»; el par derecho es 6205R5 según un listado de recambios). Alkar 2745363 aparece en el catálogo Alkar para Xsara (N1)/Break (N2) 4/1997–8/2000, izquierdo; su pareja derecha es **Alkar 2746363**.
- Alkar 2745363: lámparas W5W, H4, PY21W; hay versiones **con electromotor** y **sin electromotor** (en AUTODOC se ven ambas, con precios distintos). La ficha del enlace no aclara si incluye el motor de regulación de alcance: hay que preguntarlo. Si no lo incluye, se traslada el del faro viejo (la regulación de alcance de la fase 1 es eléctrica).
- Comparativa de precio de ese mismo faro (H4, fase 1, izquierdo): 50,17 € (el enlace) vs Alkar 2745363 a 58,49 € (AUTODOC Coupe, IVA 19 %), 68,28–88,99 € en recambioscoches; TYC 20-0034-05-2 a 71,49 €; Jumasa 38011055 a 91,88 £ (buycarparts). El precio del enlace es el más bajo de los localizados.
- Faro equivalente doble óptica (H7/H1, para Exclusive): Alkar 2751363/2752363; no es este.

Conclusión: si el faro que monta el coche es este (óptica simple H4), **la vía a seguir es la H4**: una bombilla por faro, relé por filamento y lado, Philips GT200 H4 o X-tremeVision Pro150 H4, y regulación del haz. Comprobar el par derecho y decidir si se cambian los dos (si los dos reflectores están degradados, mejor los dos para que el haz quede igualado).

---

## 12. Recomendación de bombilla H4 según uso (21-12-2026)

Uso declarado por el usuario: sale de casa a las 5:00 para trabajar; vuelve pasadas las 14:00 o a las 21:00 según turno; coche en garaje. Luces encendidas en un sentido del trayecto casi todo el año y en los dos en invierno.

Datos de la ficha Osram NIGHT BREAKER 220 H4 (ref. 64193NB220, PDF oficial descargado hoy):
- Potencia nominal 60/55 W (entrada máx. 75/68 W), tensión de prueba 13,2 V, casquillo P43t, longitud 82 mm.
- Flujo 1650/1000 lm; vida B3 80/200 h, Tc 160/400 h «filamento 1 / filamento 2».
- **Osram no dice qué filamento es el 1.** El orden del flujo (1650/1000 lm) y de la potencia (75/68 W) es carretera/cruce, así que lo razonable es que el filamento 2 (200 h B3 / 400 h Tc) sea el de cruce. Es una **inferencia**, no un dato del fabricante. Corrección a lo dicho antes: no consta que el cruce dure 80 h.

Philips RacingVision GT200 H4 (ref. 12342RGTS2, pack de 2): 3600 K, 1650 lm, 400 h, P43t-38, 60/55 W; precio par: 25,38 € (leonleds), 25,71–37,90 € (eBay), 27,30 € (Oscaro); 39,90 € la unidad en idealo.
Philips X-tremeVision Pro150: +150 %, hasta 450 h (dato Philips para H7).

Estimación de horas con luces (250 días laborables, ~60 km/día, cálculo propio):
- 0,7 h/día → ~190 h/año; 0,9 h/día → ~240 h/año; 1,1 h/día → ~290 h/año.
- GT200 (400 h Tc) → entre 2,1 y 1,4 años; Pro150 (450 h) → entre 2,4 y 1,6 años.
- Coste de la GT200 en el escenario medio (240 h/año, 1,7 años): ~14 €/año por el par.

Recomendación: **Philips RacingVision GT200 H4, pack de 2** (25–33 €), cambiando las dos a la vez y guardando la pareja vieja como repuesto de emergencia; alternativa igual de válida la Osram NB220 (12,49 € la unidad, 26,99 € el par en Amazon; medida estable a 40 min en el test de lux). No hay diferencia clara de vida entre ambas según ficha (400 h Tc de cruce).

---

## 13. Sustitución solo de bombillas en Xsara fase 1 (H4)

Decisión del usuario (21-12-2026): de momento solo cambiar las bombillas, sin relés ni faros.

Procedimiento de fuentes Xsara (xsarausuarios.es «Bombillas_XsaraII.pdf» y tutoría change_headlight_bulb_replacement; el Xsara I/Picasso con H4 va con clip de resorte, clubgsispain y vídeo Xsara Picasso):
1. Motor parado, llave fuera, mando de luces en neutro. Abrir capó.
2. Localizar la trasera del faro y retirar la tapa protectora (de goma o de plástico con giro de 90°; la sujeción de goma puede faltar).
3. Soltar el conector tirando de la pieza negra (terminal), nunca de los cables.
4. Liberar el clip de resorte: se empuja/se gira hacia el lado hasta soltarlo.
5. Sacar la bombilla tirando hacia atrás. No tocar el vidrio con los dedos (grasa → punto caliente → rotura); guantes o paño.
6. Montar la nueva en la misma posición: la pestaña del casquillo H4 encaja en la muesca; los 3 pins con el de en medio arriba en la mayoría de casos.
7. Volver a enganchar el clip, enchufar el conector con firmeza y cerrar la tapa.
8. Repetir en el otro lado, cambiar las dos a la vez.
9. Comprobar con el coche de cara a una pared: el corte del haz y que el vano de cada faro sea el mismo.

Comprobaciones al abrir: corrosión en el conector, conector flojo u oscuro (signo de calentamiento), y estado del reflector con la bombilla fuera.

---

## 14. Precios y disponibilidad comprobados (21-12-2026, web)

Philips RacingVision GT200 H4 (12342RGTS2) — prácticamente sin stock en España:
- LeonLeds: el producto ya no está en su catálogo (la URL redirige al listado de halógenas); el precio 25,38 € que aparecía en el buscador es un índice viejo.
- Todoparatucoche: agotada. Amador Marín: sin stock. Lubricantes-online: no disponible. Winparts.eu: 34,67 € IVA incl., «Not available». Valostore: 28,11 €, disponibilidad desconocida.
- Lo que queda con stock: eBay (AUTODOC_Shop) 32,69 €; Amazon Marketplace 51,99 €.

Osram Night Breaker 220 H4 pack 2 (64193NB220-2HB):
- Amazon.es `https://www.amazon.es/dp/B0D4QT2YGM`: 25,99 € (ARS Sport, «Available», envío 5-6 días, entrega 5-ene, envío gratis) y 27,74 € (Autodomus, «In stock»). Nº1 en bombillas halógenas, 300+ vendidos/mes.
- Autodoc.es: 26,99 € + gastos de envío. Recambioscoches.es: 23,96 € + 9,95 € envío (<120 €) = 33,91 €. Klarna agrega ofertas 23,96-37,18 € (el «precio incluye envío» de Klarna no coincide con la página de portes de la tienda).
- eBay: 2x NB220 26,94 € «envío gratis».

Fuentes: idealo.es, klarna.es, recambioscoches.es/entrega, amazon.es (extraído 21-12-2026).

### Con Amazon Prime (21-12-2026, 22:30 CET)

Con Prime el envío ya está pagado → el total es el precio del artículo, y el envío deja de discriminar entre tiendas.
- NB220 H4 duo en Amazon.es: 25,99 € (ARS Sport, envío gestionado por el vendedor: 5-6 días), 27,74 € (Autodomus, en stock); la tienda oficial OSRAM en Amazon marca 26,99 €. Desde fuera de la cuenta no se puede ver qué oferta lleva sello Prime; el usuario lo ve en la ficha.
- Dos unidades sueltas: 2 × 12,49 € = 24,98 € + portes (Autodoc, fuera de Prime) = 34,93 €.
- GT200 H4 sigue sin stock en Amazon.es (solo aparece la H7 a 45,54 €).
- Coste anual del par a 26,99 €: 12,9 € (2,1 años) / 15,9 € (1,7 años) / 19,3 € (1,4 años).

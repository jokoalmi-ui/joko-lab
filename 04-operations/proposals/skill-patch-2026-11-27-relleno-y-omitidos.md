---
title: "Parches de skill/script propuestos — revisión de fallos 2026-11-27"
type: proposal
status: applied_partial
created: 2026-11-27
origin: lpa/incidentes/revision-fallos-2026-11-27.md
applied: "P1(A), P2, P4.1, P4.2 — aplicados y verificados 27/28-11-2026 · P3 staged, pendiente de /skills pending"
verified_at: 2026-11-28
---

# Parches — 2026-11-27 (aplicación parcial verificada)

Estado real, no el previsto: P1 opción A, P2 y P4 (puntos 1 y 2) están aplicados en disco con backup `.bak-20261127` al lado, y verificados contra datos reales. P3 sigue staged, a la espera de aprobación. P4 punto 3 (IDs) descartado.

Evidencia del cierre (28-11-2026 09:16 CET):
- `hermes cron run 41a1a42060f4` → `Ran now: succeeded.` · ejecución `completed`, sin error.
- Las 5 filas de `cron_incidents` pasaron a `resolved` con `closed_at = 2026-11-27T20:00:53.711175+01:00`; abiertas hoy: 0.
- La corrida nocturna real del 27-11 22:31 escribió `sesiones-delta-20261126.jsonl` (día consolidado, no día de corrida): el productor ya nombra con la clave correcta.

---

## P1 · `registrar_hel_diario.py` / `consolidador_sesiones.py` — el relleno con la clave del día consolidado

**Problema (CP-021, D1):** el productor nombra el delta con el día en que corre; el consumidor lo busca con el día que consolida. Un día rellenado hacia atrás no tendrá nunca su fichero → 5 alertas abiertas que no pueden cerrarse y el registro HEL 5 días en `error`.

**Cambio propuesto (2 alternativas, la 2 es más barata):**

```python
# A) consolidador_sesiones.py:121 — nombrar por el día consolidado
#    (requiere pasar la fecha objetivo al bloque que escribe el delta)
delta = f"sesiones-delta-{fecha_consolidada.strftime('%Y%m%d')}.jsonl"

# B) registrar_hel_diario.py:161 — aceptar el resumen como prueba de consolidación
resumen = METRICS / f"resumen-dia-{d.isoformat()}.md"
if delta.exists() or resumen.exists():
    ...
```

**Riesgo:** bajo (lectura/escritura de artefactos de métricas). **Afecta a:** 1 job nocturno (`9474f6f3d224`, `41a1a42060f4`). **No afecta a n8n.** Reversible copiando el `.py` a `.bak-20261127`.

**Verificación exigida tras aplicar:** una corrida del consumidor sin alerta nueva **y** cierre de las 5 filas abiertas (`41a1a4_53fe81424de9`, `3b5a368324a6`, `76274cbbd17d`, `b9a7d1405498`, `3b59160d7052`). Sin ese cierre no se puede decir que funcionó.

---

## P2 · `tools/llm_as_judge.py` — la causa del `omitido` va al artefacto

**Problema (F5, D2):** 3 de 8 informes salen `GATE OK_INTERNO` + `CALIDAD: omitido` sin explicar por qué. La causa existe, pero solo en stdout del proceso.

**Cambio propuesto:** donde hoy imprime `[juez] <modelo> no cargado — omitido`, además **devolver el motivo** para que el informe escriba:

```
CALIDAD: omitido (juez no cargado: openai/gpt-oss-20b — lms load falló)
```

**Riesgo:** bajo (solo texto del informe). **Afecta a:** `67d5fcc5b69e` (informe diario 09:00).

---

## P3 · skill `perfume-del-dia` — declarar siempre cómo se comprobó y dejar traza

**Problema (F4, CP-020):** 7/7 fichas traen la medición numérica (bien), pero 1 afirma «verificado por visión leyendo X» sin traza positiva, y el fallback por `curl` no deja rastro.

**Parche staged en `~/.hermes/skills/joko-lab/perfume-del-dia/SKILL.md`** (añadir al bloque de verificación, sin tocar la norma v8):

```markdown
### Declaración obligatoria del chequeo (27-11-2026)

Toda ficha declara EN EL TEXTO una de estas tres, y nada más:
1. `Visibilidad del frasco (medida)`: con fondo_L, tapón X:1, cuerpo Y:1, claros %.
2. `Medido + visión atómica`: si además se leyó texto de la etiqueta, citar la cadena
   leída y la VÍA usada (`vision_analyze` o `glm-4.6v-flash` por API en :1234).
3. `Sin verificación visual`: por qué (modelo no carga / timeout), y qué se midió en su lugar.

Prohibido escribir «verificado por visión» sin citar la cadena leída y la vía.
```

**Riesgo:** bajo (texto). **Afecta a:** `8bf412ac2ba3` (ficha diaria 21:00). **No cambia** el pipeline de imagen ni la norma de legibilidad.

---

## P4 · `tools/registrar_leccion.py` — tres defectos de instrumento

1. `_backup()` usa `.bak-20260814` **fijo** → cada escritura pisa la copia anterior (RULE-008 incumplida de facto).
2. `TZ = timezone(timedelta(hours=2))` **fijo** → en invierno sella con +1 h de desfase.
3. `_proximo_id()` devuelve prefijo `LEC-20260814` **fijo** → los IDs no indican su fecha real.

**Cambio propuesto:** `datetime.now().astimezone()`, backup con `strftime('%Y%m%d')` y prefijo con la fecha del día.

**Riesgo:** bajo, pero **cambia los IDs** del ledger (43 filas ya escritas con prefijo `LEC-20260814`). Si se aplica, decidir antes si se renumeran o se deja el histórico como está. **Recomendación:** arreglar solo 1 y 2; dejar 3 (IDs) como están para no romper referencias.

---

## Lo que NO se propone tocar

- `docker-compose.yml` del stack, `n8n`, ni ningún servicio.
- La norma de legibilidad v8 «SIN CAJAS» ni las puertas `norma_legibilidad.py` / `qa_maqueta.py` / `validar_ficha_preenvio.py`.
- La retención de `executions.db` (decisión de configuración del motor de cron, no del lab).
- El modo de `vision_analyze`: solo se propone que **registre el éxito**, no cambiar de modelo.

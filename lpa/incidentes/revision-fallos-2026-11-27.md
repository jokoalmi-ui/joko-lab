---
title: "REVISIÓN DE FALLOS — 2026-11-27 (ciclo semanal LPA, D0/INC-005)"
type: knowledge
---

# REVISIÓN DE FALLOS — 2026-11-27

> **Fecha real de ejecución:** 2026-11-27 14:31 CET (`date` = `2026-11-27 14:31:00 CET (viernes)`). Host `up 2 days, 7 hours, 30 minutes` (`uptime -s` = 2026-11-25 07:05:09).
> **Ventana revisada:** 2026-11-20 14:30 → 2026-11-27 14:30 (7 días).
> **Fuente:** `~/.hermes/cron/executions.db` en **solo lectura** (`mode=ro`): `executions` (1.001 filas) y `cron_incidents` (38 filas); `jobs.json`; artefactos de `~/.hermes/cron/output/{67d5fcc5b69e,8bf412ac2ba3,264c02dae003,bbc1d841e8a7}/`; `journalctl --user` (boots, cierres, gateway, visión); `04-operations/reports/202611{20..27}-informe-local.txt`; `04-operations/metrics/sesiones/`; `04-operations/metrics/respuestas_hel.jsonl`; código de `~/.hermes/scripts/consolidador_sesiones.py`, `tools/registrar_hel_diario.py`, `tools/llm_as_judge.py` y `tools/registrar_leccion.py`; `nvidia-smi` y la lista de modelos de LM Studio `:1234` (solo lectura).
> **Ningún servicio tocado. Ningún modelo cargado. Ningún fichero de producción modificado.**
> **Escrituras:** esta acta; **1 patrón nuevo** en incubación (`CP-021`); **4 reexámenes** (`CP-013`, `CP-017`, `CP-018`, `CP-020`) con backup RULE-008 `.bak-20261127`; **4 lecciones** en el ledger (con backup previo `lecciones_ledger.jsonl.bak-20261127`, 39 → 43 filas); **1 parche de skill staged** en `04-operations/proposals/skill-patch-2026-11-27-relleno-y-omitidos.md` — **pendiente de aprobación, no aplicado**.

---

## 0. Incidentes de la ventana (paso 1)

**No hay ningún `*-incidentes.md` nuevo en `lpa/incidentes/` desde el 01-09-2026.** El único fichero narrativo sigue siendo `2026-09-01-incidentes.md`. **No se fuerza ninguna promoción por ese frente.**

`cron_incidents`: **38 filas** (33 en el acta anterior), **5 abiertas**. Las 5 nuevas de la ventana son del **mismo job** y todas siguen abiertas:

| id | first_seen | estado |
|---|---|---|
| `41a1a4_53fe81424de9` | 2026-11-23 07:06:03 | detected |
| `41a1a4_3b5a368324a6` | 2026-11-23 22:35:59 | detected |
| `41a1a4_76274cbbd17d` | 2026-11-25 07:06:02 | detected |
| `41a1a4_b9a7d1405498` | 2026-11-25 22:35:57 | detected |
| `41a1a4_3b59160d7052` | 2026-11-26 22:35:57 | detected |

Todas del job `41a1a42060f4` (`registrar-hel-diario`), `failure_type=script`, `Script exited with code 2`, con el mismo texto: `AVISO <día>: sin sesiones hoy ... PERO state.db tiene N sesiones — falta consolidar` + `ALERTA: hay dias con sesiones en state.db y sin fichero consolidado`.

**Incidencias cerradas en la ventana: 1** — `bbc1d8_a5731c9ceec0` (empleo), cerrada el **2026-11-21 18:05:29** (ver F2).

`executions`: 999 `completed`, **1 `failed`** (`531c4c024f8d…`, job `41a1a42060f4`, 26-11 22:35:57), **1 `running`** (esta propia revisión, `859d71ddc5dd…`, 27-11 14:30:57), 0 `missed`.

---

## 1. Actividad de la ventana (contexto verificado)

- **Arranques: 4 dentro de la ventana** (`journalctl --user --list-boots`): 22-11 14:30:58; 23-11 07:05:23; 24-11 22:27:26 (tras un apagón de 25 s); 25-11 07:05:19 (el actual). El boot `-4` ya estaba en marcha al abrir la ventana (17-11 22:33:44 → 22-11 14:30:30): **4 d 15 h 47 m de racha**, la más larga de las últimas semanas.
- **Cierres ordenados:** 22-11 21:38:54, 24-11 22:27:01 y 24-11 22:29:32 (`Shutting down`).
- **Gateway:** 4 `UNCLEANLY` (`suspected_oom=False`, rss 372–522 MB de 31,6 GB): 22-11 14:31:06, 23-11 07:05:30, 24-11 22:27:34, 25-11 07:05:25.
- **Jobs:** 66 en `jobs.json`, 62 activos; **63 `ok`, 1 `error`, 2 `None`**. El único `error` es `41a1a42060f4`. El consolidador (`9474f6f3d224`) lleva `repeat.completed=104`, `failure_streak=0`.
- **Informe diario:** 8 artefactos (20→27-11), 8/8 con `GATE … (OK_INTERNO)`. `CALIDAD`: 5.0 · 4.73 · 4.8 · **omitido** (23) · **omitido** (24) · 4.8 · 4.33 · **omitido** (27).
- **Fichas:** 7 corridas (20→26-11; la última produce la ficha del 27). Arranques 21:21, 21:25, 21:27, 21:33, 21:37 sobre un slot de 21:00 → **21–37 min de latencia**, sin umbral validado para llamarla fallo (RULE-015).
- **Telegram:** degradado 4 veces, todas alrededor de las 00:00 (21, 24, 26 y 27-11), `heartbeat probe` → `Timed out`.
- **GPU en el momento del acta:** RTX A2000 12 GB, **562 MiB / 12.282 MiB**, 0 % de uso, 36 °C.

---

## 2. Fallos y hallazgos de la ventana

### F1. [CP-018 · 5 ocurrencias nuevas en un solo job] El registro cuenta una causa tantas veces como días dura

Las 5 filas abiertas tienen **5 `error_sig` distintas** porque el mensaje lleva dentro el día y el número de sesiones. Resultado medido: **5 incidencias abiertas** donde hay **2 días perdidos y 1 causa**. Cualquier recuento de «incidencias de la semana» está inflado ×2,5 y ninguna fila acumula historia con las demás. Acumulado del patrón: **12 filas para 2 defectos** (7 del informe diario 01→02-11 + 5 del HEL 23→26-11), **12 firmas distintas, 0 reutilizadas**.

### F2. [ACIERTO · primer cierre con reparación verificada] El OAuth de Gmail se arregló y el pipeline lleva 6 días seguidos

`bbc1d841e8a7` (empleo) falló el 20-11 18:05 con `invalid_grant: Token has been expired or revoked` y **volvió a funcionar el 21-11 18:05**. Desde entonces: **6 corridas diarias consecutivas** (21→26-11), todas `ok`, con producto real (`total_en_bd` 4.876 → 5.372) y **0 `invalid_grant`** en la ventana. El cierre coincide con un cambio de credencial, no con «dejó de tener trabajo»: es el contraste que CP-017 pedía desde hace tres semanas.

**Corrección al acta anterior:** el acta del 20-11 afirmaba que ese fallo «no tiene fila en `cron_incidents`». **Sí la tenía**: `bbc1d8_a5731c9ceec0`, `first_seen` 24-10 18:02, `last_seen` 20-11 18:05, `closed_at` 21-11 18:05. Lo que no se puede confirmar es que el fallo del 19-11 abriera fila propia: la deduplicación por firma hace que una fila vieja **absorba** la recurrencia, así que «sin fila» y «fila antigua actualizada» se leen igual desde fuera.

### F3. [CP-021 NUEVO + CP-013] Dos noches perdidas producen dos agujeros permanentes y cinco alertas que no cerrarán

El slot del consolidador (22:30) cayó dentro del apagado el **22-11** (apagado 21:38:54) y el **24-11** (apagado 22:29:32). El productor rellenó los dos días al día siguiente —`resumen-dia-2026-11-22.md` (33 sesiones) y `resumen-dia-2026-11-24.md` (18 sesiones) existen— pero **nombrando el delta con el día en que corrió** (`consolidador_sesiones.py:121`), mientras el consumidor busca **el nombre del día consolidado** (`registrar_hel_diario.py:161`). Los ficheros `sesiones-delta-20261122.jsonl` y `sesiones-delta-20261124.jsonl` **no existen y no existirán nunca**: ese día ya no se vuelve a ejecutar. Se abre **CP-021** (el relleno no repara si cambia la clave).

**Daño colateral medido:** `registrar-hel-diario` lleva **`last_status=error` desde el 23-11** y `respuestas_hel.jsonl` **no se escribe desde el 25-11 22:35**. Cinco días de registro diario en rojo por 2 días sin su nombre, no por 5 causas.

### F4. [CP-020 · el patrón se parte en dos] La medición sustituyó al VLM en el contraste; la pregunta atómica sigue sin traza

- **La mitad buena, y es la primera cadena cerrada del eslabón de visión:** **7 de 7** corridas traen la sección «Visibilidad del frasco» con cifras medidas y su `vis.json` (27-11: `fondo_L 100,61 · tapón 1,41:1 · cuerpo 4,64:1 · claros 26,86 %`). En 2 (23 y 24-11) se declara explícitamente que es medición y no VLM. El contraste ya no se le pregunta a un instrumento que no sabe medirlo.
- **La mitad rota:** el 25-11 la ficha afirma «**Verificado por visión leyendo «BLACK TIE / CELINE / PARIS»**» y el journal de ese día solo contiene `21:23:12 Auxiliary vision (async): timed out after 180.0s`. **0 trazas positivas** en toda la ventana; la vía `glm-4.6v-flash` por `curl` no deja rastro. La afirmación es **indistinguible de una invención**.
- **Fallos de carga a la baja:** **8** líneas `exited before becoming healthy` (22, 23 y 26-11) frente a **34** la semana pasada; 23 líneas de error de visión en 6 días. `google/gemma-4-12b-qat` sigue apareciendo en la lista de LM Studio como `not-loaded`.

### F5. [CP-010 · 3 de 8 informes sin juez] El gate sale verde con el juez ausente y sin decir por qué

`CALIDAD: omitido` en los informes de **23, 24 y 27-11** (3 de 8). La causa está fuera del producto: `tools/llm_as_judge.py:154` imprime `[juez] <modelo> no cargado — omitido (VRAM insuficiente o lms load falló)` **a la salida del proceso, no al artefacto**. El informe queda con `GATE OK_INTERNO` y sin veredicto de calidad, sin una línea que explique la ausencia. Es la variante del patrón CP-010 que faltaba: **no es que el instrumento mienta, es que no corre y su ausencia se etiqueta como neutra**.

### F6. [CP-016 · sin cambio] El vigilante sigue sin serie y dentro de lo vigilado

`264c02dae003` retiene **50 ficheros, el más antiguo `2026-11-27_01:14:07`** ⇒ **≈13 h de serie**. No cubre una noche completa y sigue corriendo dentro de `hermes-gateway.service`, el mismo proceso cuyas 4 muertes sucias debería detectar. Su silencio no es evidencia.

### F7. [NUEVO · rutas que no existen] Dos invocaciones con el usuario mal escrito en 8 días

- 26-11 21:04:12: `media file not found: '/home/joko-almi/joko-lab/research/infografias/perfume-del-dia-20261127/pack_octubre.png'` (**`joko-almi`**).
- 20-11 (acta anterior, F1): ruta con **`jokoaml`**.

El patrón es el mismo: el agente compone una ruta absoluta de memoria en vez de resolverla, y el fallo llega como «fichero no encontrado», que se puede leer como fallo del fichero. 2 ocurrencias en 2 semanas, mismo mecanismo, usuarios distintos mal escritos.

### F8. [CP-017 · mecanismo nuevo] La incidencia que no puede cerrarse

Las 5 filas de F1 llevan abiertas entre 1 y 4 días y **no cerrarán nunca**: no hay corrida sana que las cierre (`resolved` no aplica) y no caducan como las del 12-11 (el consumidor no deja de mirar). El registro no tiene estado para «falso positivo estructural». Cuarto mecanismo documentado del patrón, tras «corrida sana», «cierre al re-ejecutar» y «salida de ventana».

### F9. [D5 del acta anterior, confirmado] La retención de `executions` sigue desarmando el registro

1.001 filas cubren **2026-11-26 20:48:57 → 2026-11-27 14:30:57 = 17 h 42 min**. Idéntico al acta anterior (17 h 42 min) y por debajo de las 44 h de hace dos semanas. **0 `missed` visibles no significa 0 `missed`**: significa que el registro no llega tan atrás.

### F10. [INSTRUMENTO · nuevo defecto] El backup RULE-008 del ledger de lecciones tiene nombre fijo

`tools/registrar_leccion.py` (`_backup`) escribe siempre `.bak-20260814`. Cada `add` **sobrescribe la copia anterior**, así que el backup nunca contiene el estado previo a la escritura más reciente: contiene el de la primera escritura de esa herramienta con ese nombre. RULE-008 pide copia fechada; esto no lo cumple. En este ciclo se ha hecho a mano (`lecciones_ledger.jsonl.bak-20261127`) antes de escribir.

### F11. [DUDOSO] La detección de días sin consolidar no se puede separar de «no hubo respuestas»

La corrida del 26-11 imprime `2026-11-25: 0 nuevas respuestas` y `ledger 248979->248979 bytes`. Con el job en `error` y el ledger congelado desde el 25-11 22:35, **no es posible distinguir** «no había respuestas que registrar» de «el registro no corre» con la traza actual. Se anota como dudoso, no como fallo.

---

## 3. Decisiones D0..D10

**D0 — Fuente y alcance.** Sin `*-incidentes.md` nuevos desde el 01-09. Se revisan `cron_incidents` (38), `executions` (1.001), `jobs.json` (66), 8 informes, 7 fichas, boots, gateway, visión, sesiones y el código de los 4 eslabones implicados. **No se fuerza ninguna promoción por falta de material narrativo.**

**D1 — CP-021: se abre patrón nuevo en incubación, sin ascenso.** 3 ocurrencias medidas (12, 22 y 24-11), 2 disparadores distintos (apagado nocturno vs reinicio dentro del slot), 5 alertas no cerrables y un producto 5 días en rojo. **No asciende**: un solo par productor/consumidor y el arreglo no está aplicado, así que no hay contraejemplo medido. Falsación escrita en el propio CP (3 condiciones, todas ejecutables).

**D2 — F5: lección, no patrón nuevo.** El «omitido sin causa» es una variante de CP-010 (instrumento que no corre), no un principio distinto. Se registra lección y se propone parche de skill **staged**.

**D3 — F7: lección, no patrón.** 2 ocurrencias en 2 semanas es el mínimo, pero las dos están en el mismo flujo (ficha) y no hay contexto distinto: se registra lección y se añade a la checklist del ciclo. Si aparece una tercera en otro flujo, se abre CP.

**D4 — F2: se anota el primer cierre con reparación verificada.** No abre ni cierra patrón. Se corrige por escrito el dato del acta anterior (la fila **sí** existía) y se fija el criterio: **un cierre es defendible cuando la corrida siguiente produce producto, no cuando el job devuelve `ok`**.

**D5 — F9: la retención ya no es un aviso, es un techo.** 17 h 42 min, idéntico a la semana pasada. Mientras el registro no llegue a 7 días, **ningún recuento semanal de `missed` es defendible** y toda incidencia cerrada por «corrida sana» se apoya en una ventana que no cubre la semana. Se deja por escrito, sin tocar la configuración (decisión del usuario).

**D6 — F6: sin cambio.** El watchdog sigue sin serie (13 h) y dentro del servicio vigilado. Sin acción; sigue E0.

**D7 — F10: defecto de instrumento, se registra y se compensa a mano.** No se parchea `registrar_leccion.py` en este ciclo (herramienta compartida, sin autorización). Mientras siga así, **el ciclo hace la copia fechada a mano** antes de cada escritura.

**D8 — Revisión mensual: no toca.** Hoy es la semanal. La mensual es job aparte (`b2c498369692`, `30 13 2 * *`); la próxima cae el **2026-12-02 13:30**. **No se promueve nada a `KNOWN.md`/`HYPOTHESIS.md`.**

**D9 — Recomendaciones, sin ejecutar.**
1. Que el delta de relleno se nombre por el **día consolidado** (o que el consumidor acepte `resumen-dia-<fecha>.md` como prueba). Es el arreglo más barato del lab: 1 línea de código y desbloquea 5 alertas y el registro HEL. **Requiere autorización** (`consolidador_sesiones.py` y `registrar_hel_diario.py` son producción).
2. Que `llm_as_judge.py` escriba la causa del `omitido` **en el artefacto**, no solo en stdout.
3. Que `registrar_leccion.py` feche el backup con la fecha real (y corrija el `TZ = timedelta(hours=2)` fijo, que hoy sellaría a UTC+02 mientras el host está en UTC+01).
4. Control de VRAM para `gemma-4-12b-qat` **ahora que la GPU está vacía** (562 MiB): separaría «no cabe» de «el GGUF no arranca». Requiere cargar un modelo.
5. Traza de éxito en `vision_analyze` (sigue pendiente desde el 20-11).

**D10 — Escrituras del ciclo.** Acta nueva; **CP-021 creado**; reexámenes en `CP-013`, `CP-017`, `CP-018` y `CP-020` con backup `.bak-20261127`; **4 lecciones** en `lecciones_ledger.jsonl` (backup `lecciones_ledger.jsonl.bak-20261127`, 39 → 43 filas); **1 parche de skill staged** en `04-operations/proposals/skill-patch-2026-11-27-relleno-y-omitidos.md`, **no aplicado**. **Sin commit. Sin tocar servicios, contenedores, n8n, cron ni `tools/` en producción.**

---

## 4. Estado de la cadena incidente → lección → mejora

- **Gmail / empleo** → fallo del 20-11 → **reautorización** → **6 corridas con producto**: **cadena cerrada y verificada**. Primera del mes.
- **Visión (contraste)** → 3 semanas de fallos → lección de la batería → **instrumento numérico en 7/7 fichas**: **cadena cerrada en ese eslabón**.
- **Visión (atómica)** → afirmación sin traza → **CP-020** → **sin mejora**: la traza de éxito sigue sin existir y la vía `curl` no registra nada.
- **HEL / consolidador** → 2 noches perdidas → lección 37 + **CP-021** → **mejora identificada y no aplicada** (1 línea); el producto lleva 5 días en rojo.
- **Informe diario** → juez ausente 3/8 → **CP-010 variante** → mejora identificada (causa al artefacto), no aplicada.
- **Gateway / vigilante** → 4 UNCLEANLY, serie de 13 h → **CP-016** → sin antídoto conocido.
- **Registro de incidencias** → 12 filas / 2 defectos → **CP-018** → el recuento de incidencias **no es una métrica** hasta que la firma sea estable.

---

## 5. Lecciones registradas (ledger, 27-11)

Fichero `04-operations/metrics/lecciones_ledger.jsonl`, filas **40–43** (backup manual `.bak-20261127`, 39 filas previas):

| # | Dominio | Lección |
|---|---|---|
| 40 | proceso | Un relleno que se guarda con la clave del día en que corre deja el día reparado permanentemente perdido para el consumidor (F3) |
| 41 | observabilidad | Un gate que no puede ejecutarse y se etiqueta «omitido» deja el producto en verde sin veredicto y sin causa (F5) |
| 42 | proceso | Componer una ruta absoluta de memoria produce «fichero no encontrado» y se lee como fallo del fichero, no del agente (F7) |
| 43 | instrumento | Un backup con nombre fijo se sobrescribe a sí mismo: no hay copia previa real (RULE-008) (F10) |

**Patrones promovidos a `pattern-incubator/`: 1** (CP-021, decisión D1) — 3 ocurrencias y 2 disparadores distintos.
**Patrones descartados: 0.** **Patrones con reexamen y sin ascenso: 4** (CP-013, CP-017, CP-018, CP-020): ninguno cumple su falsación escrita, y por tanto **ninguno sube de nivel**.

---

## 6. Próxima revisión

**Viernes 2026-12-04, 14:30 CET** (motor `lpa-revision-incidentes-semanal`, id `05de86a93257`, `30 14 * * 5`). Comprobaciones mínimas:
1. ¿Siguen abiertas las 5 alertas de `41a1a42060f4`? Si el 04-12 siguen ahí sin reparar, el daño pasa de «producto bloqueado» a «registro inservible» y CP-021 sube de gravedad.
2. ¿Se autorizó el arreglo del nombre del delta? Si se aplicó, medir la falsación nº 1 de CP-021 (¿cesan las alertas sin que el día se re-ejecute?).
3. ¿Cuántos `CALIDAD: omitido` en los 7 informes? Si son ≥3 otra vez, el juez no es opcional: es un gate roto.
4. ¿Aparece la **primera traza positiva** de `vision_analyze` (modelo cargado + análisis devuelto)? Sigue a 0 desde el 13-11.
5. ¿Se repite una ruta con usuario mal escrito (F7)? A la tercera en otro flujo, abre CP.
6. Retención de `executions`: si sigue ≈18 h, dejar de contar `missed` como métrica semanal.
7. Vigilante: ¿sigue en 50 ficheros / 13 h?

---
type: candidate_pattern
id: CP-021
status: incubating
created: 2026-11-27
confidence: E0 (3 días distintos en 2 jobs encadenados: 12-11, 22-11 y 24-11; un solo lab y un solo par productor/consumidor)
domain: automatizacion-del-lab / observabilidad
---

# CP-021 · El relleno de una ejecución perdida se guarda con la clave del día en que corrió, no del día que repara: para el consumidor el día sigue perdido

> **Estado:** Incubación (E0→E1)
> **Fecha:** 2026-11-27
> **Origen:** Ciclo semanal LPA, ventana 20→27-11-2026 (acta `incidentes/revision-fallos-2026-11-27.md`, decisión D2). Medido en solo lectura sobre `04-operations/metrics/sesiones/`, `~/.hermes/cron/executions.db`, `journalctl --user --list-boots` y el código de `~/.hermes/scripts/consolidador_sesiones.py` y `tools/registrar_hel_diario.py`.
> **Nivel de confianza:** E0 (tres días y dos disparadores distintos, más un producto bloqueado 5 días; pero **un solo par productor/consumidor** y el arreglo no está aplicado, así que no hay contraejemplo medido)

---

## 1. Qué ocurrió

La cadena de consolidación de sesiones tiene dos jobs encadenados:

- **Productor** — `consolidador-sesiones` (`9474f6f3d224`), slot único `30 22 * * *`. Escribe `sesiones-delta-YYYYMMDD.jsonl` y un `resumen-dia-<fecha>.md`.
- **Consumidor** — `registrar-hel-diario` (`41a1a42060f4`), slot `35 22 * * *`. Comprueba que existe el delta **del día que consolida**.

El productor nombra el delta con el día en que **corre**, no con el día que **consolida**: `consolidador_sesiones.py:121` → `f"sesiones-delta-{hoy.strftime('%Y%m%d')}.jsonl"`. El consumidor busca el nombre del día consolidado: `registrar_hel_diario.py:161` → `f'sesiones-delta-{d}.jsonl'`.

Consecuencia: **cuando una noche se pierde (host apagado en el slot) y el productor rellena al día siguiente, el contenido del día perdido sí queda (resumen con sus cifras), pero el fichero que el consumidor busca no existirá nunca.** El relleno no es idempotente respecto de la clave del consumidor.

Dos noches perdidas en esta ventana, dos disparadores distintos:

| Día | Por qué se perdió el slot de 22:30 | Qué dejó el relleno |
|---|---|---|
| 2026-11-22 | apagado ordenado a las **21:38:54** | `resumen-dia-2026-11-22.md` (33 sesiones, escrito 23-11 22:31) + `sesiones-delta-20261123.jsonl`. **No existe `sesiones-delta-20261122.jsonl`** |
| 2026-11-24 | reinicio 22:27:01→22:27:26 y apagado definitivo a las **22:29:32** | `resumen-dia-2026-11-24.md` (18 sesiones, escrito 25-11 22:31) + `sesiones-delta-20261125.jsonl`. **No existe `sesiones-delta-20261124.jsonl`** |

## 2. Evidencia que lo respalda

1. **Los deltas del resto de días sí llevan su nombre**: 20, 21, 23, 25 y 26-11 tienen `sesiones-delta-202611XX.jsonl` con mtime del mismo día a las 22:30–22:31. Faltan exactamente los dos días en que el host estaba apagado en el slot.
2. **El contenido del día perdido existe y es correcto**: `resumen-dia-2026-11-22.md` declara «Sesiones del dia 2026-11-22: 33» y `resumen-dia-2026-11-24.md` «Sesiones del dia 2026-11-24: 18». Lo que falta es la clave, no el dato.
3. **El consumidor alerta por lo que no puede existir**: 5 filas en `cron_incidents` (23-11 07:06, 23-11 22:35, 25-11 07:06, 25-11 22:35, 26-11 22:35), todas `detected` y **abiertas**, todas con el mismo texto: `AVISO <día>: sin sesiones hoy ... PERO state.db tiene N sesiones — falta consolidar`. La recomendación que imprime (`tools/mantenimiento/reconsolidar_rango.py`) no resolvería el aviso, porque volvería a escribir un delta con el nombre del día en que corre.
4. **El producto del consumidor queda en rojo**: `jobs.json` marca `registrar-hel-diario` con `last_status=error` desde el 23-11 (antes venía `ok`), y `04-operations/metrics/respuestas_hel.jsonl` no se escribe desde el **25-11 22:35**. Cinco días con el registro diario en error no por 5 causas, sino por 2 días sin su nombre.
5. **Tercera ocurrencia previa (12-11)**: en la ventana 13→20-11 este mismo mecanismo produjo 3 alertas, **2 de ellas falsas** (el resumen del 12-11 ya existía), y se cerraron no por reparación sino al salir de la ventana de 3 días del consumidor (`revision-fallos-2026-11-20.md`, F3).
6. **Contraste que sí funciona en el mismo directorio**: los días que el productor ejecutó a su hora no generan ninguna alerta. El fallo no está en la consolidación, está en la clave del artefacto de relleno.

## 3. Contradicciones o limitaciones

- **Los dos disparadores comparten familia con CP-013** (jobs en la ventana de apagado). CP-013 explica *por qué* no corre a su hora; CP-021 explica *por qué el relleno posterior no repara*. Sin CP-013 no hay relleno; sin CP-021 el relleno no sirve. Se declara la relación para que la revisión mensual decida si se fusionan o si CP-021 es un corolario de CP-013.
- **Un solo par productor/consumidor** en el lab. La generalidad depende de encontrar otro caso donde un job de relleno escriba con la clave del día de ejecución (no medido aún: `reconsolidar_rango.py`, `backups`, `informe-diario`).
- **El consumidor podría estar defendiendo lo correcto**: exigir el delta bruto del día como evidencia no es un capricho. Lo que no sostiene es exigir **el nombre**, cuando el resumen del día ya prueba que la consolidación ocurrió. El patrón no dice «el consumidor debe aceptar cualquier cosa»: dice que **su prueba debe ser de contenido o de fecha declarada, no de nombre de fichero**.
- **Frontera con CP-014 (fallo en cadena se registra en el consumidor)**: allí el fallo del productor se ve en el consumidor; aquí el productor **funcionó** (el relleno se hizo) y el consumidor igualmente grita. Es un falso positivo estructural, no un fallo propagado.
- **No medido**: si `hermes sessions export` permite reconstruir un delta con fecha arbitraria sin tocar código (no se ha probado ninguna reconstrucción, por no escribir en producción).

## 4. Principio que parece emerger

> **Un relleno no repara si cambia la clave.** Cuando una tarea se recupera tarde, lo que la hace equivalente a la ejecución perdida no es que el contenido exista: es que exista **bajo la misma clave que el consumidor ya busca** (el mismo nombre de fichero, la misma fila, la misma fecha declarada). Si el artefacto de relleno se nombra por el día en que se ejecutó, el productor puede haber hecho todo el trabajo y el consumidor seguirá viendo el hueco — y el hueco será permanente, porque el día reparado ya nunca volverá a ejecutarse.
>
> Corolario operativo: **la recuperación de una tarea programada es parte del diseño de la tarea**, no del planificador. Al definir un job con slot único hay que responder dos preguntas: qué pasa si el slot no ocurre, y con qué clave se escribe lo que se rellena después.

## 5. ¿En qué otros proyectos podría aplicarse?

- **Cualquier cadena de jobs por día** (ETL, backups, informes): el relleno debe escribir con la fecha de negocio, no con la de ejecución.
- **Sistemas de migración con checkpoints**: un checkpoint nombrado por la corrida y no por la unidad de trabajo obliga a reprocesar o a duplicar.
- **Repositorios de conocimiento con idempotencia por nombre** (notas diarias, actas, ledgers): el nombre es la clave de deduplicación.
- **Diseño de APIs idempotentes**: el `Idempotency-Key` debe derivarse del hecho de negocio, no del intento.
- **Fuera del software**: un informe mensual reenviado con la fecha del reenvío deja de casar con el mes que documenta.

## 6. ¿Qué tendría que ocurrir para demostrar que este patrón es falso?

Concreta y medible:

1. **Relleno con clave de negocio**: si al reparar 2026-11-22 y 2026-11-24 se escribe un artefacto con la fecha consolidada (o el consumidor acepta `resumen-dia-<fecha>.md` como prueba) y las 5 filas dejan de alertar **sin que el día vuelva a ejecutarse**, el patrón no se sostiene como aquí se formula.
2. **Tres apagados sin relleno**: si en los próximos 3 apagados en la ventana del slot el productor ejecuta a su hora en el arranque y produce el delta del día perdido **sin cambio de código**, entonces el relleno sí era idempotente y lo medido fue un caso aislado.
3. **Otro par productor/consumidor que se comporte bien** ante un relleno tardío: limitaría el patrón a este par y bajaría su generalidad a «defecto local de este script», no a principio.

## 7. Decisión

- [ ] Asciende a KNOWN.md como E1
- [ ] Asciende a procedures/ como procedimiento LPA
- [x] Sigue en incubación (falta evidencia)
- [ ] Se descarta (no sobrevive a otro dominio / fue falseado)

**Decisión de la revisión 2026-11-27 (D2):** se abre en incubación con 3 ocurrencias medidas (12, 22 y 24-11) y un producto bloqueado 5 días. **No asciende**: 1 solo par productor/consumidor y el arreglo no está aplicado, así que no hay contraejemplo medido. Próxima comprobación: si el 03-12 el consumidor sigue alertando por 22 y 24-11, la gravedad sube (el falso positivo ya es permanente); si el usuario autoriza el arreglo y las alertas cesan, se mide la condición 1 de falsación.

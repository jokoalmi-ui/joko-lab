---
title: "Análisis: «MCP vs function calling vs agentes: no son competidores, son capas»"
type: research
---

# Análisis: «MCP vs function calling vs agentes: no son competidores, son capas»

- **Fuente**: https://www.instagram.com/p/DgC-LMISHV6/ — @pre_placement_preparations
- **Fecha del post**: 22-nov-2026 (`og:description`)
- **Formato**: post de **imagen única** (no carrusel). DOM del `article`: una sola imagen de contenido
  (`…-15/918897510_…`, 1440 px de ancho natural); las demás `img` del `article` (640, 538, 514…) son del
  feed lateral. Sin botón «Siguiente». `carousel_media_count: 8` aparece en el HTML pero **no cuadra** con
  la fecha del post (los `accessibility_caption` de ese bloque son del 25-oct-2025 al 21-nov-2026) → es el
  bloque del feed, no del post. Por eso: nº de slides del post = **1**.
- **Método**: `og:title`/`og:description` (caption íntegro) + lectura del DOM. Sin GLM, sin descarga de
  imagen: este canal escribe el guion completo en el caption.
- **Extracción**: 22-nov-2026 15:20–19:39 CET.

## Contenido (el caption ES el post)

Marco de tres capas, de abajo arriba:

**CAPA 1 — Conectar herramientas**
- *Function calling*: la app envía prompt + esquemas de tools; el LLM devuelve nombre y argumentos; el
  código ejecuta (`get_weather("Dubai")`). Para: una app, pocas tools conocidas, rápido y simple.
- *MCP*: protocolo abierto; las tools viven en servidores MCP aparte; el cliente del host lista, llama y
  recibe por **JSON-RPC**; los servidores ofrecen tools, resources y prompts. Para: compartir tools entre
  muchas apps, modelos y equipos. «Construye un servidor una vez, úsalo en cualquier host».

**CAPA 2 — Razonar y actuar**
- *Agente único*: un LLM con objetivo, memoria y plan; piensa, actúa con una tool, observa y repite.
  Usa function calling o MCP por debajo. Para: tareas abiertas con número de pasos desconocido.

**CAPA 3 — Coordinar**
- *Sistema multiagente*: un orquestador parte el trabajo y asigna roles (research, build, review); los
  agentes se pasan el testigo, «a menudo usando el protocolo **A2A**»; salidas fusionadas y revisadas con
  paso de aprobación humana. Para: tareas grandes que se parten en roles especialistas.

**Criterio de elección**: pocas tools en una app → function calling; tools compartidas entre apps → MCP;
tarea multi-paso → agente único; varios trabajos especialistas → multiagente, «solo cuando un agente único
no basta». Regla: empezar por la capa más baja que resuelva el problema; cada capa añade potencia y
también coste, latencia y cosas que depurar.

## Cruce con el lab

- **Confirma** `mcp-lab` («Cuándo MCP vs cuándo SKILL», «Cuándo NO MCP»): el lab ya aplica el criterio de
  capa mínima. 5 MCP vivos (lab-db, lancedb, codebase-memory, context7, animation-server); skills para lo
  que no merece MCP.
- **Confirma** `multiagente-hermes` («Arquitectura: 3 capas», «Regla 0 — primero medir, después diseñar»,
  «Límite de valor: cuándo NO montar multiagente») y `delegacion-subagentes`: el lab ya tiene la capa 3
  con perfiles + kanban y la regla de no montarla sin medida previa.
- **Coincide** con `ai-architecture` (política local/cloud por tipo de tarea): el post dice «cada capa
  añade coste y latencia»; el lab lo resuelve con enrutado por sesión.

## Qué NO aporta

- Nada ejecutable nuevo: no hay herramienta, repo ni técnica medida. Es un marco conceptual ya vivido.
- Ninguna cifra: el post no da números, así que no hay claim que contrastar (RULE-015 no aplica).

## A2A: ya estaba estudiado y funcionando (corrección 22-nov-2026, 19:5x CET)

La primera versión de esta ficha decía «A2A: 0 coincidencias en joko-lab y en skills → futurible».
**Era falso**: se afirmó tras un grep parcial (`search_files` de «A2A» en mayúsculas en dos rutas).
Lo que hay de verdad, verificado en disco:

- `research/analisis-gauravgoyalai-mcp-vs-a2a.md` (5.261 B, 22-ago-2026, actualizado 13-nov-2026):
  MCP = agente→herramientas, A2A = agente→agente, y el poder está en usar ambos.
- `pendientes.md` 27-oct-2026 22:35 `[a2a-loopback-9900-probado]`: **A2A levantado y probado** en el lab.
- `skills/hermes-lab/hermes-upgrade-analysis/references/a2a-hermes-020x.md` (4.262 B): plugin oficial
  de plataforma A2A de Hermes (tools `a2a_discover`, `a2a_call`, `a2a_list`, `a2a_history`,
  `a2a_orchestrate`; inbound Agent Card + JSON-RPC 2.0 + SSE + push HMAC) y la spec v1.0.1.
- `pendientes.md` 22-sep-2026: triaje de un reel «MCP vs A2A vs ACP», ya cruzado con lo anterior.
- Además en `lpa/HYPOTHESIS.md`, `lpa/patterns-observed.md`, `checklist-upgrade-hermes-021`,
  `itinerario-revision-implementacion-20260820.md`, `2026-08-09-roadmap.md`, `2026-07-31-backlog.md`.

Estado real medido hoy (22-nov-2026, tras el upgrade a v0.23.3):

```
config.yaml:635  platforms.a2a.enabled: true | port 9900
config.yaml:641  plugins.enabled: [platforms/a2a]
ss -ltnp     ->  LISTEN 127.0.0.1:9900  users:(("hermes",pid=2570,…))
curl /.well-known/agent-card.json -> HTTP 200, 7.620 B
                     name: hermes-milinux | version 1.0.0 | 37 skills
```

Sigue activo y sirviendo con el gateway nuevo (PID 2570), **solo en loopback** y **sin token**
(riesgo aceptado el 27-oct: cualquier proceso local del usuario puede inyectar tareas en la sesión
viva con todos los toolsets).

## Veredicto (corregido)

**CONFIRMA el diseño del lab y además valida algo que ya está en producción.** El post no aporta nada
nuevo: la distinción MCP/A2A está documentada desde el 22-ago, A2A está probado desde el 27-oct y
sigue vivo. Sin entrada accionable. El único matiz que el post añade al lab es de encuadre: coloca MCP
como capa 1 y A2A como capa 3, cuando el lab ya usa A2A en loopback sin necesitar capa 3 multiagente.

## Estado del lab

Sin cambios: no se cargó GLM, no se descargó imagen, navegador solo lectura.

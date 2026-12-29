---
title: "Análisis: \"Harnesses That Improve Themselves\" (@0xsojalsec, DgAJOeijJH6)"
type: research
---

# Análisis: "Harnesses That Improve Themselves" (@0xsojalsec, DgAJOeijJH6)

Fecha de análisis: 22-nov-2026. Post: 21-nov-2026, @0xsojalsec (Md ismail Sojal), imagen única,
54 likes, 0 comentarios. Fuente primaria verificada: arXiv 2611.22299 (PDF, 12 págs, 97.897 chars).

## El paper
- Título: *Harnesses That Improve Themselves: A Unifying Framework for Self-Improving Agent Harnesses*.
- Autores: Deep Shah y Nehal Kathrotia (Google). Publicado 2026-11-17.
- Idea: el harness (el código alrededor del LLM) se reescribe a sí mismo con un segundo modelo
  que lee los logs de las ejecuciones fallidas; se acepta un parche solo si pasa un gate de
  validación sobre tareas no vistas y no rompe el tope de tokens.
- Arnés semilla: 142 líneas Python en 4 módulos — `context_mgr.py` (prompt + historial),
  `control.py` (12 turnos + parser JSON), `action_aci.py` (bash, view_file, edit_file, finish),
  `verify.py` (stop hook **pass-through**, no verifica nada).
- Bucle en 4 etapas: diagnosticar fallos recurrentes → proponer parche de UN módulo →
  validar en dev/held-out con tope de runtime (110k tokens) → desplegar o descartar.
- Benchmark: SWE-bench Lite (20+20 tareas, dos repos), modelo congelado Gemini 3.8 Flash.

## Cifras del post, verificadas en el PDF
| Claim del post | Verificado en el paper |
|---|---|
| 5% → 40% de tareas | sí: semilla 5,0% (2/40) held-out → 40,0% = 8× (arnés de 12 turnos) |
| 2,5× menos tokens | sí: 46,7k/tarea vs 114,8k de la semilla = 2,46× |
| "casi 10× más tokens" al reescribir todo | sí: rewrite no restringido ≈4,M tokens/tarea |
| 142 líneas en 4 ficheros | sí, con los nombres reales de los módulos |
| 4 fixes que se quedaron | sí, literales: (1) compactar observaciones >2 turnos en resúmenes head-tail; (2) vistas de fichero con ventana + shell truncado + guard de diff vacío en `finish`; (3) no cerrar sin cambios; (4) `verify.py` bloquea la salida salvo `git diff` no vacío + compila + tests pasan |

Matiz que el post omite: el *Full-Harness Rewrite* también llega a **42,5%** (vs 40,0% del modular),
pero subiendo el tope de turnos de 12 a 28 y con ~10× tokens. La ventaja del modular no es acierto,
es **coste y estabilidad**. El post dice "solved about the same", que es correcto pero se lee como
si el rewrite fallara.

## Veredicto para el lab
- **CONFIRMA** lo que ya está medido y escrito: `auto-mejora-lab` §Paso 2.5 (RSI) exige verificador
  determinista, examen y corrector **congelados por sha256** (el paper lo llama *evaluator tampering*),
  archivar todas las variantes y **medir la palanca antes de construir** el bucle. El lab está más
  fino en cautelas que el post.
- **NO es palanca hoy**: el cuello medido del lab es el modelo local (4,01 tok/s, un worker no cierra
  una card trivial), no el harness. Un bucle que itera el harness contra un examen que el modelo no
  puede superar es churn (Paso 2.5).
- Lo único transferible a coste cero, ya aplicado de facto en el prompt del sistema: el fix 4
  (no cerrar sin diff + compila + tests) y el 3 (no decir "hecho" sin cambiar nada). El resto
  (truncar outputs, compactar turnos) ya lo hace Hermes.
- Pieza que el lab no tiene y sí tendría sentido algún día: **held-out de tareas de código** (no
  preguntas) con gate por módulo. Requiere workers cloud; sin eso, no se mide.

Nada accionable. No se toca ninguna config.

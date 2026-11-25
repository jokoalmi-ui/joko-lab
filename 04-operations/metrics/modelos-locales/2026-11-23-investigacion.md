# Investigación semanal de modelos locales — 2026-11-23

**Ventana analizada:** 16-nov-2026 → 23-nov-2026 (con borde abierto a anuncios del 13-16-nov ya cubiertos la semana pasada).
**Hardware de referencia:** RTX A2000 12GB.
**Registro:** `candidatos-modelos-locales.json` — 84 → 87 entradas (2 PENDIENTE nuevas + 1 bucket DESCARTADO).
**Backup previo:** `candidatos-modelos-locales.json.bak-2026-11-23-1400` (111.087 B).

---

## 1. Novedades que entran en cola (PENDIENTE)

### OVHai Olala-v1.0-mini-7A1B — 19-nov-2026 — apache-2.0
- Arquitectura: 6,8B totales / **~1B activos**; 36 capas (29 Mamba-3 + 7 atención), cada una con MoE de 256 expertos (6 activos) + 1 compartido.
- Contexto 32K (128K anunciado). 33 idiomas, **incluido español**. Tool calling con 4 niveles de `reasoning_effort`.
- GGUF verificados por API (`?tree/main`): bf16 13.594.188.096 B · q8_0-safe2 6.876.038.592 B · q6_k 6.306.979.040 B · q5_k_m 5.990.551.040 B. **No hay Q4** (retirado por el editor: solo 0,3 GB menos y peor en MBPP+/MGSM).
- VRAM: q6_k (6,3 GB) entra holgado en 12GB con contexto largo. tok/s en A2000: **no publicado** (~70 tok/s en MacBook Air M5 16GB; ~160 tok/s en A4500 es cifra del vendedor).
- Calidad declarada (del editor, no independiente): HumanEval+ 87,8 · MBPP+ 71,1 · MGSM 68,7 en BF16.
- **Bloqueo:** los GGUF exigen el fork de llama.cpp de OVHai (`github.com/OVHai-LLM/llama.cpp`); llama.cpp upstream, Ollama y LM Studio no cargan la arquitectura `olala`. Encolado al final: probar solo si se acepta compilar el fork.

### Thinking Machines Inkling-2-Mini — 20-nov-2026 — apache-2.0
- MoE con loop de capas centrales, 26,4B totales / **3,4B activos**, multimodal texto+imagen → texto. Rol propuesto: `vision` / agente y tool-use.
- Pesos ~20 GB en NVFP4/MXFP8; el editor recomienda 32GB+ de VRAM. GGUF de unsloth (20-nov, 1.292.888 descargas en 3 días) verificados por API: IQ2_K_XL 9.138.715.328 B · IQ3_XXS 11.663.309.504 B · Q3_K_XL 13.631.778.016 B · UD-IQ4_XS 15.733.755.232 B · Q4_K_M 16.610.543.328 B.
- Soporte en **llama.cpp mainline (b12600)** → sin fork.
- VRAM: no entra entero en 12GB. IQ3_XXS (11,66 GB) roza el techo con 8K de KV; ruta real Q3_K_XL (13,6 GB) con ~2-3 GB en RAM, o UD-IQ4_XS con ~4-5 GB. El lab ya opera un MoE de 22,36 GB con offload (EXP-20261009-008).
- tok/s en A2000: **no publicado** (613 tok/s en 5090, ~200 tok/s en 2×3090, 3 tok/s en móvil de 12GB con streaming).
- Al final de la cola: mismo tramo de tamaño que el `qwen3.6-35b-a3b` en uso; no se adelanta sin batería de alucinación.

---

## 2. Descartados de la ventana (registrados en el bucket, sin borrar nada)

| Modelo | Fecha | Motivo de descarte |
|---|---|---|
| Maxwell-V1-Flash (35B/3B, apache-2.0) | GGUF 17-nov | Mínimo 20,8 GB (AD-Q4_K-IQ4_XS) y **requiere port patch**: "stock llama.cpp, LM Studio and Ollama do not load these files yet". KLD medio 0,1736 a 4,62 bpw (pierde más que la media). Mismo tramo que el modelo en uso, sin mejora demostrada. |
| DaisyRose-27B (RadixArk) | 18-nov | Q4_K_M 15,48 GiB → no entra en 12GB sin IQ3. Derivado RL de Qwen3.8-27B, cuyo base ya está PENDIENTE desde 07-sep. |
| Hy-Memory-30B-A3B | 15-oct | Fuera de ventana. Cabría solo en IQ2_XXS (8,5 GB), el punto donde peor se degrada; su función es escribir procesos para frameworks de memoria. |
| Nemotron-Labs-Sigma 8B/3B | repos 05-oct | Fuera de ventana. LM de difusión de texto, `license: other`, sin GGUF en la revisión. |
| Xing4.1-Preview (285B, 1M ctx) | 22-23-nov | ~190 GB. Fuera de rango; la familia Xing4.0-29B-A4B ya está OBSERVAR. |
| LingSante-3.1-flash / air-VL | 19-22-nov | Familia bailing orientada a salud: sin rol en el lab. |
| TML-d24-varloop-research | 21-nov | Modelo de investigación multimodal; la ficha pide 24GB+. |
| Jais-3 (7B/3,7B/0,9B) | repos 29-sep | Fuera de ventana; ar+en, sin español. Las fichas del 19-nov son pruebas propias de Local Model Watch, no lanzamientos. |
| SenseNova-Loop-9B-DFlash2 | 23-nov | Modelo borrador de un modelo ya descartado. |
| Hy4 / Hy4 flash (pesos) | 17-20-nov | Hy4 flash GGUF mínimo 125,7 GiB; Hy4 770B/49B mínimo 214,65 GiB. Siguen fuera de rango. |
| Rumble-2-Flash, VoxCPM2, hibiki-1b/2b, WeMM-Video-2B | 18-22-nov | Audio (ASR/TTS/traducción de voz): el registro no tiene rol de audio. |

---

## 3. Estado de la cola

**11 PENDIENTES.** El más antiguo sigue siendo **Ministral-3-14B-Instruct (24-ago-2026, 13 semanas)**.

Orden actual: Ministral-3-14B · Qwen3.8-27B-GSQ-RCO (07-sep) · MiniCPM5-2B (21-sep) · Qwen-Image-2.1 (28-sep) · Nemotron-3.5-Bolt-E4B (26-oct) · LFM3-1.7B (02-nov) · PLaMo 3 Translate (09-nov) · MACaQ-R (16-nov) · BotPsy-0.8B (16-nov) · **Olala-7A1B (23-nov)** · **Inkling-2-Mini (23-nov)**.

---

## 4. Fuentes

- HuggingFace API: `OVHaiLLM/Olala-v1.0-mini-7A1B-GGUF/tree/main`, `thinkingmachines/Inkling-2-Mini`, `unsloth/Inkling-2-Mini-GGUF/tree/main`, `AtomicChat/Maxwell-V1-Flash-GGUF` (+README), `RadixArk/DaisyRose-27B/tree/main`, búsquedas `Xing4.1`, `LingSante-3.1`, `Jais-3`, `Nemotron-Labs-Sigma`, `Rumble-2-Flash`, `filter=gguf&sort=createdAt`.
- `toolhalla.ai/news` (21-nov: Inkling 2 Mini, Hy4, DaisyRose, Olala, llama.cpp v1.0.0).
- `localmodelwatch.tsuchitsuchi.com/en/2026/11/` y `/page/2/` (novedades 16-23-nov).
- `llm-releases.com/changelog?s=latest` (última actualización 16-nov: sin entradas nuevas esta semana).
- `divrite.ai` y `iadecider.com/ai-news/2026/11` (contexto del 16-22-nov).

---

**Postura:** no se ha descargado ni cargado ningún modelo. No se ha tocado n8n, Docker ni systemd. Todos los tamaños son de la API de HuggingFace; los tok/s no publicados se marcan como tales.

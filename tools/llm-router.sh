#!/usr/bin/env bash
# llm-router.sh — Router local/cloud por TIPO DE TAREA (09-ago-2026; gpt-oss 19-ago-2026)
#
# Decide qué motor usa una tarea SIN tocar config.yaml (el modelo principal
# de Hermes sigue siendo deepseek cloud; este router es solo para tareas
# batch/delegadas).
#
# Uso:
#   llm-router.sh batch "prompt"          → ejecuta con gpt-oss-20b local (LM Studio)
#   llm-router.sh batch-json "prompt"     → igual pero pide JSON estricto
#   llm-router.sh auto "prompt"           → PREESTIMA el modelo por tipo de tarea
#                                            (pipeline_seleccion_modelo.py + tabla YAML)
#                                            y ejecuta con el ganador (auto-carga/swap)
#   llm-router.sh check                   → muestra qué motor tocaría cada tipo
#
# Reglas (validado 19-ago-2026, batería de producción 5x5 vs R1-14B):
#   - batch / resumen / clasificacion / extraccion → LOCAL (gpt-oss-20b, VALIDADO
#     96% razonamiento duro, 0 cortes, 3-15x más rápido que R1)
#   - vision → LOCAL (GLM 4.6V)
#   - interactivo / razonamiento complejo → CLOUD (deepseek, ya configurado)
#
# Salida: stdout = respuesta del motor. Código: 0 OK, 2 motor local no disponible.

set -euo pipefail

# PATH autogestionado (13-oct-2026, RULE-021): el planificador (systemd, gateway)
# NO hereda el PATH del shell interactivo, asi que 'lms' no se encontraba y su
# error real se descartaba (>/dev/null 2>&1). Garantizamos aqui la ruta del binario.
LMS_BIN_DIR="${LMS_BIN_DIR:-$HOME/.lmstudio/bin}"
case ":$PATH:" in
    *":$LMS_BIN_DIR:"*) ;;
    *) PATH="$PATH:$LMS_BIN_DIR" ;;
esac
export PATH

LM_API="http://localhost:1234/api/v0/chat/completions"
LM_MODEL="${LM_MODEL:-openai/gpt-oss-20b}"

# Interprete con PyYAML (30-nov-2026): el `python3` del PATH puede ser el venv de
# Hermes, que NO tiene yaml → _yaml_model devolvia vacio en silencio y el router
# ignoraba modelos_por_tarea.yaml (bug encontrado en la auditoria del 30-nov).
# /usr/bin/python3 lo tiene verificado. Override posible por entorno.
PYBIN="${PYBIN:-/usr/bin/python3}"

# ── Lectura del YAML de decisión (fuente única: 01-knowledge/modelos_por_tarea.yaml) ──
# $1 = bucket dentro de modelos_por_tarea, o clave de primer nivel (p.ej. respaldo_carga).
# Imprime el modelo o nada. Cualquier fallo (sin PyYAML, fichero movido) → vacío y el
# llamante usa su valor por defecto: nunca deja el router mudo.
_yaml_model() {
    # Sin 2>/dev/null: si el YAML no se puede leer, el error debe verse (RULE-021).
    "$PYBIN" - "$1" <<'PY' || true
import sys
import yaml
clave = sys.argv[1]
t = yaml.safe_load(open("/home/jokoalmi/joko-lab/01-knowledge/modelos_por_tarea.yaml", encoding="utf-8")) or {}
nodo = (t.get("modelos_por_tarea") or {}).get(clave) or t.get(clave) or {}
print(nodo.get("modelo") or "")
PY
}

# Modelo de segundo intento si el indicado no se puede cargar.
# (01-nov-2026) Antes: glm-4.6v-flash. Medido: ocupa lo mismo que gemma (8.9 GB), así
# que fallaba en el mismo escenario en que se necesita (otro motor ocupando la VRAM).
# Ahora el respaldo es el VLM pequeño: 2.666 MiB, el único que cabe junto a ComfyUI.
LM_MODEL_FALLBACK="$(_yaml_model respaldo_carga)"
LM_MODEL_FALLBACK="${LM_MODEL_FALLBACK:-lfm2.5-vl-3b}"
TIMEOUT_S=300

# ── Respaldo OLLAMA (30-oct-2026, LPA opcion A) ──
# Motivacion medida: cuando la app de LM Studio no sirve en :1234 (p.ej.
# 'lms server start' headless devuelve 'Timed out waiting for LM Studio daemon
# to start'), el router devolvia 2 y el informe diario salia SIN resumen durante
# dias. Ollama SI estaba arriba y respondiendo 200, pero el router no tenia
# camino a el. Esto es SOLO un respaldo: no arranca, no reinicia ni reconfigura
# Ollama; se limita a pedirle una completion si LM Studio no da motor.
# Escape: RESPALDO_OLLAMA_OFF=1 (comportamiento antiguo: devolver 2).
OLLAMA_API="${OLLAMA_API:-http://127.0.0.1:11434/api/chat}"
OLLAMA_MODEL="${OLLAMA_MODEL:-qwen2.5:7b}"
# num_ctx SIEMPRE explicito: el default de Ollama (131072) hincha la VRAM y
# manda capas a CPU (medido en el lab). 8192 entra en GPU y va ~6x mas rapido.
OLLAMA_NUM_CTX="${OLLAMA_NUM_CTX:-8192}"
# En CPU un resumen de 1200 tokens puede pasar de 5 min: margen amplio.
OLLAMA_TIMEOUT_S="${OLLAMA_TIMEOUT_S:-600}"
# VRAM libre minima para intentar GPU. Por debajo se pide num_gpu=0 (CPU), que
# es lento pero no compite con ComfyUI por los 12 GB.
OLLAMA_VRAM_MIN_MIB="${OLLAMA_VRAM_MIN_MIB:-6500}"


# Espejo local (11-oct-2026): cada consulta local anota sus tokens en
# 04-operations/metrics/ahorro_local_ledger.jsonl para poder calcular
# "USD evitados" con la tabla de tarifas de coste_ahorro.py. Es aditivo y
# defensivo: si el registrador falla, el router sigue (|| true).
LEDGER_LOCAL="${LEDGER_LOCAL:-$HOME/joko-lab/tools/ledger_local.py}"
LEDGER_LOG="${LEDGER_LOG:-$HOME/joko-lab/04-operations/metrics/ahorro_local.log}"

# ── Detectar si un modelo esta cargado en LM Studio ──
# Verifica el CAMPO state:loaded (el ID aparece tambien en modelos no cargados)
_model_cargado() {
    local buscado="$1"
    curl -s -m 5 "http://localhost:1234/api/v0/models" 2>/dev/null \
        | python3 -c "
import json, sys
try:
    d = json.load(sys.stdin)
    for m in d.get('data', []):
        if m.get('id') == '$buscado' and m.get('state') == 'loaded':
            sys.exit(0)
    sys.exit(1)
except Exception:
    sys.exit(1)
"
}

# ── Arrancar el servidor BAJO DEMANDA (13-oct-2026) ──
# Motivacion: con el PC recien encendido y sin abrir la app, :1234 esta caido y
# el router se plantaba => el trabajo caia a cloud (coste) o fallaba.
# Diseno: UN arranque headless ('lms server start', no necesita GUI ni auth de
# Xwayland), con lock (varios jobs a las 12:01 no deben pelearse) y con el exito
# acreditado en el PUERTO, no en el rc: un rc=0 con :1234 caido seria un falso ok
# (RULE-021). La salida real de 'lms' NUNCA se silencia.
# Escape (comportamiento antiguo): LMSTUDIO_ASEGURAR_OFF=1
_asegurar_servidor() {
    if [ "${LMSTUDIO_ASEGURAR_OFF:-0}" = "1" ]; then
        echo "ERROR: :1234 caido y el arranque bajo demanda esta desactivado (LMSTUDIO_ASEGURAR_OFF=1)" >&2
        return 2
    fi
    # RULE-021: el planificador no hereda el PATH; si el binario no esta, se DICE.
    if ! command -v lms >/dev/null 2>&1; then
        echo "ERROR: binario 'lms' no encontrado en PATH=$PATH" >&2
        return 2
    fi
    local lock="/tmp/lmstudio-asegurar.lock"
    exec 9>"$lock"
    if flock -n 9; then
        echo "  :1234 caido — arrancando el servidor bajo demanda ('lms server start')..." >&2
        local sal
        # OJO (13-oct-2026, medido): 'lms server start' lanza la app DESPRENDIDA y
        # el hijo heredaba los fds sin CLOEXEC => la app se quedaba con ESTE lock
        # para siempre y todo arranque posterior moria esperando 60s a un "otro
        # proceso" que ya no existia. El arranque va en un subshell con el fd 9
        # cerrado; el padre conserva el suyo (el lock sigue vivo hasta el final).
        sal=$( ( exec 9>&-; timeout 90 lms server start ) 2>&1 ) || true
        printf '  salida real de lms server start: %s\n' "${sal:-<sin salida>}" >&2
    else
        echo "  :1234 caido — otro proceso ya lo esta arrancando; espero sin duplicar" >&2
    fi
    local i
    for i in $(seq 1 30); do
        if curl -s -m 2 "http://localhost:1234/api/v0/models" >/dev/null 2>&1; then
            echo "  servidor local ARRIBA (comprobado en el puerto, intento $i, tras $((i*2))s)" >&2
            exec 9>&-
            return 0
        fi
        sleep 2
    done
    exec 9>&-
    echo "ERROR: :1234 sigue sin responder 60s despues del arranque bajo demanda" >&2
    return 2
}

# ── Cargar un modelo bajo demanda (si LM Studio esta activo) ──
# Devuelve 0 si el modelo queda cargado, 2 si no se pudo.
# Si la carga falla por VRAM (otro modelo ocupa), hace SWAP automatico:
# descarga el modelo cargado actual y carga el pedido.
_cargar_si_falta() {
    local model="$1"
    if _model_cargado "$model"; then
        return 0
    fi
    # LM Studio activo? Si NO responde, se arranca BAJO DEMANDA (13-oct-2026).
    # Antes: el router se plantaba (return 2) y el trabajo caia a cloud sin intentarlo.
    if ! curl -s -m 3 "http://localhost:1234/api/v0/models" >/dev/null 2>&1; then
        _asegurar_servidor || return 2
    fi
    # RULE-021: si el binario no esta, se DICE. No se asume VRAM ni se silencia.
    if ! command -v lms >/dev/null 2>&1; then
        echo "ERROR: binario 'lms' no encontrado en PATH=$PATH" >&2
        echo "       (el planificador no hereda el PATH del shell interactivo; RULE-021)" >&2
        return 2
    fi
    echo "Cargando modelo $model (bajo demanda)..." >&2
    local err_carga
    # --yes        : sin el, 'lms load' abre un selector interactivo si la carga
    #                falla (visto 01-nov-2026); en cron sin tty se queda colgado.
    # --parallel 1 : el default son 4 slots; 4 x ctx 8192 no caben en 12 GB de VRAM.
    if err_carga=$(timeout 180 lms load "$model" --yes --parallel 1 2>&1); then
        sleep 2
        if _model_cargado "$model"; then
            echo "Modelo $model cargado ✅" >&2
            return 0
        fi
    fi
    # Fallo de carga -> se imprime el error REAL de lms (sin asumir el motivo) y se intenta SWAP
    echo "  Carga directa fallo — salida real de 'lms':" >&2
    printf '    %s\n' "${err_carga:-<sin salida>}" >&2
    echo "  Intentando swap (descargar el modelo cargado y reintentar)..." >&2
    local actual
    actual=$(curl -s -m 5 "http://localhost:1234/api/v0/models" 2>/dev/null \
        | python3 -c "
import json, sys
try:
    d = json.load(sys.stdin)
    for m in d.get('data', []):
        if m.get('state') == 'loaded':
            print(m.get('id', ''))
            break
except Exception:
    pass
")
    if [ -n "$actual" ]; then
        echo "  Descargando $actual (swap)..." >&2
        timeout 60 lms unload "$actual" >/dev/null 2>&1 || true
        sleep 2
    fi
    # Reintentar carga tras liberar VRAM (capturando su error real, RULE-021)
    local err_carga2
    if err_carga2=$(timeout 180 lms load "$model" --yes --parallel 1 2>&1); then
        sleep 2
        if _model_cargado "$model"; then
            echo "Modelo $model cargado tras swap ✅" >&2
            return 0
        fi
    fi
    echo "  Segunda carga fallo — salida real de 'lms':" >&2
    printf '    %s\n' "${err_carga2:-<sin salida>}" >&2
    echo "ERROR: no se pudo cargar $model — ver el error real de 'lms' arriba (no asumir VRAM)" >&2
    return 2
}

# ── Ejecutar prompt en el modelo local ──
_llm_local() {
    local prompt="$1"
    local model="$LM_MODEL"
    local sysmsg="${2:-Eres el asistente del lab. Responde SIEMPRE en español. NO mezcles otros idiomas ni caracteres no latinos. NO razones en voz alta, da la respuesta directa.}"
    # TOKEN BUDGETING (13-ago-2026, patrón del vídeo "7 Ways to Speed Up AI Agents"):
    # presupuesto distinto según la tarea (simple vs profunda). Configurable por env.
    local max_tokens="${MAX_TOKENS:-800}"

    # Si R1 no esta cargado, cargarlo bajo demanda (ya no falla ni usa fallback)
    if ! _cargar_si_falta "$model"; then
        # Fallback: intentar GLM (VLM, sirve para texto) si esta cargado o se puede cargar.
        # LMSTUDIO_ASEGURAR_OFF=1 en este segundo intento: el servidor se acaba de
        # dar por caido, no se repiten los 150 s de 'lms server start' + espera.
        if LMSTUDIO_ASEGURAR_OFF=1 _cargar_si_falta "$LM_MODEL_FALLBACK"; then
            model="$LM_MODEL_FALLBACK"
        else
            # Ultimo recurso (30-oct-2026): Ollama. Antes se devolvia 2 y el
            # informe diario salia mudo aunque Ollama estuviera arriba.
            echo "  LM Studio sin motor (gpt-oss y GLM fallaron) — intentando respaldo OLLAMA" >&2
            _llm_ollama "$prompt" "$sysmsg" "$max_tokens"
            return $?
        fi
    fi

    # Payload JSON (sin jq: construir con python3)
    local payload
    payload=$(python3 - "$model" "$sysmsg" "$prompt" "$max_tokens" <<'PYEOF'
import json, sys
model, sysmsg, prompt, max_tokens = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
print(json.dumps({
    "model": model,
    "messages": [
        {"role": "system", "content": sysmsg},
        {"role": "user", "content": prompt}
    ],
    "max_tokens": max_tokens,
    "temperature": 0.3,
    "stream": False
}))
PYEOF
)

    local resp t0
    t0=$(date +%s.%N)
    resp=$(curl -s -m "$TIMEOUT_S" -X POST "$LM_API" \
        -H "Content-Type: application/json" \
        -d "$payload")

    # -- Espejo local: anotar los tokens de esta consulta (no altera la salida) --
    if [ -f "$LEDGER_LOCAL" ]; then
        local lat
        # LC_NUMERIC=C: awk debe dar 2.13 y no 2,13 (argparse rechaza la coma decimal)
        lat=$(LC_NUMERIC=C awk -v a="$t0" -v b="$(date +%s.%N)" 'BEGIN{printf "%.2f", b-a}')
        printf '%s' "$resp" | python3 "$LEDGER_LOCAL" --desde-stdin --motor lmstudio \
            --fuente "llm-router.sh:${ROUTER_MODO:-?}" --latencia "$lat" \
            >/dev/null 2>>"$LEDGER_LOG" || true
    fi

    # Motor realmente usado (lo lee el informe diario para su cabecera)
    echo "MOTOR_USADO=lmstudio:$model" >&2

    # Extraer content (y reasoning si content vacio)
    python3 - "$resp" <<'PYEOF'
import json, sys
try:
    d = json.loads(sys.argv[1])
    msg = d["choices"][0]["message"]
    content = msg.get("content", "").strip()
    if content:
        print(content)
    else:
        reasoning = msg.get("reasoning_content", "").strip()
        print(reasoning[:2000] if reasoning else "(respuesta vacia)")
except Exception as e:
    print(f"ERROR parseando respuesta local: {e}", file=sys.stderr)
    print(sys.argv[1][:500], file=sys.stderr)
    sys.exit(1)
PYEOF
}

# ── Respaldo: ejecutar el prompt en OLLAMA (30-oct-2026) ──
# Se llama SOLO cuando LM Studio no da motor (ni gpt-oss ni GLM). No arranca ni
# reinicia Ollama: si no responde, se dice con el puerto y se devuelve 2.
_ollama_vivo() {
    curl -s -m 3 "http://127.0.0.1:11434/api/tags" >/dev/null 2>&1
}

_ollama_tiene_modelo() {
    local buscado="$1"
    curl -s -m 5 "http://127.0.0.1:11434/api/tags" 2>/dev/null \
        | python3 -c "
import json, sys
try:
    d = json.load(sys.stdin)
    for m in d.get('models', []):
        if m.get('name') == '$buscado' or m.get('model') == '$buscado':
            sys.exit(0)
    sys.exit(1)
except Exception:
    sys.exit(1)
"
}

_vram_libre_mib() {
    nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits 2>/dev/null \
        | head -1 | tr -d ' '
}

# Devuelve 0 con la respuesta por stdout; 2 si Ollama no esta; 3 si el motor
# respondio con error (se imprime el error REAL, sin inventar la causa).
_llm_ollama() {
    local prompt="$1"
    local sysmsg="${2:-Eres el asistente del lab. Responde SIEMPRE en español. NO mezcles otros idiomas ni caracteres no latinos. NO razones en voz alta, da la respuesta directa.}"
    local max_tokens="${3:-${MAX_TOKENS:-600}}"

    if [ "${RESPALDO_OLLAMA_OFF:-0}" = "1" ]; then
        echo "ERROR: LM Studio sin motor y el respaldo a Ollama esta desactivado (RESPALDO_OLLAMA_OFF=1)" >&2
        return 2
    fi
    if ! _ollama_vivo; then
        echo "ERROR: LM Studio sin motor y Ollama tampoco responde en :11434 (no se arranca: solo lectura)" >&2
        return 2
    fi
    local model="$OLLAMA_MODEL"
    if ! _ollama_tiene_modelo "$model"; then
        echo "ERROR: Ollama responde pero no tiene el modelo '$model' (revisar: curl :11434/api/tags)" >&2
        return 2
    fi

    # GPU si hay VRAM libre suficiente; si no, CPU (no se toca ComfyUI ni se
    # descarga nada ajeno para hacer sitio).
    local libres num_gpu donde
    libres="$(_vram_libre_mib || true)"
    if [ -n "${libres:-}" ] && [ "$libres" -ge "$OLLAMA_VRAM_MIN_MIB" ] 2>/dev/null; then
        num_gpu=99; donde="GPU (${libres} MiB libres)"
    else
        num_gpu=0; donde="CPU (${libres:-?} MiB libres < ${OLLAMA_VRAM_MIN_MIB})"
    fi
    echo "  respaldo OLLAMA: modelo=$model num_ctx=$OLLAMA_NUM_CTX num_gpu=$num_gpu → $donde" >&2

    local payload
    payload=$(python3 - "$model" "$sysmsg" "$prompt" "$max_tokens" "$num_gpu" "$OLLAMA_NUM_CTX" <<'PYEOF'
import json, sys
model, sysmsg, prompt, max_tokens, num_gpu, num_ctx = sys.argv[1:7]
print(json.dumps({
    "model": model,
    "messages": [
        {"role": "system", "content": sysmsg},
        {"role": "user", "content": prompt}
    ],
    "stream": False,
    "options": {"num_ctx": int(num_ctx), "num_gpu": int(num_gpu), "temperature": 0.3},
    "keep_alive": "10m"
}))
PYEOF
)

    local resp t0 lat
    t0=$(date +%s.%N)
    resp=$(curl -s -m "$OLLAMA_TIMEOUT_S" -X POST "$OLLAMA_API" \
        -H "Content-Type: application/json" \
        -d "$payload") || true
    lat=$(LC_NUMERIC=C awk -v a="$t0" -v b="$(date +%s.%N)" 'BEGIN{printf "%.2f", b-a}')

    # Error real del motor, tal cual (Ollama lo devuelve en el campo 'error').
    if printf '%s' "$resp" | python3 -c "import json,sys; d=json.load(sys.stdin); sys.exit(0 if d.get('error') else 1)" 2>/dev/null; then
        echo "ERROR: Ollama devolvio un error: $(printf '%s' "$resp" | python3 -c "import json,sys; print(json.load(sys.stdin).get('error',''))" 2>/dev/null)" >&2
        return 3
    fi

    # Espejo local: mismo ledger, motor 'ollama' (lee prompt_eval_count/eval_count).
    if [ -f "$LEDGER_LOCAL" ]; then
        printf '%s' "$resp" | python3 "$LEDGER_LOCAL" --desde-stdin --motor ollama \
            --fuente "llm-router.sh:respaldo:${ROUTER_MODO:-?}" --latencia "$lat" \
            >/dev/null 2>>"$LEDGER_LOG" || true
    fi

    echo "MOTOR_USADO=ollama:$model" >&2
    printf '%s' "$resp" | python3 -c "
import json, sys
try:
    d = json.load(sys.stdin)
    print((d.get('message') or {}).get('content', '').strip() or '(respuesta vacia)')
except Exception as e:
    print(f'ERROR parseando respuesta de Ollama: {e}', file=sys.stderr)
    sys.exit(1)
"
}

# ── Router principal ──
case "${1:-}" in
    batch)
        # Tarea batch: resumen, clasificacion, extraccion → LOCAL
        # Token budgeting: decisiones simples no merecen presupuesto de investigacion (patrón 7 Ways)
        # MAX_TOKENS externo se respeta si viene definido (ej: informe diario necesita 1200
        # porque gpt-oss/R1 razonan antes de responder — con presupuesto corto se queda en el pensamiento)
        # 600 desde 22-ago-2026: batería real mostró informes de hasta ~280 tokens de salida
        # (T1 content 1127 chars) + razonamiento encubierto de gpt-oss; 400 era justo y cortaba.
        # Modelo: bucket `batch` del YAML (30-nov-2026). Antes iba fijo a
        # openai/gpt-oss-20b (11,28 GiB frente a 12.282 MiB de la A2000) y el resumen
        # del informe diario salia vacio → router_fallo → GATE_OMITIDO
        # (30-oct, 02-nov, 30-nov-2026). Override puntual: ROUTER_BATCH_MODEL.
        batch_model="${ROUTER_BATCH_MODEL:-$(_yaml_model batch)}"
        batch_model="${batch_model:-$LM_MODEL}"
        ROUTER_MODO=batch LM_MODEL="$batch_model" MAX_TOKENS="${MAX_TOKENS:-600}" _llm_local "${2:?Uso: llm-router.sh batch <prompt>}"
        ;;
    batch-json)
        # Batch con salida JSON estricta — presupuesto corto (JSON real ~30 tokens, batería 22-ago)
        # Respetar MAX_TOKENS externo (antes fijo 300 sin override; JSON largo se cortaba sin remedio)
        batch_model="${ROUTER_BATCH_MODEL:-$(_yaml_model batch)}"
        batch_model="${batch_model:-$LM_MODEL}"
        ROUTER_MODO=batch-json LM_MODEL="$batch_model" MAX_TOKENS="${MAX_TOKENS:-300}" _llm_local "${2:?Uso: llm-router.sh batch-json <prompt>}" \
            "Eres el asistente del lab. Devuelve SOLO JSON valido, sin markdown, sin explicaciones."
        ;;
    vision)
        # Vision → modelo del bucket `vision` de modelos_por_tarea.yaml (v4, 01-nov-2026).
        # Antes estaba fijo a glm-4.6v-flash aquí, así que cambiar el YAML no cambiaba nada.
        # Presupuesto moderado (razonamiento + descripción).
        vis_model="$(_yaml_model vision)"
        ROUTER_MODO=vision LM_MODEL="${vis_model:-glm-4.6v-flash}" MAX_TOKENS=600 _llm_local "${2:?Uso: llm-router.sh vision <prompt>}"
        ;;
    auto)
        # PREESTIMACIÓN AUTOMÁTICA (06-sep-2026): el pipeline clasifica la tarea
        # contra modelos_por_tarea.yaml y devuelve el modelo ganador ANTES de cargar.
        # Si el modelo no está cargado, _llm_local lo carga bajo demanda (con swap).
        est=$(python3 /home/jokoalmi/joko-lab/tools/pipeline_seleccion_modelo.py --check "${2:?Uso: llm-router.sh auto <prompt>}" --json 2>/dev/null) || {
            echo "ERROR: pipeline_seleccion_modelo.py no respondió (¿PYTHONPATH/venv?)" >&2
            exit 2
        }
        # Parsear JSON: tipo, modelo, local (true/false), fuera_de_lmstudio, herramienta
        tipo=$(printf '%s' "$est" | python3 -c "import json,sys; print(json.load(sys.stdin).get('tipo','?'))")
        modelo=$(printf '%s' "$est" | python3 -c "import json,sys; print(json.load(sys.stdin).get('modelo','?'))")
        local_flag=$(printf '%s' "$est" | python3 -c "import json,sys; print(json.load(sys.stdin).get('local',False))")
        fuera=$(printf '%s' "$est" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('herramienta') or '') if d.get('fuera_de_lmstudio') else print('')")
        echo "auto: tipo=$tipo → modelo=$modelo (local=$local_flag)" >&2
        if [ -n "$fuera" ]; then
            # Tarea declarada fuera de LM Studio (generacion_imagen, transcripcion...)
            echo "ERROR: tipo '$tipo' NO es tarea de LM Studio → herramienta: $fuera." >&2
            exit 4
        fi
        if [ "$local_flag" != "True" ]; then
            # Clasificado como cloud/interactivo: este router es solo local.
            echo "ERROR: tipo '$tipo' clasificado como CLOUD → usa el motor cloud configurado, no llm-router." >&2
            exit 3
        fi
        ROUTER_MODO=auto LM_MODEL="$modelo" _llm_local "${2}"
        ;;
    check)
        # Diagnostico: que motor tocaria cada tipo
        echo "=== ROUTER LOCAL/CLOUD (check) ==="
        echo "Modelo principal Hermes (config): deepseek / deepseek-v4-flash (cloud)"
        if _model_cargado "$LM_MODEL"; then
            echo "Motor local batch: $LM_MODEL (cargado) ✅"
        elif _model_cargado "$LM_MODEL_FALLBACK"; then
            echo "Motor local batch: $LM_MODEL_FALLBACK (cargado, gpt-oss no) ⚠️"
        else
            echo "Motor local batch: NINGUNO cargado → se cargara bajo demanda al usar (lms load)"
        fi
        echo ""
        if _ollama_vivo; then
            echo "Respaldo Ollama : arriba en :11434, modelo $OLLAMA_MODEL $( _ollama_tiene_modelo "$OLLAMA_MODEL" && echo '(presente)' || echo '(NO presente)' )"
        else
            echo "Respaldo Ollama : NO responde en :11434 (el router devolvera 2 si LM Studio falla)"
        fi
        echo ""
        echo "  batch / resumen / clasificacion → LOCAL (auto-carga si falta)"
        echo "  vision → $(_yaml_model vision) (auto-carga si falta)"
        echo "  respaldo de carga (si el modelo pedido no cabe/carga) → $LM_MODEL_FALLBACK"
        echo "  auto <prompt> → preestima modelo por tipo de tarea (tabla YAML) y ejecuta"
        echo "  interactivo / razonamiento complejo → CLOUD (deepseek)"
        ;;
    *)
        echo "Uso: llm-router.sh {batch|batch-json|vision|auto|check} [prompt]" >&2
        exit 1
        ;;
esac

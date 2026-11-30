#!/bin/bash
# Canonico: joko-lab/tools/lab-health-watchdog.sh (versionado en git).
# El fichero de ~/.hermes/scripts/ es solo un wrapper que hace exec a este.
# lab-health-watchdog.sh — Watchdog de salud de Joko Lab (diario, no_agent)
# Silencioso si todo esta bien. Avisa por Telegram solo si algo falla.
# Creado 05-ago-2026 tras auditoria: el lab registra mucho pero casi nada alerta.
# Comprueba: memoria Hermes, errores del dia, crons de backup, knowledge_health, puertos.
# Fixes 02-09-2026 (auditoria INC-006/CP-008):
#   - git-backup: log con --quiet no se toca en exito -> verificar DESTINO (bundle de hoy) antes de alarmar
#   - errores: excluir ruido check_fn returned False + umbral >5 (evita alarma cansada)
#   - knowledge_health: avisar si SCORE < 80 (antes solo UNKNOWN/frontmatter; el 0/100 paso desapercibido)
#   - nuevo: repo hermes-lab con cambios sin commitear (excluye .bak-*) + servicios systemd failed
set +e

HOY=$(date +%Y-%m-%d)
HOY_YYMMDD=$(date +%Y%m%d)
PROBLEMAS=""

# 1. Memoria de Hermes (limites REALES del config.yaml: memory 3000, user 1375;
#    hasta 04-10-2026 comparaba con 2200 -> porcentajes inflados)
check_mem() {
    local file="$1" limit="$2" label="$3"
    [ -f "$file" ] || return
    local chars pct
    chars=$(wc -m < "$file")
    pct=$((chars * 100 / limit))
    if [ "$pct" -ge 95 ]; then
        PROBLEMAS="${PROBLEMAS}\\n- Memoria ${label} al ${pct}% (${chars}/${limit}) — podar"
    fi
}
check_mem "$HOME/.hermes/memories/MEMORY.md" 3000 "Hermes"
check_mem "$HOME/.hermes/memories/USER.md" 1375 "perfil"

# 2. Errores de las ultimas 48h en errors.log (cubre la sesion de la noche anterior)
#    Whitelist (02-09): solo cuentan errores REALES. Excluidos como ruido/proteccion:
#    check_fn returned False, skill_manage rechazados por curator guard, y returned error
#    benignos de herramientas (search_files/session_search/terminal/web_extract).
ERR_LOG="$HOME/.hermes/logs/errors.log"
if [ -f "$ERR_LOG" ]; then
    AYER=$(date -d yesterday +%Y-%m-%d 2>/dev/null || date +%Y-%m-%d)
    N_ERR=$(grep -E "$HOY|$AYER" "$ERR_LOG" 2>/dev/null | grep -cE "BadRequest|Error code|Traceback|Streaming failed|Network Retry Loop|Tool memory returned error|ERROR ")
    if [ "${N_ERR:-0}" -gt 3 ]; then
        PROBLEMAS="${PROBLEMAS}\\n- ${N_ERR} error(es) reales en 48h en errors.log (ver ~/.hermes/logs/errors.log)"
    fi
fi

# 3. Crons de backup: ultima ejecucion (si >3 dias, no esta corriendo)
#    cloud-backup.log se toca en cada ejecucion (mtime valido).
#    git-backup corre con --quiet: en EXITO NO escribe (mtime = ultimo fallo).
#    Para git-backup con log viejo: verificar el DESTINO (bundle de hoy en GDrive) antes de alarmar.
check_backup_log() {
    local name="$1" log="$2"
    if [ ! -f "$log" ]; then
        PROBLEMAS="${PROBLEMAS}\\n- ${name}: log no existe (${log})"
        return
    fi
    local last now days
    last=$(stat -c %Y "$log" 2>/dev/null)
    now=$(date +%s)
    days=$(( (now - last) / 86400 ))
    [ "$days" -le 3 ] && return
    if [ "$name" = "git-backup" ]; then
        # Log viejo es NORMAL con --quiet. Indicador real y local: el push al bare
        # (mismo unit, ExecStartPost secuencial: si git-backup falla, el push no corre).
        # Bare fresco <3 dias = el servicio completo corrio OK.
        BARE_MASTER="/mnt/ssd_ia_datos/hermes-lab.git/refs/heads/master"
        if [ -f "$BARE_MASTER" ]; then
            BARE_AGE=$(( $(date +%s) - $(stat -c %Y "$BARE_MASTER") ))
            [ "$BARE_AGE" -lt 259200 ] && return
        fi
    fi
    PROBLEMAS="${PROBLEMAS}\\n- ${name}: sin ejecucion en ${days} dias (${log})"
}
check_backup_log "cloud-backup" "$HOME/hermes-lab/logs/cloud-backup.log"
check_backup_log "git-backup" "$HOME/hermes-lab/logs/git-backup.log"

# 4. Knowledge health: UNKNOWN, frontmatter y SCORE global
# (30-nov-2026) El `python3` del PATH puede ser el venv de Hermes, que NO tiene PyYAML:
# knowledge_health.py moria con ModuleNotFoundError y el 2>/dev/null lo ocultaba → este
# bloque llevaba sin vigilar nada. Interprete fijo + el error ya no se descarta (RULE-021).
PYBIN="${PYBIN:-/usr/bin/python3}"
KH=$("$PYBIN" -c "
import sys; sys.path.insert(0, '$HOME/joko-lab/tools')
from knowledge_health import find_knowledge_files, parse_frontmatter, classify_file, audit_structure
from collections import Counter
t = Counter(classify_file(f, parse_frontmatter(f)) for f in find_knowledge_files())
s = audit_structure()['stats']
print('UNKNOWN=' + str(t.get('UNKNOWN', 0)))
print('FRONTMATTER=' + str(s.get('con_frontmatter', 0)) + '/' + str(s.get('total', 0)))
" 2>&1)
UNK=$(echo "$KH" | grep -oP 'UNKNOWN=\K\d+' | head -1)
FM_NUM=$(echo "$KH" | grep -oP 'FRONTMATTER=\K\d+' | head -1)
FM_TOT=$(echo "$KH" | grep -oP '/(\d+)$' | head -1 | tr -d '/')
if [ -z "$UNK" ]; then
    PROBLEMAS="${PROBLEMAS}\\n- knowledge_health NO ejecuto (bloque sin salida): $(echo "$KH" | tail -1 | cut -c1-110)"
fi
if [ -n "$UNK" ] && [ "$UNK" -gt 0 ]; then
    PROBLEMAS="${PROBLEMAS}\\n- ${UNK} KOs UNKNOWN en knowledge_health"
fi
if [ -n "$FM_NUM" ] && [ -n "$FM_TOT" ] && [ "$FM_TOT" -gt 0 ]; then
    fm_pct=$((FM_NUM * 100 / FM_TOT))
    if [ "$fm_pct" -lt 90 ]; then
        PROBLEMAS="${PROBLEMAS}\\n- Frontmatter docs al ${fm_pct}% (${FM_NUM}/${FM_TOT})"
    fi
fi
# 4b. Score global de knowledge_health (<80 = aviso; el 0/100 del 02-09 paso desapercibido antes)
KH_RAW=$("$PYBIN" "$HOME/joko-lab/tools/knowledge_health.py" 2>&1)
KH_SCORE=$(echo "$KH_RAW" | grep -oP 'KNOWLEDGE HEALTH:\s+\K\d+' | head -1)
if [ -z "$KH_SCORE" ]; then
    PROBLEMAS="${PROBLEMAS}\\n- KNOWLEDGE HEALTH sin score (el script no ejecuto): $(echo "$KH_RAW" | tail -1 | cut -c1-110)"
elif [ "$KH_SCORE" -lt 80 ]; then
    PROBLEMAS="${PROBLEMAS}\\n- KNOWLEDGE HEALTH ${KH_SCORE}/100 (<80) — revisar knowledge_health.py"
fi

# 5. Puertos expuestos en 0.0.0.0 (bind local en 0.0.0.0 = expuesto; el peer "0.0.0.0:*" no cuenta)
EXP=$(ss -ltnp 2>/dev/null | awk '$4 ~ /^0\.0\.0\.0:/' | head -5)
if [ -n "$EXP" ]; then
    PROBLEMAS="${PROBLEMAS}\\n- Puertos expuestos en 0.0.0.0:"
    PROBLEMAS="${PROBLEMAS}\\n$(echo "$EXP" | sed 's/^/    /')"
fi

# 6. META-VIGILANCIA: los vigilantes tambien se vigilan (nadie vigila en bucle cerrado)
# 6a. Crons de Hermes (jobs.json): si un vigilante clave no corre o da error -> alerta
JOBS="$HOME/.hermes/cron/jobs.json"
if [ -f "$JOBS" ]; then
    MV=$("$PYBIN" <<'PYEOF'
import json, os
from datetime import datetime, timedelta
jobs_file = os.path.expanduser("~/.hermes/cron/jobs.json")
with open(jobs_file) as f:
    data = json.load(f)
jobs = data.get("jobs", data) if isinstance(data, dict) else data
items = jobs.values() if isinstance(jobs, dict) else jobs
now = datetime.now().astimezone()
alta = ["telegram-watchdog", "session-heartbeat-cli", "rag-reindex-catchup"]
diaria = ["auditoria-hermes", "informe-diario-joko-lab", "telemetria-observer-diario",
          "backup-joko-lab-diario", "consolidador-sesiones", "rag-reindex-daily",
          "kel-revalidacion-diaria",
          "Hermes version watchdog"]
problemas = []
for j in items:
    if not j.get("enabled", True):
        continue
    name = j.get("name", "?")
    last = j.get("last_run_at")
    status = j.get("last_status")
    if not last:
        continue
    try:
        dt = datetime.fromisoformat(str(last))
    except Exception:
        continue
    if name in alta:
        umbral = timedelta(hours=3)
    elif name in diaria:
        umbral = timedelta(hours=48)
    else:
        continue
    if now - dt > umbral:
        problemas.append(name + " sin ejecutar desde " + str(last)[:16])
    elif status == "error":
        problemas.append(name + " con last_status=error")
for p in problemas[:8]:
    print(p)
PYEOF
)
    if [ -n "$MV" ]; then
        PROBLEMAS="${PROBLEMAS}\\n- META: vigilantes sin ejecutar o con error:"
        while IFS= read -r linea; do
            PROBLEMAS="${PROBLEMAS}\\n    - ${linea}"
        done <<< "$MV"
    fi
fi

# 6b. state.json fresco (state-manager corre cada minuto)
STATE="/mnt/ssd_ia_datos/lab-state/state.json"
if [ -f "$STATE" ]; then
    AGE_SM=$(( $(date +%s) - $(stat -c %Y "$STATE") ))
    if [ "$AGE_SM" -gt 600 ]; then
        PROBLEMAS="${PROBLEMAS}\\n- state-manager: state.json con ${AGE_SM}s de antiguedad (no actualiza)"
    fi
fi

# 6c. team-context fresco (team-bus-watch corre cada 5s)
TC_README="$HOME/.hermes/team-context/README.md"
if [ -f "$TC_README" ]; then
    AGE_TC=$(( $(date +%s) - $(stat -c %Y "$TC_README") ))
    if [ "$AGE_TC" -gt 900 ]; then
        PROBLEMAS="${PROBLEMAS}\\n- team-bus-watch: team-context sin actualizar (${AGE_TC}s)"
    fi
fi

# 6d. gateway activo (si cae, los avisos de Telegram no llegan)
GW=$(systemctl --user is-active hermes-gateway 2>/dev/null)
if [ "$GW" != "active" ]; then
    PROBLEMAS="${PROBLEMAS}\\n- hermes-gateway: estado ${GW} (los avisos de Telegram no llegan)"
fi

# 6e. checkpoint diario (22:00) — si no corre >2 dias, el punto de recuperacion se pierde
CKPT_LOG="$HOME/hermes-lab/recovery/checkpoint.log"
if [ -f "$CKPT_LOG" ]; then
    AGE_CK=$(( $(date +%s) - $(stat -c %Y "$CKPT_LOG") ))
    if [ "$AGE_CK" -gt 172800 ]; then
        PROBLEMAS="${PROBLEMAS}\\n- checkpoint diario: sin ejecucion en $((AGE_CK/86400)) dias"
    fi
fi

# 7. Repo hermes-lab con cambios sin commitear (excluye .bak-* untracked — RULE-008 no se versiona)
REPO_DIR="$HOME/hermes-lab"
if [ -d "$REPO_DIR/.git" ]; then
    REPO_DIRTY=$(git -C "$REPO_DIR" status --porcelain 2>/dev/null | grep -v '\.bak-' | head -5)
    if [ -n "$REPO_DIRTY" ]; then
        PROBLEMAS="${PROBLEMAS}\\n- Repo hermes-lab con cambios sin commitear (CP-008):"
        PROBLEMAS="${PROBLEMAS}\\n$(echo "$REPO_DIRTY" | sed 's/^/    /')"
    fi
fi

# 8. Servicios systemd clave en estado failed (el 20-08→02-09 joko-backup fallo 13 dias sin aviso)
for svc in joko-backup.service; do
    SVC_ST=$(systemctl is-failed "$svc" 2>/dev/null)
    if [ "$SVC_ST" = "failed" ]; then
        PROBLEMAS="${PROBLEMAS}\\n- ${svc}: estado FAILED (journalctl -u ${svc} -n 30)"
    fi
done

# Salida: SOLO si hay problemas (stdout vacio = silencio para no_agent)
if [ -n "$PROBLEMAS" ]; then
    echo "⚠️ LAB HEALTH — problemas detectados ($(date '+%d-%m %H:%M')):"
    echo -e "$PROBLEMAS"
    echo ""
    echo "Para diagnosticar: pide 'diagnostica el stack local'"
fi
exit 0

#!/usr/bin/env python3
"""check_hel_registro.py — watchdog del registro diario EXP-HEL-001.

¿Por qué existe?
El watchdog shell anterior solo miraba dos cosas (cron enabled + ledger con
umbral `> 2` días) y dejaba pasar el fallo REAL del registrador. El 23-nov-2026
el registrador salio con exit 2 ("ALERTA: hay dias con sesiones en state.db y
sin fichero consolidado") y el watchdog del MISMO run quedo "silent (empty
output)". RULE-021: el ok se acredita en el artefacto, no en el status del job.

Aqui se evaluan 4 senales, todas de SOLO LECTURA:
  1. el job del registrador esta enabled
  2. el ultimo run del registrador no termino en error (+ su last_error)
  3. hay un dia reciente con sesiones en state.db y sin delta consolidado
  4. el ledger respuestas_hel.jsonl no lleva >= 2 dias sin asiento

El dia de HOY nunca se cuenta como hueco (aun no ha pasado su consolidacion;
el propio registrador tambien lo excluye). Salida vacia = todo OK (watchdog
silencioso, el cron no envia nada).

Uso:
  python3 tools/check_hel_registro.py            # silencioso si todo OK
  python3 tools/check_hel_registro.py --json     # diagnostico estructurado
  python3 tools/check_hel_registro.py --estricto # exit 1 si hay problemas
"""

import argparse
import json
import os
import sqlite3
import sys
from datetime import datetime, timedelta

LAB = os.path.expanduser('~/joko-lab')
SESIONES_DIR = os.path.join(LAB, '04-operations/metrics/sesiones')
LEDGER = os.path.join(LAB, '04-operations/metrics/respuestas_hel.jsonl')
JOBS_JSON = os.path.expanduser('~/.hermes/cron/jobs.json')
STATE_DB = os.path.expanduser('~/.hermes/state.db')
JOB_ID = '41a1a42060f4'
MAX_DIAS_SIN_ASIENTO = 2
DIAS_VENTANA = 3


def _cargar_job(jobs_path: str, job_id: str):
    """Devuelve el dict del job, {} si no existe, None si no se puede leer."""
    try:
        with open(jobs_path) as f:
            data = json.load(f)
    except Exception:
        return None
    jobs = data.get('jobs', data) if isinstance(data, dict) else data
    if isinstance(jobs, dict):
        jobs = list(jobs.values())
    for j in jobs or []:
        if isinstance(j, dict) and j.get('id') == job_id:
            return j
    return {}


def _problemas_cron(job):
    """Senales del propio job: ilegible, ausente, deshabilitado o ultimo run en error."""
    if job is None:
        return ['no se pudo leer ~/.hermes/cron/jobs.json (estado del cron no verificable)']
    if not job:
        return [f'job {JOB_ID} no encontrado en jobs.json']
    problemas = []
    if not job.get('enabled'):
        problemas.append(f'cron {JOB_ID} deshabilitado (debe estar enabled)')
    estado = job.get('last_status') or 'desconocido'
    if estado != 'ok':
        lineas = (job.get('last_error') or '').strip().splitlines()
        detalle = lineas[0] if lineas else 'sin detalle en last_error'
        cuando = job.get('last_run_at') or '?'
        problemas.append(f'ultimo run del registrador ({cuando}): {estado} — {detalle}')
    return problemas


def _fechas_previas(hoy: str, dias: int):
    """Ultimas N fechas ANTERIORES a hoy (hoy excluido), de la mas reciente atras."""
    base = datetime.strptime(hoy, '%Y-%m-%d')
    return [(base - timedelta(days=i)).strftime('%Y-%m-%d') for i in range(1, dias + 1)]


def _delta_de(sesiones_dir: str, fecha: str):
    """Ruta del fichero consolidado del dia (delta, plano o .zst) o None."""
    d = fecha.replace('-', '')
    candidatos = (
        f'sesiones-delta-{d}.jsonl',
        f'sesiones-{d}.jsonl',
        f'sesiones-delta-{d}.jsonl.zst',
        f'sesiones-{d}.jsonl.zst',
    )
    for nombre in candidatos:
        ruta = os.path.join(sesiones_dir, nombre)
        if os.path.exists(ruta):
            return ruta
    return None


def _sesiones_del_dia(db_path: str, fecha: str) -> int:
    """Nº de sesiones con started_at en ese dia local. -1 si no se puede leer."""
    if not os.path.exists(db_path):
        return -1
    t0 = datetime.strptime(fecha, '%Y-%m-%d').astimezone().timestamp()
    try:
        con = sqlite3.connect(f'file:{db_path}?mode=ro', uri=True, timeout=5)
        try:
            fila = con.execute(
                'SELECT count(*) FROM sessions WHERE started_at >= ? AND started_at < ?',
                (t0, t0 + 86400)).fetchone()
        finally:
            con.close()
        return int(fila[0])
    except Exception:
        return -1


def _huecos_consolidacion(sesiones_dir: str, db_path: str, fechas):
    """Dias con sesiones en state.db y sin fichero consolidado: [(fecha, n)]."""
    huecos = []
    for fecha in fechas:
        if _delta_de(sesiones_dir, fecha):
            continue
        n = _sesiones_del_dia(db_path, fecha)
        if n > 0:
            huecos.append((fecha, n))
    return huecos


def _dias_sin_asiento(ledger: str, hoy: str):
    """Dias desde el ultimo ts del ledger. None si no hay ledger, vacio o ilegible."""
    if not os.path.exists(ledger):
        return None
    ultimo = ''
    with open(ledger, errors='ignore') as f:
        for linea in f:
            try:
                ts = json.loads(linea).get('ts', '')
            except Exception:
                continue
            if ts:
                ultimo = ts
    if not ultimo:
        return None
    try:
        fecha_ultimo = datetime.fromisoformat(ultimo.replace('Z', '+00:00')).date()
        return (datetime.strptime(hoy, '%Y-%m-%d').date() - fecha_ultimo).days
    except Exception:
        return None


def _problemas_ledger(ledger: str, hoy: str):
    """Alerta si el ledger lleva >= MAX_DIAS_SIN_ASIENTO dias sin asiento."""
    dias = _dias_sin_asiento(ledger, hoy)
    if dias is None:
        return [f'no se pudo medir la frescura de {os.path.basename(ledger)} (no verificable)']
    if dias >= MAX_DIAS_SIN_ASIENTO:
        return [
            f'{os.path.basename(ledger)} sin asiento nuevo desde hace {dias} dias '
            f'(umbral {MAX_DIAS_SIN_ASIENTO}, el registrador ya alerta a los '
            f'{MAX_DIAS_SIN_ASIENTO})'
        ]
    return []


def _recolectar(jobs, sesiones_dir, ledger, db, hoy, dias):
    """Todas las senales del registro (lista de textos; vacia = todo OK)."""
    problemas = _problemas_cron(_cargar_job(jobs, JOB_ID))
    for fecha, n in _huecos_consolidacion(sesiones_dir, db, _fechas_previas(hoy, dias)):
        problemas.append(
            f'{fecha}: {n} sesiones en state.db y SIN fichero consolidado '
            f'— el registro no puede procesarlas (dato perdido para el baseline)')
    problemas.extend(_problemas_ledger(ledger, hoy))
    return problemas


def _imprimir(problemas, hoy):
    """Bloque de aviso. Sin problemas no imprime nada (watchdog silencioso)."""
    if not problemas:
        return
    print(f'⚠️ EXP-HEL-001: registro diario incompleto ({hoy})')
    print()
    for p in problemas:
        print(f'• {p}')
    print()
    print('Diagnostico: python3 tools/registrar_hel_diario.py')
    print('Reparacion:  python3 tools/mantenimiento/reconsolidar_rango.py '
          '(skill reconsolidar-sesiones-desde-state-db)')


def _parsear(argv):
    """Argumentos de CLI (rutas inyectables para poder testear con temporales)."""
    ap = argparse.ArgumentParser(description='Watchdog del registro diario EXP-HEL-001')
    ap.add_argument('--hoy', default=None, help='fecha YYYY-MM-DD (por defecto, la local)')
    ap.add_argument('--dias', type=int, default=DIAS_VENTANA, help='ventana de dias previos')
    ap.add_argument('--jobs', default=JOBS_JSON)
    ap.add_argument('--sesiones', default=SESIONES_DIR)
    ap.add_argument('--ledger', default=LEDGER)
    ap.add_argument('--db', default=STATE_DB)
    ap.add_argument('--json', action='store_true', help='salida estructurada (L2)')
    ap.add_argument('--estricto', action='store_true', help='exit 1 si hay problemas')
    return ap.parse_args(argv)


def main(argv=None) -> int:
    args = _parsear(argv)
    hoy = args.hoy or datetime.now().strftime('%Y-%m-%d')
    problemas = _recolectar(args.jobs, args.sesiones, args.ledger, args.db, hoy, args.dias)
    if args.json:
        print(json.dumps({'hoy': hoy, 'ok': not problemas, 'problemas': problemas},
                         ensure_ascii=False, indent=2))
    else:
        _imprimir(problemas, hoy)
    return 1 if (problemas and args.estricto) else 0


if __name__ == '__main__':
    sys.exit(main())

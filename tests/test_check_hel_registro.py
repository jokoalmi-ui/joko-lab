#!/usr/bin/env python3
"""Tests de tools/check_hel_registro.py — watchdog del registro EXP-HEL-001.

Todos los casos usan rutas temporales (tempfile); nunca tocan ~/.hermes ni la
BD real. Red cubierta: cada una de las 4 senales del watchdog, por separado y
en integracion, mas el contrato de salida (vacia = OK, texto = aviso).
"""

import contextlib
import io
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent / 'tools'
sys.path.insert(0, str(TOOLS))

import check_hel_registro as ch  # noqa: E402

HOY = '2026-11-23'


def _epoch(fecha):
    """Epoch de la medianoche local de una fecha (mismo criterio que la tool)."""
    return datetime.strptime(fecha, '%Y-%m-%d').astimezone().timestamp()


def _crear_db(path, dias_con_sesiones):
    """Crea una BD con tabla sessions y N sesiones por dia indicado."""
    con = sqlite3.connect(path)
    con.execute('CREATE TABLE sessions (id TEXT, started_at REAL)')
    for fecha, n in dias_con_sesiones.items():
        for i in range(n):
            con.execute('INSERT INTO sessions VALUES (?, ?)',
                        (f'{fecha}_{i}', _epoch(fecha) + 3600 + i))
    con.commit()
    con.close()


class TestDeltaDe(unittest.TestCase):
    def test_delta_plano(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, 'sesiones-delta-20261122.jsonl').write_text('{}\n')
            self.assertIsNotNone(ch._delta_de(d, '2026-11-22'))

    def test_sesiones_sin_delta(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, 'sesiones-20261122.jsonl').write_text('{}\n')
            self.assertIsNotNone(ch._delta_de(d, '2026-11-22'))

    def test_comprimido(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, 'sesiones-delta-20261122.jsonl.zst').write_bytes(b'x')
            self.assertIsNotNone(ch._delta_de(d, '2026-11-22'))

    def test_sin_fichero(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, 'sesiones-delta-20261120.jsonl').write_text('{}\n')
            self.assertIsNone(ch._delta_de(d, '2026-11-22'))


class TestSesionesDelDia(unittest.TestCase):
    def test_cuenta_solo_su_dia(self):
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, 'state.db')
            _crear_db(db, {'2026-11-22': 3, '2026-11-21': 5})
            self.assertEqual(ch._sesiones_del_dia(db, '2026-11-22'), 3)

    def test_db_inexistente(self):
        self.assertEqual(ch._sesiones_del_dia('/tmp/no_existe_xyz.db', '2026-11-22'), -1)

    def test_db_sin_tabla(self):
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, 'vacia.db')
            sqlite3.connect(db).close()
            self.assertEqual(ch._sesiones_del_dia(db, '2026-11-22'), -1)


class TestHuecosConsolidacion(unittest.TestCase):
    def test_dia_con_sesiones_y_sin_delta_es_hueco(self):
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, 'state.db')
            _crear_db(db, {'2026-11-22': 33, '2026-11-21': 17})
            Path(d, 'sesiones-delta-20261121.jsonl').write_text('{}\n')
            huecos = ch._huecos_consolidacion(d, db, ['2026-11-22', '2026-11-21'])
            self.assertEqual(huecos, [('2026-11-22', 33)])

    def test_dia_sin_sesiones_no_es_hueco(self):
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, 'state.db')
            _crear_db(db, {'2026-11-21': 10})
            self.assertEqual(ch._huecos_consolidacion(d, db, ['2026-11-22']), [])

    def test_dia_con_delta_no_es_hueco(self):
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, 'state.db')
            _crear_db(db, {'2026-11-22': 33})
            Path(d, 'sesiones-delta-20261122.jsonl').write_text('{}\n')
            self.assertEqual(ch._huecos_consolidacion(d, db, ['2026-11-22']), [])


class TestFechasPrevias(unittest.TestCase):
    def test_excluye_hoy(self):
        self.assertEqual(ch._fechas_previas(HOY, 3),
                         ['2026-11-22', '2026-11-21', '2026-11-20'])

    def test_ventana_de_uno(self):
        self.assertEqual(ch._fechas_previas(HOY, 1), ['2026-11-22'])


class TestDiasSinAsiento(unittest.TestCase):
    def _ledger(self, d, ts):
        p = os.path.join(d, 'respuestas_hel.jsonl')
        Path(p).write_text(json.dumps({'ts': ts}) + '\n')
        return p

    def test_tres_dias(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._ledger(d, '2026-11-20T19:57:46+01:00')
            self.assertEqual(ch._dias_sin_asiento(p, HOY), 3)

    def test_mismo_dia(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._ledger(d, '2026-11-23T10:01:13+01:00')
            self.assertEqual(ch._dias_sin_asiento(p, HOY), 0)

    def test_ledger_inexistente(self):
        self.assertIsNone(ch._dias_sin_asiento('/tmp/no_existe_ledger.jsonl', HOY))

    def test_lineas_corruptas_ignoradas(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'l.jsonl')
            Path(p).write_text('no es json\n' + json.dumps({'ts': '2026-11-22T00:00:00+01:00'}) + '\n')
            self.assertEqual(ch._dias_sin_asiento(p, HOY), 1)


class TestProblemasLedger(unittest.TestCase):
    def test_dos_dias_ya_avisa(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'l.jsonl')
            Path(p).write_text(json.dumps({'ts': '2026-11-21T10:00:00+01:00'}) + '\n')
            problemas = ch._problemas_ledger(p, HOY)
            self.assertEqual(len(problemas), 1)
            self.assertIn('2 dias', problemas[0])

    def test_un_dia_no_avisa(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'l.jsonl')
            Path(p).write_text(json.dumps({'ts': '2026-11-22T10:00:00+01:00'}) + '\n')
            self.assertEqual(ch._problemas_ledger(p, HOY), [])

    def test_ilegible_avisa(self):
        self.assertEqual(len(ch._problemas_ledger('/tmp/no_existe_l.jsonl', HOY)), 1)


class TestProblemasCron(unittest.TestCase):
    def test_ok(self):
        self.assertEqual(ch._problemas_cron(
            {'id': ch.JOB_ID, 'enabled': True, 'last_status': 'ok'}), [])

    def test_deshabilitado(self):
        p = ch._problemas_cron({'enabled': False, 'last_status': 'ok'})
        self.assertEqual(len(p), 1)
        self.assertIn('deshabilitado', p[0])

    def test_ultimo_run_en_error_toma_primera_linea(self):
        p = ch._problemas_cron({'enabled': True, 'last_status': 'error',
                                'last_run_at': '2026-11-23T07:06:03',
                                'last_error': 'Script exited with code 2\nstderr:\nALERTA: ...'})
        self.assertEqual(len(p), 1)
        self.assertIn('error', p[0])
        self.assertIn('code 2', p[0])
        self.assertNotIn('stderr', p[0])

    def test_jobs_ilegible(self):
        self.assertTrue(ch._problemas_cron(None))

    def test_job_ausente(self):
        self.assertTrue(ch._problemas_cron({}))

    def test_cargar_job_formato_dict_y_lista(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'jobs.json')
            Path(p).write_text(json.dumps({'jobs': [{'id': ch.JOB_ID, 'enabled': True}]}))
            self.assertEqual(ch._cargar_job(p, ch.JOB_ID), {'id': ch.JOB_ID, 'enabled': True})
            Path(p).write_text(json.dumps({ch.JOB_ID: {'id': ch.JOB_ID}}))
            self.assertEqual(ch._cargar_job(p, ch.JOB_ID), {'id': ch.JOB_ID})

    def test_cargar_job_fichero_inexistente(self):
        self.assertIsNone(ch._cargar_job('/tmp/no_jobs_xyz.json', ch.JOB_ID))


class TestIntegracion(unittest.TestCase):
    """Escenario real del 23-nov-2026: registrador en error + dia sin consolidar."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = self.tmp.name
        self.sesiones = d
        self.db = os.path.join(d, 'state.db')
        self.ledger = os.path.join(d, 'respuestas_hel.jsonl')
        self.jobs = os.path.join(d, 'jobs.json')
        _crear_db(self.db, {'2026-11-22': 33, '2026-11-21': 17, '2026-11-20': 19})
        Path(self.sesiones, 'sesiones-delta-20261121.jsonl').write_text('{}\n')
        Path(self.sesiones, 'sesiones-delta-20261120.jsonl').write_text('{}\n')
        Path(self.ledger).write_text(json.dumps({'ts': '2026-11-21T10:01:13+01:00'}) + '\n')
        Path(self.jobs).write_text(json.dumps({'jobs': [
            {'id': ch.JOB_ID, 'enabled': True, 'last_status': 'error',
             'last_run_at': '2026-11-23T07:06:03',
             'last_error': 'Script exited with code 2'}]}))

    def tearDown(self):
        self.tmp.cleanup()

    def _correr(self, *extra):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = ch.main(['--hoy', HOY, '--jobs', self.jobs, '--sesiones', self.sesiones,
                          '--ledger', self.ledger, '--db', self.db, *extra])
        return rc, buf.getvalue()

    def test_las_tres_senales_aparecen(self):
        rc, out = self._correr('--estricto')
        self.assertEqual(rc, 1)
        self.assertIn('2026-11-22', out)
        self.assertIn('SIN fichero consolidado', out)
        self.assertIn('error', out)
        self.assertIn('sin asiento nuevo', out)

    def test_json_estructurado(self):
        rc, out = self._correr('--json', '--estricto')
        self.assertEqual(rc, 1)
        datos = json.loads(out)
        self.assertFalse(datos['ok'])
        self.assertEqual(len(datos['problemas']), 3)

    def test_todo_ok_salida_vacia_y_exit_cero(self):
        Path(self.sesiones, 'sesiones-delta-20261122.jsonl').write_text('{}\n')
        Path(self.ledger).write_text(json.dumps({'ts': '2026-11-23T10:01:13+01:00'}) + '\n')
        Path(self.jobs).write_text(json.dumps({'jobs': [
            {'id': ch.JOB_ID, 'enabled': True, 'last_status': 'ok'}]}))
        rc, out = self._correr('--estricto')
        self.assertEqual(rc, 0)
        self.assertEqual(out, '')

    def test_sin_estricto_exit_cero_con_problemas(self):
        rc, out = self._correr()
        self.assertEqual(rc, 0)
        self.assertIn('EXP-HEL-001', out)


if __name__ == '__main__':
    unittest.main()

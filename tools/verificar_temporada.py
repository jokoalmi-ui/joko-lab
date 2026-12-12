#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Puerta de temporada: verifica que el perfume ELEGIDO para la ficha del dia
sea de la estacion efectiva (compat=2) y no un adyacente colado a mano.

Motivo (12-dic-2026): la ficha del 12-12 salio con Elysium pour Homme Parfum
Cologne (`primavera,verano,otoño`) en diciembre. La corrida del cron NO ejecuto
candidatos_ficha.py: afirmo "elegible en candidatos_ficha.py" sin la salida
real. El filtro existia, pero nada lo exigia -> esta puerta lo exige.

Codigos de salida (para encadenar en el flujo, fail-closed):
  0  OK            compat=2 (misma estacion) -> puede publicarse
  3  RESERVA       compat=1 (misma mitad del anio) -> NO publicar salvo
                   AVISO RELAJACION declarado en la ficha
  4  BLOQUEADO     compat=0 (mitad opuesta) -> NO publicar
  5  SIN TEMPORADA el perfume no tiene estaciones declaradas -> NO publicar
  6  NO ENCONTRADO el id no existe en perfumes
  2  error de uso/argumentos

Uso:
  /usr/bin/python3 ~/joko-lab/tools/verificar_temporada.py --fecha 2026-12-13 \
      --perfume-id 1004 --media 9.0
"""
import argparse
import datetime
import importlib.util
import sqlite3
import sys
from pathlib import Path

DB = "/home/jokoalmi/perfume-ia/data/coleccion.db"
_MOD = Path(__file__).with_name("candidatos_ficha.py")


def _cargar_modulo():
    spec = importlib.util.spec_from_file_location("candidatos_ficha", _MOD)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fecha", required=True, help="FECHA_USO AAAA-MM-DD")
    ap.add_argument("--perfume-id", type=int, required=True)
    ap.add_argument("--media", type=float, default=None,
                    help="media de sensacion del dia (C), la misma que la ficha")
    a = ap.parse_args()

    cf = _cargar_modulo()
    fecha = datetime.date.fromisoformat(a.fecha)
    efectiva, origen = cf.estacion_efectiva(fecha, a.media)

    con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
    con.row_factory = sqlite3.Row
    row = con.execute("SELECT id, nombre, temporada FROM perfumes WHERE id=?",
                      (a.perfume_id,)).fetchone()
    con.close()
    if not row:
        print("NO ENCONTRADO id=%d" % a.perfume_id)
        return 6

    ests = cf.norm_estaciones(row["temporada"])
    c = cf.compat(ests, efectiva)
    print("FECHA %s | estacion efectiva: %s (%s)" % (fecha, efectiva, origen))
    print("PERFUME %d %s" % (row["id"], row["nombre"]))
    print("TEMPORADA declarada: %s -> %s" % (row["temporada"], ests))

    if c is None:
        print("VEREDICTO SIN TEMPORADA: no tiene estaciones declaradas -> NO PUBLICAR")
        return 5
    if c == 0:
        print("VEREDICTO BLOQUEADO: mitad opuesta del anio -> NO PUBLICAR")
        return 4
    if c == 1:
        print("VEREDICTO RESERVA (compat=1): solo vale si candidatos_ficha.py "
              "imprimio AVISO RELAJACION y se declara en la ficha -> NO PUBLICAR si no")
        return 3
    print("VEREDICTO OK (compat=2): es de la estacion efectiva del dia")
    return 0


if __name__ == "__main__":
    sys.exit(main())

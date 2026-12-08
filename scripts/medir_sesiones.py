#!/usr/bin/env python3
"""Cuenta, hora por hora, cuántas sesiones de Claude Code trabajaron. Escribe data/sesiones-por-hora.json.

    python3 scripts/medir_sesiones.py

Lee solo las marcas de tiempo de las transcripciones (~/.claude/projects/*/*.jsonl), con rg, y guarda
solo conteos. Una sesión cuenta en una hora si su transcripción tiene al menos una entrada de esa hora,
en hora de Chile. La ventana son las cuatro semanas completas, de lunes a domingo, anteriores a la fecha
`measured` de metrics.json: las transcripciones se borran a los 30 días, así que más atrás faltan datos.
"""
import json
import pathlib
import subprocess
import sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
TRANSCRIPCIONES = pathlib.Path.home() / ".claude" / "projects"
TZ = ZoneInfo("America/Santiago")
MARCA = ':"timestamp":"'


def main():
    medido = date.fromisoformat(json.loads((ROOT / "metrics.json").read_text())["measured"])
    hasta = medido - timedelta(medido.weekday() + 1)  # el último domingo ya terminado
    desde = hasta - timedelta(27)
    orden = ["rg", "-o", "-N", "-H", "--no-heading", "--max-depth", "2", "-g", "*.jsonl",
             "-e", MARCA[1:] + r"20\d\d-\d\d-\d\dT\d\d", str(TRANSCRIPCIONES)]
    vistos, locales, activas = set(), {}, {}  # activas: (día, hora) -> transcripciones
    with subprocess.Popen(orden, stdout=subprocess.PIPE, text=True, errors="replace") as rg:
        for linea in rg.stdout:
            if linea in vistos:
                continue
            vistos.add(linea)
            archivo, _, utc = linea.rstrip("\n").rpartition(MARCA)
            if utc not in locales:
                momento = datetime.fromisoformat(utc + ":00:00+00:00").astimezone(TZ)
                locales[utc] = (momento.date(), momento.hour)
            activas.setdefault(locales[utc], set()).add(archivo)
    if not any(dia == desde - timedelta(1) for dia, _ in activas):
        sys.exit(f"no hay transcripciones del {desde - timedelta(1)}: la ventana {desde} a {hasta} quedaría incompleta")
    por_hora = [[len(activas.get((desde + timedelta(d), h), ())) for h in range(24)] for d in range(28)]
    sesiones = set().union(*(archivos for (dia, _), archivos in activas.items() if desde <= dia <= hasta))
    destino = ROOT / "data" / "sesiones-por-hora.json"
    destino.write_text(json.dumps({"desde": str(desde), "hasta": str(hasta), "sesiones": len(sesiones), "por_hora": por_hora}) + "\n")
    plano = [v for fila in por_hora for v in fila]
    print(f"{destino.relative_to(ROOT)}: {desde} a {hasta}, {len(sesiones)} sesiones, {sum(plano)} sesiones-hora, "
          f"máximo {max(plano)} en una hora, {sum(v > 0 for v in plano)} de {len(plano)} horas con actividad")


if __name__ == "__main__":
    main()

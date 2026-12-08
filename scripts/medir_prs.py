#!/usr/bin/env python3
"""Cuenta los pull requests fusionados por día en el repo del producto.

Pide a GitHub las fechas y la rama de cada PR fusionado (gh api graphql) y se queda con los primeros
`prs_merged + prs_train` de metrics.json por fecha de fusión, para que el gráfico sume lo mismo que la
cifra del perfil. Los PR de ramas train/* no cuentan como cambios: el tren de fusiones abre uno para
llevar a main otros PR ya verificados (uno en la mediana), así que contarlos sería contar dos veces.
Los días van en hora de Chile.

Uso: PRODUCT_REPO=dueño/repo python3 scripts/medir_prs.py
"""
import json
import collections
import os
import statistics
import pathlib
import subprocess
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
TZ = ZoneInfo("America/Santiago")
QUERY = (
    "query($owner:String!,$name:String!,$endCursor:String){repository(owner:$owner,name:$name){"
    "pullRequests(states:MERGED,first:100,after:$endCursor){pageInfo{hasNextPage endCursor} nodes{mergedAt createdAt headRefName}}}}"
)


def main():
    repo = os.environ.get("PRODUCT_REPO", "")
    if "/" not in repo:
        sys.exit("falta PRODUCT_REPO=dueño/repo")
    owner, name = repo.split("/", 1)
    out = subprocess.run(
        ["gh", "api", "graphql", "--paginate", "-F", f"owner={owner}", "-F", f"name={name}", "-f", f"query={QUERY}",
         "--jq", ".data.repository.pullRequests.nodes[] | [.mergedAt, .createdAt, .headRefName] | @tsv"],
        capture_output=True, text=True, check=True,
    ).stdout.splitlines()
    M = json.loads((ROOT / "metrics.json").read_text())
    total = M["prs_merged"] + M["prs_train"]
    if len(out) < total:
        sys.exit(f"GitHub devolvió {len(out)} PR fusionados y metrics.json suma {total}")
    hora = lambda texto: datetime.fromisoformat(texto.replace("Z", "+00:00")).astimezone(TZ)
    todos = sorted((hora(fusion), hora(apertura), rama) for fusion, apertura, rama in (linea.split("\t") for linea in out))[:total]
    prs = [pr for pr in todos if not pr[2].startswith("train/")]
    if len(prs) != M["prs_merged"]:
        sys.exit(f"de los primeros {total} PR fusionados, {len(prs)} son cambios y {total - len(prs)} del tren: corrige prs_merged y prs_train en metrics.json")
    desde, hasta = prs[0][0].date(), todos[-1][0].date()
    dias = (hasta - desde).days + 1
    por_dia, ramas_del_dia = [0] * dias, collections.defaultdict(collections.Counter)
    for fusion, _, rama in prs:
        i = (fusion.date() - desde).days
        por_dia[i] += 1
        ramas_del_dia[i][rama.split("/")[0]] += 1
    vidas = [(fusion - apertura).total_seconds() / 60 for fusion, apertura, _ in prs]
    destino = ROOT / "data" / "prs-por-dia.json"
    datos = {
        "desde": str(desde), "hasta": str(hasta), "ultimo": todos[-1][0].isoformat(timespec="minutes"), "por_dia": por_dia,
        # el grupo más grande de PR con el mismo prefijo de rama en el día con más fusiones: las ramas de un mismo plan
        "lote_del_pico": ramas_del_dia[por_dia.index(max(por_dia))].most_common(1)[0][1],
        # de abrir a fusionar
        "vida_mediana_min": round(statistics.median(vidas)), "en_un_dia": round(sum(v < 1440 for v in vidas) / len(vidas), 3),
    }
    destino.write_text(json.dumps(datos) + "\n")
    print(f"{destino.relative_to(ROOT)}: {sum(por_dia)} PR en {dias} días ({total - len(prs)} del tren aparte), máximo {max(por_dia)} "
          f"(lote de {datos['lote_del_pico']}), mediana de vida {datos['vida_mediana_min']} min, {datos['en_un_dia']:.1%} en un día")


if __name__ == "__main__":
    main()

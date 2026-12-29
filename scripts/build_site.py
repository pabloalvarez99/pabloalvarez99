#!/usr/bin/env python3
"""Genera el sitio estático en site/ desde metrics.json, data/ y web/.

    python3 scripts/build_site.py          # escribe site/
    python3 scripts/build_site.py --og     # además las imágenes para compartir (necesita chromium)

Cada página lleva su CSS y su JS dentro y enlaza lo demás con rutas relativas, así que el sitio
sirve igual en la raíz de un dominio o en una subcarpeta. Las cifras salen de metrics.json:
el texto de web/en.toml y web/es.toml solo lleva {marcas}. La salida incluye vercel.json, y se
publica con scripts/publicar.sh.
"""
import argparse
import base64
import hashlib
import html
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tomllib
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

from fuentes import licencia, recorta
from torre import PISOS, altura, torre

ROOT = pathlib.Path(__file__).resolve().parent.parent
WEB, OUT = ROOT / "web", ROOT / "site"
FUENTES = [  # archivo de origen, archivo de salida, ejes de la fuente variable
    ("MonaSans-Regular", "pfa-sans-400", {"wdth": 100, "wght": 400}),
    ("MonaSans-Bold", "pfa-sans-700", {"wdth": 100, "wght": 660}),
    ("MonaSansExpanded-ExtraBold", "pfa-display-800", {"wdth": 125, "wght": 780}),
    ("iAWriterMonoS-Regular", "pfa-mono-400", None),
]
PRECARGA = ("pfa-sans-400", "pfa-display-800")  # las que se ven al abrir
CARPETA = {"en": "", "es": "es/"}  # idioma -> carpeta dentro del sitio
CV = {"en": "cv", "es": "cv_es"}  # idioma -> clave del CV en sitio.toml
PANELES = [  # panel, segundo en que aparece cada línea
    ("orq-general", [0.2, 0.6, 1.0, 1.9, 2.3, 3.0]),
    ("arregla-4288", [2.0, 2.6, 3.2, 3.5, 4.0, 4.3, 4.7]),
    ("verify-4288", [4.9, 5.4, 5.7, 6.0]),
]
SECCIONES = ["work", "projects", "fleet", "numbers", "experience", "skills", "contact"]  # las que salen en el menú
PROHIBIDO = {  # lo que ninguna página puede decir, y por qué
    r"guillermo\s+rauch": "nombra a una persona que no va",
    r"\b2023\b": "la fecha de inicio en IA es 2021",
    r"\+?56\s*9\s*\d{4}\s*\d{4}": "publica un teléfono",
    r"\bgraduated\b|\bgraduad[oa]\b|\btitulad[oa]\b|\begresad[oa]\b": "da por terminada la carrera",
    r"iOS[^.]{0,60}(published|released|publicada) (on|in|en)": "da por publicada la app de iOS",
}
OBLIGATORIO = ["SAFEDIPRO (Safety Circle)", "2021", "CCTV", "SCG/orch"]

M = json.loads((ROOT / "metrics.json").read_text())
S = json.loads((ROOT / "data" / "prs-por-dia.json").read_text())
C = json.loads((ROOT / "data" / "sesiones-por-hora.json").read_text())  # sesiones por hora
SITIO = tomllib.loads((WEB / "sitio.toml").read_text())
SERIE, DESDE = S["por_dia"], date.fromisoformat(S["desde"])
PICO = SERIE.index(max(SERIE))
esc = html.escape


def forma(valor):
    if isinstance(valor, dict):
        return {clave: forma(v) for clave, v in valor.items()}
    if isinstance(valor, list):
        return [forma(v) for v in valor]
    return type(valor).__name__


def costa():
    """La bahía al fondo: dos cerros y las luces de la ciudad."""
    luces = [(38, 150), (92, 141), (131, 158), (180, 133), (222, 150), (268, 126), (305, 146), (352, 131), (402, 152), (455, 158),
             (1010, 160), (1062, 151), (1105, 138), (1150, 154), (1196, 128), (1238, 146), (1284, 117), (1322, 139), (1371, 122), (1410, 144)]
    puntos = "".join(f'<circle cx="{x}" cy="{y}" r="{1.2 + (x % 3) * 0.35:.2f}"/>' for x, y in luces)
    return (
        '<svg class="costa" viewBox="0 0 1440 200" preserveAspectRatio="xMidYMax slice" aria-hidden="true">'
        '<path class="lejos" d="M0 120C120 86 220 70 330 96S560 158 720 156 960 132 1090 92 1330 58 1440 84V200H0Z"/>'
        '<path class="cerca" d="M0 142C110 116 210 104 320 124S520 176 700 176 960 164 1110 128 1330 92 1440 112V200H0Z"/>'
        f"<g>{puntos}</g></svg>"
    )


LOSA = (  # el mismo piso de la portada, en chico, para marcar cada capa
    '<svg class="losa" viewBox="0 0 48 27" aria-hidden="true"><path class="top" d="M24 1 47 11 24 21 1 11Z"/>'
    '<path class="el" d="M1 11 24 21V26L1 16Z"/><path class="er" d="M47 11 24 21V26L47 16Z"/></svg>'
)


class Pagina:
    def __init__(self, lang, con_og):
        self.lang, self.con_og = lang, con_og
        self.T = tomllib.loads((WEB / f"{lang}.toml").read_text())
        self.raiz = "../" * CARPETA[lang].count("/")
        self.V = self.valores()

    def miles(self, numero):
        return f"{numero:,}" if self.lang == "en" else f"{numero:,}".replace(",", ".")

    def fecha(self, dia):
        return self.T["date"].format(day=dia.day, month=self.T["months"][dia.month - 1], year=dia.year)

    def valores(self):
        f = self.miles
        horas = [v for fila in C["por_hora"] for v in fila]
        return {
            "heat_sessions": f(C["sesiones"]), "heat_peak": max(horas), "heat_hours": len(horas), "heat_active": sum(v > 0 for v in horas),
            "heat_night": round(sum(v for fila in C["por_hora"] for v in fila[:7]) / sum(horas) * 100),
            "root": self.raiz, "github": SITIO["github"], "kit_url": SITIO["kit_url"], "pirca_url": SITIO["pirca_url"],
            "farmacia_url": SITIO["farmacia_url"],
            "prs": f(M["prs_merged"]), "days": M["window"]["days"], "per_day": round(M["prs_merged"] / M["window"]["days"]),
            "commits": f(M["commits_main"]), "ci_runs": f(M["ci_runs"]), "runners": M["runners"], "machines": M["machines"],
            "sessions": f(M["agent_sessions"]), "peak_agents": M["peak_agents"], "briefs": f(M["briefs"]),
            "briefs_peak": M["briefs_peak_day"], "notes": f(M["notes"]), "scripts": M["fleet_scripts"], "lessons": M["lessons"],
            "loc": f(round(M["loc"], -3)), "tests": f(M["test_files"]), "e2e": M["e2e_specs"],
            "prs_train": f(M["prs_train"]), "peak_batch": S["lote_del_pico"],
            "cycle": round(S["vida_mediana_min"] / 60), "day_pct": round(S["en_un_dia"] * 100),
            "peak": max(SERIE), "to_long": self.fecha(date.fromisoformat(M["measured"])),
        }

    def t(self, texto):
        """Texto con sus marcas llenas, como HTML: `código`, **negrita** y [texto](enlace)."""
        texto = esc(texto.format_map(self.V), quote=False)
        texto = re.sub(r"`([^`]+)`", r"<code>\1</code>", texto)
        texto = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", texto)
        return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', texto)

    def a(self, texto):
        """Texto con sus marcas llenas, para un atributo."""
        return esc(texto.format_map(self.V))

    # ---------------------------------------------------------------- piezas

    def parrafos(self, textos):
        return "".join(f"<p>{self.t(p)}</p>" for p in textos)

    def lista(self, items):
        return '<ul class="list">' + "".join(f"<li>{self.t(item)}</li>" for item in items) + "</ul>"

    def piezas(self, filas):
        return '<dl class="pieces">' + "".join(f"<dt>{self.t(f['name'])}</dt><dd>{self.t(f['text'])}</dd>" for f in filas) + "</dl>"

    def estado(self, fila):
        return f'<span class="state {fila["tone"]}">{esc(fila["state"])}</span>'

    def plegable(self, titulo, cuerpo):
        return f'<details class="fold"><summary>{self.t(titulo)}</summary><div>{cuerpo}</div></details>'

    def consola(self, lineas):
        """Órdenes con su resultado. Una nota después de «  #» va arriba de la orden, como comentario."""
        salida = []
        for linea in lineas:
            if not linea.startswith("$ "):
                salida.append(f'<span class="out">{esc(linea)}</span>')
                continue
            orden, _, nota = linea[2:].partition("  # ")
            if nota:
                salida.append(f'<span class="cm"># {esc(nota)}</span>')
            salida.append(f'<span class="ps">$</span> {esc(orden)}')
        return f'<pre class="shell glass">{chr(10).join(salida)}</pre>'

    def enlaces(self):
        H = self.T["hero"]
        return f'<a href="{SITIO["linkedin"]}">{esc(H["linkedin"])}</a><a href="{SITIO["github"]}">{esc(H["github"])}</a>'

    def acciones(self):
        H = self.T["hero"]
        return (
            f'<p class="cta"><a class="btn main" href="mailto:{M["email"]}">{esc(H["email"])}</a>'
            f'<a class="btn glass" href="{self.raiz}{SITIO[CV[self.lang]]}">{esc(H["cv"])}</a>{self.enlaces()}</p>'
        )

    # ---------------------------------------------------------------- portada

    def identidad(self):
        H = self.T["hero"]
        return f'<h1>{esc(M["name"])}</h1><p class="role"><b>{esc(H["job"])}</b> <span>{esc(H["at"])} <b>{esc(H["org"])}</b></span></p>'

    def edificio(self, enlazado=True):
        H = self.T["hero"]
        rotulos = "".join(
            f'<li style="top:{altura(i):.2f}%;--c:var(--{piso});--i:{len(PISOS) - 1 - i}">'
            + (f'<a href="#{piso}">' if enlazado else "<span>")
            + f'<b>{esc(f["name"])}</b><small>{esc(f["text"])}</small>' + ("</a>" if enlazado else "</span>") + "</li>"
            for i, (piso, f) in enumerate(zip(PISOS, H["floors"], strict=True))
        )
        return f'<div class="edificio" role="group" aria-label="{self.a(H["tower"])}">{torre()}<ol class="rotulos" aria-label="{esc(H["floors_label"])}">{rotulos}</ol></div>'

    def portada(self):
        H = self.T["hero"]
        datos = "".join(f"<div><dt>{esc(f['name'])}</dt><dd>{esc(f['text'])}</dd></div>" for f in H["facts"])
        return f"""<section class="hero">
{costa()}
<div class="wrap">
<div class="intro">
{self.identidad()}
<p class="lead">{self.t(H["lead"])}</p>
{self.acciones()}
</div>
{self.edificio()}
<dl class="facts glass">{datos}</dl>
</div>
</section>"""

    # ---------------------------------------------------------------- trabajo

    def piso(self, F, siguiente):
        extra = ""
        if "steps" in F:
            pasos = "".join(f"<li><b>{self.t(p['name'])}</b> {self.t(p['text'])}</li>" for p in F["steps"])
            extra += f'<div class="steps glass"><h4>{self.t(F["steps_h"])}</h4><ol>{pasos}</ol></div>'
        if "parts" in F:
            extra += '<ul class="parts">' + "".join(
                f'<li><b>{esc(p["name"])}</b>{self.estado(p)}<p>{self.t(p["text"])}</p></li>' for p in F["parts"]
            ) + "</ul>"
        if "shell" in F:
            extra += self.consola(F["shell"])
        if "list" in F:
            extra += self.lista(F["list"])
        if "after" in F:
            extra += f"<p>{self.t(F['after'])}</p>"
        return (
            f'<li id="{F["id"]}" class="floor" style="--c:var(--{F["id"]});--n:var(--{siguiente})">{LOSA}'
            f'<h3>{self.t(F["name"])}</h3><div class="body">{self.parrafos(F["p"])}{extra}</div></li>'
        )

    def trabajo(self):
        W = self.T["work"]
        ids = [F["id"] for F in W["floors"]]
        assert ids == PISOS, f"{self.lang}: los pisos del texto son {ids} y los del edificio {PISOS}"
        pisos = "".join(self.piso(F, siguiente) for F, siguiente in zip(W["floors"], [*ids[1:], ids[-1]]))
        return f"""<section id="work" class="wrap">
<h2>{self.t(W["h"])}</h2>
<p class="lead">{self.t(W["p"])}</p>
<ol class="floors">{pisos}</ol>
</section>"""

    # ---------------------------------------------------------------- proyectos

    def repo(self, nombre, etiqueta=None):
        return f'<a href="{SITIO["github"]}/{nombre}">{esc(etiqueta or nombre)}</a>'

    def proyectos(self):
        P = self.T["projects"]
        K = P["pirca"]
        hecho = lambda f: f'<p class="made"><span class="state open">{esc(P["open"])}</span><span>{esc(f["made"])}</span></p>'
        destacados = "".join(
            f'<article class="card glass" style="--c:var(--{color})"><h3>{self.repo(f["repo"])}</h3>{hecho(f)}'
            f'<p class="say">{self.t(f["lead"])}</p><p>{self.t(f["text"])}</p></article>'
            for f, color in zip(P["featured"], ("agents", "data"))
        )
        productos = "".join(
            f'<li><div><h4>{self.repo(f["repo"], f["name"]) if "repo" in f else esc(f["name"])}</h4><p class="made">{self.estado(f)}<span>{esc(f["made"])}</span></p></div><p>{self.t(f["text"])}</p></li>'
            for f in P["products"]
        )
        fichas = lambda filas: "".join(
            f'<li>{self.repo(f["repo"])}<p class="made">{esc(f["made"])}</p><p>{self.t(f["text"])}</p></li>' for f in filas
        )
        aporte, otros = fichas(P["aporte"]), fichas(P["more"])
        return f"""<section id="projects" class="wrap">
<h2>{self.t(P["h"])}</h2>
<p class="lead">{self.t(P["p"])}</p>
<h3>{self.t(P["aporte_h"])}</h3>
<p>{self.t(P["aporte_p"])}</p>
<ul class="repos">{aporte}</ul>
<h3>{self.t(P["agents_h"])}</h3>
<div class="cards">
<article id="pirca" class="card big glass" style="--c:var(--tools)"><div><h3>{self.repo("pirca")}</h3>{hecho(K)}
<p class="say">{self.t(K["lead"])}</p><p>{self.t(K["text"])}</p></div>
{self.consola(K["shell"])}
{self.plegable(K["how"], self.piezas(K["rows"]) + f"<p>{self.t(K['more'])}</p>")}</article>
{destacados}
</div>
<h3>{self.t(P["more_h"])}</h3>
<p>{self.t(P["more_p"])}</p>
<ul class="repos">{otros}</ul>
<h3>{self.t(P["products_h"])}</h3>
<ul class="products">{productos}</ul>
</section>"""

    # ---------------------------------------------------------------- orquestación

    def linea(self, segundo, cruda):
        cruda = cruda.format_map(self.V)
        if not cruda.startswith("$ "):
            return f'<span class="l o" style="--t:{segundo}s">{esc(cruda)}</span>'
        return (
            f'<span class="l c"><span class="ty" style="--t:{segundo}s;--d:{max(0.3, len(cruda) * 0.02):.2f}s;--n:{len(cruda)}">'
            f'<span class="ps">$</span> {esc(cruda[2:])}</span></span>'
        )

    def terminal(self):
        F, paneles = self.T["fleet"], []
        for nombre, tiempos in PANELES:
            lineas = F["panes"][nombre]
            assert len(lineas) == len(tiempos), f"{self.lang}: {nombre} tiene {len(lineas)} líneas y {len(tiempos)} tiempos"
            sello = f'<p class="stamp">{esc(F["stamp"])}</p>' if nombre == PANELES[-1][0] else ""
            paneles.append(
                f'<div class="pane"><p class="pt">{nombre}</p>'
                f'<pre class="tty">{"".join(self.linea(s, l) for s, l in zip(tiempos, lineas))}</pre>{sello}</div>'
            )
        return f"""<div class="term glass" role="group" aria-label="{self.a(F["aria"])}">
<div class="term-bar"><span>{esc(F["window"])}</span><span class="count">{esc(F["count"])}</span><button class="replay" type="button" hidden>{esc(F["replay"])}</button></div>
<div class="strip" role="group" aria-label="{self.a(F["strip"])}" tabindex="0">{"".join(paneles)}</div>
</div>"""

    def ronda(self):
        R = self.T["round"]
        pasos = "".join(f'<li><b>{esc(p["name"])}</b><code>{esc(p["tool"])}</code><p>{self.t(p["text"])}</p></li>' for p in R["stops"])
        return f'<p>{self.t(R["p"])}</p><ol class="round">{pasos}</ol>'

    def fallas(self):
        F = self.T["failures"]
        cabeza = "".join(f'<th scope="col">{esc(c)}</th>' for c in F["cols"])
        filas = "".join(f'<tr><th scope="row">{self.t(f["fail"])}</th><td>{self.t(f["rule"])}</td></tr>' for f in F["rows"])
        return f'<p>{self.t(F["p"])}</p><table class="tbl fails"><thead><tr>{cabeza}</tr></thead><tbody>{filas}</tbody></table>'

    def orquestacion(self):
        F, H, L = self.T["fleet"], self.T["tools"], self.T["limits"]
        estacion = lambda f: f'<li><b>{esc(f["name"])}</b><code>{esc(f["tool"])}</code><p>{self.t(f["text"])}</p></li>'
        return f"""<section id="fleet" class="wrap">
<h2>{self.t(F["h"])}</h2>
<div class="lead">{self.parrafos(F["p"])}</div>
<div class="orch">
<h3>{self.t(F["flow_h"])}</h3>
<ol class="flow">{"".join(map(estacion, F["flow"]))}</ol>
<h3>{self.t(F["rails_h"])}</h3>
<ul class="rails">{"".join(map(estacion, F["rails"]))}</ul>
</div>
<h3>{self.t(F["session_h"])}</h3>
<p>{self.t(F["session_p"])}</p>
{self.terminal()}
<h3>{self.t(F["deep_h"])}</h3>
<div class="folds">
{self.plegable(self.T["round"]["h"], self.ronda())}
{self.plegable(H["h"], self.piezas(H["rows"]) + self.parrafos([H["kit"], H["credits"]]))}
{self.plegable(self.T["failures"]["h"], self.fallas())}
{self.plegable(L["h"], f"<p>{self.t(L['p'])}</p>" + self.piezas(L["rows"]))}
</div>
</section>"""

    # ---------------------------------------------------------------- cifras

    def grafico(self):
        N, dias = self.T["numbers"], len(SERIE)
        tope = -(-max(SERIE) // 50) * 50
        rejilla = "".join(f'<span class="g" style="bottom:{y / tope * 100:g}%"><b>{y}</b></span>' for y in range(0, tope + 1, 50))
        barras = "".join(f'<i style="height:{v / tope * 100:.2f}%" data-v="{v}"></i>' for v in SERIE)
        eje = "".join(f'<span class="x" style="left:{i / dias * 100:.2f}%">{i + 1}</span>' for i in range(0, dias, 14))
        return f"""<figure class="chart glass">
<figcaption><b>{self.t(N["chart_title"])}</b><span>{self.t(N["chart_sub"])}</span></figcaption>
<div class="plot">{rejilla}
<div class="bars" role="img" aria-label="{self.a(N["chart_aria"])}" data-peak="{PICO}" data-label="{self.a(N["slider"])}" data-nth="{self.a(N["nth"])}" data-unit="{self.a(N["unit"])}" data-unit-one="{self.a(N["unit_one"])}">{barras}</div>
<span class="peak" style="left:calc({(PICO + 1) / dias * 100:.2f}% + 5px);top:calc({100 - max(SERIE) / tope * 100:.2f}% - 4px)">{self.t(N["peak"])}</span>
{eje}<span class="tip" hidden></span></div>
<details><summary>{self.t(N["table_summary"])}</summary><div class="scroll" tabindex="0" role="region" aria-label="{self.a(N["table_caption"])}">{self.semanas()}</div></details>
</figure>"""

    def mapa(self):
        N, G, d0 = self.T["numbers"], C["por_hora"], date.fromisoformat(C["desde"])
        clase = lambda v: (v > 0) + (v >= 10) + (v >= 25) + (v >= 40)  # los cortes de heat_classes
        semanas = "".join(
            '<div class="cells">' + "".join(f'<i class="q{clase(v)}" data-v="{v}"></i>' for fila in G[s:s + 7] for v in fila) + "</div>"
            for s in range(0, len(G), 7)
        )
        horas = "".join(f'<span style="grid-column:{h + 1}">{h:02d}:00</span>' for h in (0, 6, 12, 18))
        leyenda = "".join(f'<span><i class="q{i}"></i>{esc(rotulo)}</span>' for i, rotulo in enumerate(N["heat_classes"]))
        filas = "".join(
            f'<tr><th scope="row">{N["days"][(d0 + timedelta(i)).weekday()]} {i + 1}</th>'
            + "".join(f"<td>{v}</td>" for v in fila) + f"<td>{sum(fila)}</td></tr>"
            for i, fila in enumerate(G)
        )
        cabeza = "".join(f'<th scope="col">{esc(c)}</th>' for c in [N["day"], *(f"{h:02d}" for h in range(24)), N["total"]])
        return f"""<figure class="chart heat glass">
<figcaption><b>{self.t(N["heat_title"])}</b><span>{self.t(N["heat_sub"])}</span></figcaption>
<div class="hours" aria-hidden="true">{horas}</div>
<div class="grid" role="img" aria-label="{self.a(N["heat_aria"])}" data-nth="{self.a(N["nth"])}" data-unit="{self.a(N["heat_unit"])}" data-unit-one="{self.a(N["heat_unit_one"])}">{semanas}<span class="tip" hidden></span></div>
<p class="legend"><span>{self.t(N["heat_legend"])}</span>{leyenda}</p>
<p class="note">{self.t(N["heat_note"])}</p>
<details><summary>{self.t(N["heat_table_summary"])}</summary><div class="scroll" tabindex="0" role="region" aria-label="{self.a(N["heat_table_caption"])}"><table class="weeks"><caption>{self.t(N["heat_table_caption"])}</caption><thead><tr>{cabeza}</tr></thead><tbody>{filas}</tbody></table></div></details>
</figure>"""

    def semanas(self):
        N, filas = self.T["numbers"], []
        for inicio in range(-DESDE.weekday(), len(SERIE), 7):
            semana = [SERIE[i] if 0 <= i < len(SERIE) else None for i in range(inicio, inicio + 7)]
            celdas = "".join(f"<td>{'' if v is None else v}</td>" for v in semana)
            filas.append(
                f'<tr><th scope="row">{len(filas) + 1}</th>{celdas}'
                f"<td>{self.miles(sum(v or 0 for v in semana))}</td></tr>"
            )
        cabeza = "".join(f'<th scope="col">{esc(d)}</th>' for d in [N["week_of"], *N["days"], N["total"]])
        return f'<table class="weeks"><caption>{self.t(N["table_caption"])}</caption><thead><tr>{cabeza}</tr></thead><tbody>{"".join(filas)}</tbody></table>'

    def tabla_cifras(self, filas, titulo):
        N = self.T["numbers"]
        cabeza = "".join(f'<th scope="col">{esc(c)}</th>' for c in N["cols"])
        cuerpo = "".join(
            f'<tr><td class="n">{self.t(f["n"])}</td><th scope="row">{self.t(f["what"])}</th><td>{self.t(f["how"])}</td></tr>' for f in filas
        )
        return f'<table class="tbl figs" aria-label="{self.a(titulo)}"><thead><tr>{cabeza}</tr></thead><tbody>{cuerpo}</tbody></table>'

    def cifras(self):
        N = self.T["numbers"]
        return f"""<section id="numbers" class="wrap">
<h2>{self.t(N["h"])}</h2>
<p class="lead">{self.t(N["p"])}</p>
<div class="charts">
{self.grafico()}
{self.mapa()}
</div>
{self.tabla_cifras(N["rows"], N["h"])}
<div class="folds">{self.plegable(N["more_summary"], self.tabla_cifras(N["more"], N["more_summary"]))}</div>
</section>"""

    # ---------------------------------------------------------------- trayectoria y cierre

    def puesto(self, J, titulo="h3"):
        lista = self.lista(J["list"]) if "list" in J else ""
        return (
            f'<li><p class="when">{esc(J["when"])}<span>{esc(J["where"])}</span></p>'
            f'<div><{titulo}>{esc(J["role"])}</{titulo}><p class="org">{esc(J["org"])}</p>{lista}</div></li>'
        )

    def trayectoria(self):
        X, H = self.T["experience"], self.T["skills"]
        habilidades = "".join(
            f'<div style="--c:var(--{f["floor"]})"><dt>{LOSA}{esc(f["name"])}</dt><dd>{esc(f["text"])}</dd></div>' for f in H["rows"]
        )
        return f"""<section id="experience" class="wrap">
<h2>{self.t(X["h"])}</h2>
<ol class="jobs">{"".join(map(self.puesto, X["jobs"]))}</ol>
<h3>{self.t(X["education_h"])}</h3>
<ol class="jobs">{self.puesto(X["education"], "h4")}</ol>
</section>
<section id="skills" class="wrap">
<h2>{self.t(H["h"])}</h2>
<dl class="skills">{habilidades}</dl>
</section>"""

    def contacto(self):
        K, H = self.T["contact"], self.T["hero"]
        return f"""<section id="contact" class="end">
{costa()}
<div class="wrap">
<div><h2>{self.t(K["h"])}</h2>
<p class="lead">{self.t(K["p"])}</p>
<p><a class="mail" href="mailto:{M["email"]}">{M["email"]}</a></p>
<p class="cta"><a class="btn glass" href="{self.raiz}{SITIO[CV[self.lang]]}">{esc(H["cv"])}</a>{self.enlaces()}</p></div>
<div class="ask glass"><h3>{self.t(K["ask_h"])}</h3>{self.lista(K["ask"])}</div>
</div>
</section>"""

    # ---------------------------------------------------------------- página

    def cabeza(self, titulo, indexable=True, raiz=None):
        T, url, propia = self.T, SITIO["url"], CARPETA[self.lang]
        raiz = self.raiz if raiz is None else raiz
        fuentes = "".join(f'<link rel="preload" href="{raiz}fonts/{archivo}.woff2" as="font" type="font/woff2" crossorigin>' for archivo in PRECARGA)
        publica = "" if indexable else '<meta name="robots" content="noindex">'
        if url and indexable:
            publica = f'<link rel="canonical" href="{url}{propia}">' + "".join(
                f'<link rel="alternate" hreflang="{lang}" href="{url}{carpeta}">' for lang, carpeta in CARPETA.items()
            ) + f'<link rel="alternate" hreflang="x-default" href="{url}"><meta property="og:url" content="{url}{propia}">'
            if self.con_og:
                publica += (
                    f'<meta property="og:image" content="{url}{propia}og.jpg"><meta property="og:image:width" content="1200">'
                    f'<meta property="og:image:height" content="630"><meta property="og:image:alt" content="{esc(titulo)}">'
                    '<meta name="twitter:card" content="summary_large_image">'
                )
        H = T["hero"]
        persona = {
            "@context": "https://schema.org", "@type": "Person", "name": M["name"], "email": f"mailto:{M['email']}",
            "description": T["description"].format_map(self.V), "sameAs": [SITIO["github"], SITIO["linkedin"]],
            "jobTitle": H["job"], "worksFor": {"@type": "Organization", "name": H["org"]},
            "affiliation": {"@type": "CollegeOrUniversity", "name": "Universidad Católica del Norte"},
            "address": {"@type": "PostalAddress", "addressLocality": "Coquimbo", "addressCountry": "CL"},
            "knowsLanguage": ["es", "en"],
            "knowsAbout": [
                "LLM agents", "Multi-agent orchestration", "Model Context Protocol", "Retrieval-augmented generation", "DevOps", "CI/CD",
                "Platform engineering", "Access control systems", "CCTV and video surveillance", "Computer networks",
            ],
        }
        if url:
            persona["url"] = url + propia
        estilo = (WEB / "estilo.css").read_text().replace("FONTS/", f"{raiz}fonts/")
        return f"""<!doctype html>
<html lang="{self.lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titulo)}</title>
<meta name="description" content="{self.a(T["description"])}">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#0A2033">
<meta property="og:type" content="profile">
<meta property="og:site_name" content="{esc(M["name"])}">
<meta property="og:title" content="{esc(titulo)}">
<meta property="og:description" content="{self.a(T["description"])}">
<meta property="og:locale" content="{"en_US" if self.lang == "en" else "es_CL"}">
{publica}
<link rel="icon" href="{raiz}favicon.svg" type="image/svg+xml">
{fuentes}
<style>
{estilo}</style>
<script type="application/ld+json">{json.dumps(persona, ensure_ascii=False)}</script>
</head>"""

    def html(self):
        T = self.T
        otro = next(lang for lang in CARPETA if lang != self.lang)
        menu = "".join(f'<a href="#{clave}">{esc(T["nav"][clave])}</a>' for clave in SECCIONES)
        pie = T["footer"]
        return f"""{self.cabeza(T["title"])}
<body>
<a class="skip" href="#main">{esc(T["skip"])}</a>
<header class="head glass"><div class="wrap">
<a class="brand" href="./">{esc(M["name"])}</a>
<nav class="wide" aria-label="{esc(T["nav_label"])}">{menu}</nav>
<a class="lang" href="{self.raiz + CARPETA[otro] or "./"}" lang="{otro}" hreflang="{otro}">{esc(T["other"])}</a>
<details class="menu"><summary>{esc(T["menu"])}</summary><nav class="glass" aria-label="{esc(T["nav_label"])}">{menu}</nav></details>
</div></header>
<main id="main" tabindex="-1">
{self.portada()}
{self.trabajo()}
{self.proyectos()}
{self.orquestacion()}
{self.cifras()}
{self.trayectoria()}
{self.contacto()}
</main>
<footer><div class="wrap"><p>{self.t(pie["made"])}</p><p>{self.t(pie["fonts"])}</p></div></footer>
<script>
{(WEB / "app.js").read_text()}</script>
</body>
</html>
"""

    def no_encontrada(self):
        """La página de «no existe». Se sirve en cualquier ruta, así que enlaza lo suyo desde la raíz del dominio."""
        N = self.T["notfound"]
        inicio = SITIO["url"] or "/"
        return f"""{self.cabeza(N["title"], indexable=False, raiz="/")}
<body>
<main class="lost wrap">
<h1>{esc(N["title"])}</h1>
<p class="lead">{esc(N["p"])}</p>
<p class="cta"><a class="btn main" href="{inicio}{CARPETA[self.lang]}">{esc(N["home"])}</a></p>
</main>
</body>
</html>
"""


def fuentes(paginas):
    """Subconjuntos WOFF2 con las letras que usan las páginas, y la licencia junto a ellos.

    Devuelve el nombre final de cada archivo. Lleva una huella de su contenido, así el navegador
    puede guardarlo un año y una fuente que cambia estrena nombre.
    """
    letras = {ch for pagina in paginas for ch in pagina if ch.isprintable()} | {chr(c) for c in range(0x20, 0x7F)}
    destino = OUT / "fonts"
    destino.mkdir(parents=True, exist_ok=True)
    derechos, nombres = [], {}
    for origen, salida, ejes in FUENTES:
        datos, derecho = recorta(origen, letras, ejes)
        nombres[salida] = f"{salida}.{hashlib.sha256(datos).hexdigest()[:10]}"
        (destino / f"{nombres[salida]}.woff2").write_bytes(datos)
        derechos.append(derecho)
    (destino / "OFL.txt").write_text(licencia(derechos, "this site uses", aviso="sitio"))
    return nombres


def sella(texto, nombres):
    """Cambia cada fuente por su nombre con huella."""
    for limpio, sellado in nombres.items():
        texto = texto.replace(f"fonts/{limpio}.woff2", f"fonts/{sellado}.woff2")
    return texto


def servidor(paginas):
    """Lo que Vercel hace al servir el sitio: cabeceras de seguridad y caché larga para las fuentes.

    La política solo deja correr el script que va dentro de las páginas, identificado por su huella.
    """
    huellas = sorted({
        "'sha256-" + base64.b64encode(hashlib.sha256(codigo.encode()).digest()).decode() + "'"
        for pagina in paginas for codigo in re.findall(r"<script>(.*?)</script>", pagina, flags=re.S)
    })
    politica = "; ".join([
        "default-src 'none'", "script-src " + " ".join(huellas), "style-src 'unsafe-inline'", "font-src 'self'", "img-src 'self'",
        "connect-src 'self'",
        "base-uri 'none'", "form-action 'none'", "frame-ancestors 'none'",
    ])
    return {
        "trailingSlash": True,
        "headers": [
            {"source": "/(.*)", "headers": [
                {"key": "Content-Security-Policy", "value": politica},
                {"key": "X-Content-Type-Options", "value": "nosniff"},
                {"key": "X-Frame-Options", "value": "DENY"},
                {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
                {"key": "Permissions-Policy", "value": "camera=(), geolocation=(), microphone=()"},
            ]},
            {"source": "/fonts/(.*).woff2", "headers": [{"key": "Cache-Control", "value": "public, max-age=31536000, immutable"}]},
        ],
    }


def limpia(conserva_og):
    """Borra la salida anterior. Quedan el enlace con Vercel y, sin --og, las imágenes para compartir."""
    for ruta in sorted(OUT.rglob("*"), reverse=True):
        if ".vercel" in ruta.relative_to(OUT).parts or (conserva_og and ruta.name == "og.jpg"):
            continue
        if ruta.is_file() or ruta.is_symlink():
            ruta.unlink()
        elif not any(ruta.iterdir()):
            ruta.rmdir()


def imagen(pagina, nombres):
    """Imagen de 1200 x 630 para cuando alguien comparte el enlace."""
    tmp = ROOT / "preview"
    tmp.mkdir(exist_ok=True)
    estilo = sella((WEB / "estilo.css").read_text().replace("FONTS/", f"{OUT.as_uri()}/fonts/"), nombres)
    hoja = tmp / f"og-{pagina.lang}.html"
    hoja.write_text(f"""<!doctype html><html lang="{pagina.lang}"><meta charset="utf-8"><style>{estilo}
html,body{{width:1200px;height:630px;overflow:hidden}}
*,*::before,*::after{{animation:none!important}}
.hero{{height:630px;min-height:0;padding:0}} .hero .wrap{{display:block;max-width:none;height:630px;padding:0}}
.hero .intro{{position:absolute;left:64px;top:0;width:620px;height:630px;display:flex;flex-direction:column;justify-content:center}}
.hero h1{{font-size:66px;margin:0 0 26px}} .hero .role{{font-size:33px;margin:0 0 26px}} .hero .lead{{font-size:26px;margin:0}}
.edificio{{position:absolute;left:705px;top:22px;width:470px;max-width:none;margin:0}}
</style><section class="hero">{costa()}<div class="wrap"><div class="intro">{pagina.identidad()}<p class="lead">{pagina.t(pagina.T["hero"]["card"])}</p></div>
{pagina.edificio(enlazado=False)}</div></section></html>""")
    destino = OUT / CARPETA[pagina.lang] / "og.jpg"
    navegador = shutil.which("chromium") or shutil.which("google-chrome-stable") or sys.exit("no hay chromium para --og")
    subprocess.run(
        [navegador, "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=1",
         "--window-size=1200,630", "--virtual-time-budget=4000", f"--screenshot={destino}", hoja.as_uri()],
        check=True, capture_output=True,
    )


def revisa(lang, pagina):
    """Lo que un error de texto rompería sin avisar, y las reglas de contenido de Pablo."""
    anclas, ids = set(re.findall(r'href="#([^"]+)"', pagina)), re.findall(r'\bid="([^"]+)"', pagina)
    if anclas - set(ids):
        sys.exit(f"{lang}: enlaces a secciones que no existen: {sorted(anclas - set(ids))}")
    if len(ids) != len(set(ids)):
        sys.exit(f"{lang}: hay id repetidos: {sorted({i for i in ids if ids.count(i) > 1})}")
    visible = re.sub(r"<(style|script)\b.*?</\1>", "", pagina, flags=re.S)
    if "{" in visible:
        sys.exit(f"{lang}: quedó una {{marca}} sin llenar")
    texto = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", visible)))
    for patron, motivo in PROHIBIDO.items():
        if hallado := re.search(patron, texto, flags=re.I):
            sys.exit(f"{lang}: «{hallado[0]}» {motivo}")
    if faltan := [frase for frase in OBLIGATORIO if frase not in texto]:
        sys.exit(f"{lang}: la página no dice {faltan}")


def main():
    args = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    args.add_argument("--og", action="store_true", help="genera también las imágenes para compartir")
    args = args.parse_args()
    if sum(SERIE) != M["prs_merged"]:
        sys.exit(f"data/prs-por-dia.json suma {sum(SERIE)} y metrics.json dice {M['prs_merged']}: corre scripts/medir_prs.py")
    paginas = {lang: Pagina(lang, args.og or (OUT / carpeta / "og.jpg").exists()) for lang, carpeta in CARPETA.items()}
    if forma(paginas["en"].T) != forma(paginas["es"].T):
        sys.exit("web/en.toml y web/es.toml no tienen las mismas claves")
    salida = {OUT / CARPETA[lang] / "index.html": pagina.html() for lang, pagina in paginas.items()}
    for destino, pagina in salida.items():
        revisa(destino.relative_to(OUT), pagina)
    limpia(conserva_og=not args.og)
    salida[OUT / "404.html"] = paginas["en"].no_encontrada()
    nombres = fuentes(salida.values())
    for destino, pagina in salida.items():
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(sella(pagina, nombres))
    for clave in CV.values():
        cv = OUT / SITIO[clave]
        cv.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(WEB / SITIO[clave], cv)
    (OUT / "vercel.json").write_text(json.dumps(servidor(salida.values()), indent=2) + "\n")
    (OUT / "favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#0A2033"/>'
        '<g stroke="#0A2033" stroke-width="1"><path d="M16 17 27 22 16 27 5 22Z" fill="#42DCC8"/><path d="M16 11 27 16 16 21 5 16Z" fill="#FF8F7A"/>'
        '<path d="M16 5 27 10 16 15 5 10Z" fill="#FFC46B"/></g></svg>\n'
    )
    if SITIO["url"]:
        urls = "".join(f"<url><loc>{SITIO['url']}{carpeta}</loc></url>" for carpeta in CARPETA.values())
        (OUT / "sitemap.xml").write_text(
            f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n'
        )
        (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITIO['url']}sitemap.xml\n")
    if args.og:
        with ThreadPoolExecutor() as hilos:
            list(hilos.map(lambda pagina: imagen(pagina, nombres), paginas.values()))
    for archivo in sorted(p for p in OUT.rglob("*") if p.is_file() and ".git" not in p.parts):
        print(f"{archivo.relative_to(ROOT)}  {archivo.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()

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
from datetime import date, timedelta

from fuentes import licencia, recorta

ROOT = pathlib.Path(__file__).resolve().parent.parent
WEB, OUT = ROOT / "web", ROOT / "site"
FUENTES = [  # archivo de origen, archivo de salida
    ("iAWriterQuattroS-Regular", "pfa-text-400"),
    ("iAWriterQuattroS-Bold", "pfa-text-700"),
    ("iAWriterMonoS-Regular", "pfa-mono-400"),
    ("iAWriterMonoS-Bold", "pfa-mono-700"),
]
CARPETA = {"en": "", "es": "es/"}  # idioma -> carpeta dentro del sitio
PANELES = [  # panel, área de la grilla, segundo en que aparece cada línea
    ("orq-general", "orq", [0.3, 0.8, 1.2, 2.3, 2.7, 3.6]),
    ("arregla-4288", "fix", [2.5, 3.2, 3.8, 4.1, 4.7, 5.0, 5.4]),
    ("verify-4288", "ver", [5.6, 6.1, 6.4, 6.7]),
    ("vigia-pr", "vig", [0.6, 1.2, 1.5, 1.8, 3.0, 3.5]),
    ("cerebro", "mem", [1.0, 1.8, 2.6, 3.3, 4.2, 4.8]),
]
SECCIONES = ["public", "numbers", "round", "tools", "pirca", "product", "contact"]  # las que salen en el menú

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


class Pagina:
    def __init__(self, lang, con_og):
        self.lang, self.con_og = lang, con_og
        self.T = tomllib.loads((WEB / f"{lang}.toml").read_text())
        self.raiz = "../" * CARPETA[lang].count("/")
        self.V = self.valores()

    def miles(self, numero):
        return f"{numero:,}" if self.lang == "en" else f"{numero:,}".replace(",", ".")

    def fecha(self, dia, largo):
        meses = self.T["months" if largo == "short" else "months_long"]
        return self.T[f"date_{largo}"].format(day=dia.day, month=meses[dia.month - 1], year=dia.year)

    def valores(self):
        f, hasta = self.miles, date.fromisoformat(S["hasta"])
        horas = [v for fila in C["por_hora"] for v in fila]
        return {
            "heat_from": self.fecha(date.fromisoformat(C["desde"]), "long"), "heat_to": self.fecha(date.fromisoformat(C["hasta"]), "year"),
            "heat_sessions": f(C["sesiones"]), "heat_peak": max(horas), "heat_hours": len(horas), "heat_active": sum(v > 0 for v in horas),
            "heat_night": round(sum(v for fila in C["por_hora"] for v in fila[:7]) / sum(horas) * 100),
            "heat_full": sum(all(fila) for fila in C["por_hora"]),
            "name": M["name"], "email": M["email"], "measured": M["measured"], "root": self.raiz,
            "github": SITIO["github"], "kit_url": SITIO["kit_url"], "pirca_url": SITIO["pirca_url"],
            "prs": f(M["prs_merged"]), "days": M["window"]["days"], "per_day": round(M["prs_merged"] / M["window"]["days"]),
            "commits": f(M["commits_main"]), "ci_runs": f(M["ci_runs"]), "runners": M["runners"], "machines": M["machines"],
            "sessions": f(M["agent_sessions"]), "peak_agents": M["peak_agents"], "briefs": f(M["briefs"]),
            "briefs_peak": M["briefs_peak_day"], "notes": f(M["notes"]), "scripts": M["fleet_scripts"],
            "lessons": M["lessons"], "lesson_top": M["lesson_top"],
            "loc": f(round(M["loc"], -3)), "tests": f(M["test_files"]), "e2e": M["e2e_specs"],
            "prs_train": f(M["prs_train"]), "peak_batch": S["lote_del_pico"],
            "cycle": round(S["vida_mediana_min"] / 60), "day_pct": round(S["en_un_dia"] * 100),
            "peak": max(SERIE), "peak_day": self.fecha(DESDE + timedelta(PICO), "short"),
            "from_long": self.fecha(DESDE, "long"), "to_long": self.fecha(hasta, "year"),
        }

    def t(self, texto):
        """Texto con sus marcas llenas, como HTML: `código` y [texto](enlace)."""
        texto = esc(texto.format_map(self.V), quote=False)
        texto = re.sub(r"`([^`]+)`", r"<code>\1</code>", texto)
        return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', texto)

    def a(self, texto):
        """Texto con sus marcas llenas, para un atributo."""
        return esc(texto.format_map(self.V))

    # ---------------------------------------------------------------- terminal

    def linea(self, segundo, cruda):
        cruda = cruda.format_map(self.V)
        if not cruda.startswith("$ "):
            return f'<span class="l o" style="--t:{segundo}s">{esc(cruda)}</span>'
        orden, _, nota = cruda[2:].partition("  #")
        nota = f'  <span class="cm">#{esc(nota)}</span>' if nota else ""
        return (
            f'<span class="l c"><span class="ty" style="--t:{segundo}s;--d:{max(0.3, len(cruda) * 0.022):.2f}s;--n:{len(cruda)}">'
            f'<b class="ps">$</b> {esc(orden)}{nota}</span></span>'
        )

    def terminal(self):
        H, paneles = self.T["hero"], []
        for nombre, area, tiempos in PANELES:
            lineas = self.T["panes"][nombre]
            assert len(lineas) == len(tiempos), f"{self.lang}: {nombre} tiene {len(lineas)} líneas y {len(tiempos)} tiempos"
            sello = f'<p class="stamp">{esc(H["stamp"])}</p>' if area == "ver" else ""
            paneles.append(
                f'<div class="pane {area}"><p class="pt">{nombre}</p>'
                f'<pre class="tty">{"".join(self.linea(s, l) for s, l in zip(tiempos, lineas))}</pre>{sello}</div>'
            )
        barra = "".join(f"<span>{self.t(segmento)}</span>" for segmento in H["bar"])
        return f"""<div class="term play" role="group" aria-label="{self.a(H["aria"])}">
<div class="term-bar"><span class="app">herdr</span><span class="win">{esc(H["window"])}</span><span class="count">{esc(H["count"])}</span><button class="replay" type="button" hidden>{esc(H["replay"])}</button></div>
<div class="panes">
<div class="pane me"><p class="pt">pablo</p>
<pre class="tty"><span class="l c"><b class="ps">$</b> whoami</span></pre>
<h1>{esc(M["name"])}</h1>
<p class="tag">{self.t(H["tagline"])}</p>
<p class="story">{self.t(H["story"])}</p>
<p class="links"><a href="mailto:{M["email"]}">{self.t(H["write"])}</a>{self.enlaces(H, H["profile"])}</p>
<pre class="tty last"><span class="l c"><b class="ps">$</b> status</span><span class="l o">  {self.t(H["status"])}<span class="cursor"></span></span></pre>
</div>
<div class="strip" role="group" aria-label="{self.a(H["strip"])}">
{"".join(paneles)}
</div>
</div>
<div class="status"><span class="name">{esc(H["window"])}</span>{barra}<span class="when">{self.t(H["measured"])}</span></div>
</div>
<p class="cap">{self.t(H["caption"])}</p>"""

    def enlaces(self, textos, github):
        """CV, LinkedIn y GitHub, en el orden en que los busca un reclutador."""
        return (
            f'<a href="{self.raiz}{SITIO["cv"]}">{self.t(textos["cv"])}</a>'
            f'<a href="{SITIO["linkedin"]}">{self.t(textos["linkedin"])}</a><a href="{SITIO["github"]}">{self.t(github)}</a>'
        )

    def resumen(self):
        A = self.T["about"]
        return f"""<section id="about" class="wrap">
<h2>{self.t(A["h"])}</h2>
{self.piezas((esc(f["name"]), self.t(f["text"])) for f in A["rows"])}
</section>"""

    # ---------------------------------------------------------------- cifras

    def grafico(self):
        N, dias = self.T["numbers"], len(SERIE)
        tope = -(-max(SERIE) // 50) * 50
        rejilla = "".join(f'<span class="g" style="bottom:{y / tope * 100:g}%"><b>{y}</b></span>' for y in range(0, tope + 1, 50))
        barras = "".join(f'<i style="height:{v / tope * 100:.2f}%" data-v="{v}"></i>' for v in SERIE)
        eje = f'<span class="x" style="left:0">{self.fecha(DESDE, "short")}</span>'
        for i in range(dias):
            dia = DESDE + timedelta(i)
            if dia.day == 1:
                eje += f'<span class="x" style="left:{i / dias * 100:.2f}%">{self.T["months"][dia.month - 1]}</span>'
        return f"""<figure class="chart">
<figcaption><b>{self.t(N["chart_title"])}</b><span>{self.t(N["chart_sub"])}</span></figcaption>
<div class="plot">{rejilla}
<div class="bars" role="img" aria-label="{self.a(N["chart_aria"])}" data-from="{S["desde"]}" data-peak="{PICO}" data-label="{self.a(N["slider"])}" data-unit="{self.a(N["unit"])}" data-unit-one="{self.a(N["unit_one"])}">{barras}</div>
<span class="peak" style="left:calc({(PICO + 1) / dias * 100:.2f}% + 5px);top:calc({100 - max(SERIE) / tope * 100:.2f}% - 1px)">{self.t(N["peak"])}</span>
{eje}<span class="tip" hidden></span></div>
<details><summary>{self.t(N["table_summary"])}</summary><div class="scroll" tabindex="0" role="region" aria-label="{self.a(N["table_caption"])}">{self.semanas()}</div></details>
</figure>"""

    def mapa(self):
        N, G, d0 = self.T["numbers"], C["por_hora"], date.fromisoformat(C["desde"])
        clase = lambda v: (v > 0) + (v >= 10) + (v >= 25) + (v >= 40)  # los cortes de heat_classes
        semanas = "".join(
            f'<div class="week"><span class="wk">{self.fecha(d0 + timedelta(s), "short")}</span><div class="cells">'
            + "".join(f'<i class="q{clase(v)}" data-v="{v}"></i>' for fila in G[s:s + 7] for v in fila) + "</div></div>"
            for s in range(0, len(G), 7)
        )
        horas = "".join(f'<span style="grid-column:{h + 1}">{h:02d}:00</span>' for h in (0, 6, 12, 18))
        leyenda = "".join(f'<span><i class="q{i}"></i>{esc(rotulo)}</span>' for i, rotulo in enumerate(N["heat_classes"]))
        filas = "".join(
            f'<tr><th scope="row">{N["days"][(d0 + timedelta(i)).weekday()]} {self.fecha(d0 + timedelta(i), "short")}</th>'
            + "".join(f"<td>{v}</td>" for v in fila) + f"<td>{sum(fila)}</td></tr>"
            for i, fila in enumerate(G)
        )
        cabeza = "".join(f'<th scope="col">{esc(c)}</th>' for c in [N["day"], *(f"{h:02d}" for h in range(24)), N["total"]])
        return f"""<figure class="chart heat">
<figcaption><b>{self.t(N["heat_title"])}</b><span>{self.t(N["heat_sub"])}</span></figcaption>
<div class="hours" aria-hidden="true">{horas}</div>
<div class="grid" role="img" aria-label="{self.a(N["heat_aria"])}" data-from="{C["desde"]}" data-unit="{self.a(N["heat_unit"])}" data-unit-one="{self.a(N["heat_unit_one"])}">{semanas}<span class="tip" hidden></span></div>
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
                f'<tr><th scope="row">{self.fecha(DESDE + timedelta(inicio), "short")}</th>{celdas}'
                f"<td>{self.miles(sum(v or 0 for v in semana))}</td></tr>"
            )
        cabeza = "".join(f'<th scope="col">{esc(d)}</th>' for d in [N["week_of"], *N["days"], N["total"]])
        return f'<table class="weeks"><caption>{self.t(N["table_caption"])}</caption><thead><tr>{cabeza}</tr></thead><tbody>{"".join(filas)}</tbody></table>'

    def cifras(self):
        N = self.T["numbers"]
        filas = "".join(
            f'<tr><td class="n">{self.t(f["n"])}</td><th scope="row">{self.t(f["what"])}</th><td>{self.t(f["how"])}</td></tr>'
            for f in N["rows"]
        )
        cabeza = "".join(f'<th scope="col">{esc(c)}</th>' for c in N["cols"])
        return f"""<section id="numbers" class="wrap">
<h2>{self.t(N["h"])}</h2>
{"".join(f"<p>{self.t(p)}</p>" for p in N["p"])}
{self.grafico()}
{self.mapa()}
<table class="tbl figs" aria-label="{self.a(N["h"])}"><thead><tr>{cabeza}</tr></thead><tbody>{filas}</tbody></table>
</section>"""

    # ---------------------------------------------------------------- el resto

    def ronda(self):
        R = self.T["round"]
        pasos = "".join(
            f'<li><span class="n" aria-hidden="true">{i}</span><b>{esc(p["name"])}</b><p>{self.t(p["text"])}</p>'
            f'<code class="tool">{esc(p["tool"])}</code></li>'
            for i, p in enumerate(R["stops"], 1)
        )
        flechas = "".join(
            f'<i class="ch {lado}" style="left:calc({x}% - 4.5px)"></i>' for x in (25, 50, 75) for lado in "tb"
        ) + '<i class="ch r"></i><i class="ch l"></i>'
        return f"""<section id="round" class="wrap">
<h2>{self.t(R["h"])}</h2>
<p>{self.t(R["p"])}</p>
<div class="round"><ol>{pasos}</ol><p class="back"><span class="why">{self.t(R["back"])}</span><span aria-hidden="true">{flechas}</span></p></div>
</section>"""

    def piezas(self, filas):
        return '<dl class="pieces">' + "".join(f"<dt>{nombre}</dt><dd>{texto}</dd>" for nombre, texto in filas) + "</dl>"

    def lista(self, items):
        return '<ul class="list">' + "".join(f"<li>{item}</li>" for item in items) + "</ul>"

    def herramientas(self):
        H = self.T["tools"]
        kit = f"<p>{self.t(H['kit'])}</p>" if SITIO["kit_url"] else ""
        return f"""<section id="tools" class="wrap">
<h2>{self.t(H["h"])}</h2>
{self.piezas((self.t(f["name"]), self.t(f["text"])) for f in H["rows"])}
{kit}<p>{self.t(H["credits"])}</p>
</section>"""

    def fallas(self):
        F = self.T["failures"]
        cabeza = "".join(f'<th scope="col">{esc(c)}</th>' for c in F["cols"])
        filas = "".join(
            f'<tr><td class="d"><time datetime="{f["date"]}">{f["date"]}</time></td>'
            f'<th scope="row">{self.t(f["fail"])}</th><td>{self.t(f["rule"])}</td></tr>'
            for f in F["rows"]
        )
        kit = f"<p>{self.t(F['kit'])}</p>" if SITIO["kit_url"] else ""
        return f"""<section id="failures" class="wrap">
<h2>{self.t(F["h"])}</h2>
<p>{self.t(F["p"])}</p>
<table class="tbl fails" aria-label="{self.a(F["h"])}"><thead><tr>{cabeza}</tr></thead><tbody>{filas}</tbody></table>
<h3>{self.t(F["limits_h"])}</h3>
<p>{self.t(F["limits_p"])}</p>
{self.piezas((esc(f["name"]), self.t(f["text"])) for f in F["limits"])}
{kit}</section>"""

    def pirca(self):
        P = self.T["pirca"]
        sesion = "\n".join(
            f'<b class="ps">$</b> {esc(linea[2:])}' if linea.startswith("$ ") else f'<span class="out">{esc(linea)}</span>' for linea in P["shell"]
        )
        return f"""<section id="pirca" class="wrap">
<h2>{self.t(P["h"])}</h2>
<p>{self.t(P["p"])}</p>
<pre class="shell log">{sesion}</pre>
{self.piezas((esc(f["name"]), self.t(f["text"])) for f in P["rows"])}
<p>{self.t(P["more"])}</p>
</section>"""

    def producto(self):
        P = self.T["product"]
        cabeza = "".join(f'<th scope="col">{esc(c)}</th>' for c in P["cols"])
        filas = "".join(
            f'<tr><th scope="row">{self.t(f["name"])}</th><td>{self.t(f["who"])}</td><td>{self.t(f["how"])}</td></tr>' for f in P["rows"]
        )
        ordenes = []
        for linea in P["shell"]:
            orden, _, nota = linea.format_map(self.V)[2:].partition("#")
            ordenes.append(f'<span class="cm"># {esc(nota.strip())}</span>\n<b class="ps">$</b> {esc(orden.rstrip())}')
        return f"""<section id="product" class="wrap">
<h2>{self.t(P["h"])}</h2>
<p>{self.t(P["p"])}</p>
<table class="tbl parts" aria-label="{self.a(P["h"])}"><thead><tr>{cabeza}</tr></thead><tbody>{filas}</tbody></table>
<h3>{self.t(P["agents_h"])}</h3>
<p>{self.t(P["agents_p"])}</p>
<pre class="shell">{chr(10).join(ordenes)}</pre>
{self.lista(self.t(item) for item in P["agents_list"])}
<h3>{self.t(P["assistant_h"])}</h3>
<p>{self.t(P["assistant_p"])}</p>
{self.lista(f"<b>{self.t(f['name'])}</b> {self.t(f['text'])}" for f in P["assistant"])}
</section>"""

    def publico(self):
        P = self.T["public"]
        filas = ((f'<a href="{SITIO["github"]}/{f["repo"]}"><code>{f["repo"]}</code></a>', self.t(f["text"])) for f in P["rows"])
        return f"""<section id="public" class="wrap">
<h2>{self.t(P["h"])}</h2>
<p>{self.t(P["p"])}</p>
{self.piezas(filas)}
<p>{self.t(P["also"])}</p>
</section>"""

    def cierre(self):
        T = self.T
        bloques = "".join(
            f'<div><h2>{self.t(T[clave]["h"])}</h2>{self.lista(self.t(item) for item in T[clave]["list"])}</div>' for clave in ("work", "ask")
        )
        return f"""<section class="wrap duo">{bloques}</section>
<section class="wrap">
<h2>{self.t(T["stack"]["h"])}</h2>
{self.piezas((esc(f["name"]), self.t(f["text"])) for f in T["stack"]["rows"])}
</section>
<section id="contact" class="wrap contact">
<h2>{self.t(T["contact"]["h"])}</h2>
<p>{self.t(T["contact"]["p"])}</p>
<p><a class="mail" href="mailto:{M["email"]}">{M["email"]}</a></p>
<p class="links">{self.enlaces(T["contact"], T["contact"]["github"])}</p>
</section>"""

    # ---------------------------------------------------------------- página

    def cabeza(self, titulo, indexable=True, raiz=None):
        T, url, propia = self.T, SITIO["url"], CARPETA[self.lang]
        raiz = self.raiz if raiz is None else raiz
        fuentes = "".join(
            f'<link rel="preload" href="{raiz}fonts/{archivo}.woff2" as="font" type="font/woff2" crossorigin>'
            for archivo in ("pfa-text-400", "pfa-text-700", "pfa-mono-400")
        )
        publica = "" if indexable else '<meta name="robots" content="noindex">'
        if url and indexable:
            publica = f'<link rel="canonical" href="{url}{propia}">' + "".join(
                f'<link rel="alternate" hreflang="{lang}" href="{url}{carpeta}">' for lang, carpeta in CARPETA.items()
            ) + f'<link rel="alternate" hreflang="x-default" href="{url}"><meta property="og:url" content="{url}{propia}">'
            if self.con_og:
                publica += (
                    f'<meta property="og:image" content="{url}{propia}og.png"><meta property="og:image:width" content="1200">'
                    '<meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">'
                )
        persona = {
            "@context": "https://schema.org", "@type": "Person", "name": M["name"], "jobTitle": T["job"],
            "description": T["description"].format_map(self.V), "sameAs": [SITIO["github"], SITIO["linkedin"]],
            "address": {"@type": "PostalAddress", "addressLocality": "Coquimbo", "addressCountry": "CL"},
            "worksFor": {"@type": "Organization", "name": "Safety Circle"},
            "affiliation": {"@type": "CollegeOrUniversity", "name": "Universidad Católica del Norte"},
            "knowsLanguage": ["es", "en"],
            "knowsAbout": ["LLM agents", "Retrieval-augmented generation", "Model Context Protocol", "DevOps", "CI/CD", "Docker", "Platform engineering"],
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
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#F3F5F8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0F1B2D" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="profile">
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
<header class="top wrap">
<a class="brand" href="./">{esc(M["name"])}</a>
<nav aria-label="{esc(T["nav_label"])}">{menu}</nav>
<a href="{self.raiz + CARPETA[otro] or "./"}" lang="{otro}" hreflang="{otro}">{esc(T["other"])}</a>
</header>
<main id="main" tabindex="-1">
<section class="hero wrap">
{self.terminal()}
</section>
{self.resumen()}
{self.publico()}
{self.cifras()}
{self.ronda()}
{self.herramientas()}
{self.fallas()}
{self.pirca()}
{self.producto()}
{self.cierre()}
</main>
<footer class="wrap"><div><p>{self.t(pie["made"])}</p><p>{self.t(pie["fonts"])}</p></div></footer>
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
<main class="wrap" style="padding-block:18vh">
<h1>{esc(N["title"])}</h1>
<p>{esc(N["p"])}</p>
<p><a href="{inicio}{CARPETA[self.lang]}">{esc(N["home"])}</a></p>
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
    for origen, salida in FUENTES:
        datos, derecho = recorta(origen, letras)
        nombres[salida] = f"{salida}.{hashlib.sha256(datos).hexdigest()[:10]}"
        (destino / f"{nombres[salida]}.woff2").write_bytes(datos)
        derechos.append(derecho)
    (destino / "OFL.txt").write_text(licencia(derechos, "this site uses"))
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
        if ".vercel" in ruta.relative_to(OUT).parts or (conserva_og and ruta.name == "og.png"):
            continue
        if ruta.is_file() or ruta.is_symlink():
            ruta.unlink()
        elif not any(ruta.iterdir()):
            ruta.rmdir()


def imagen(pagina, nombres):
    """Imagen de 1200 x 630 para cuando alguien comparte el enlace."""
    H, tmp = pagina.T["hero"], ROOT / "preview"
    tmp.mkdir(exist_ok=True)
    estilo = sella((WEB / "estilo.css").read_text().replace("FONTS/", f"{OUT.as_uri()}/fonts/"), nombres)
    barra = "".join(f"<span>{pagina.t(segmento)}</span>" for segmento in H["bar"])
    hoja = tmp / f"og-{pagina.lang}.html"
    hoja.write_text(f"""<!doctype html><html lang="{pagina.lang}"><meta charset="utf-8"><style>{estilo}
html,body{{width:1200px;height:630px;overflow:hidden;background:var(--night)}}
.term{{height:630px;border:0;border-radius:0;padding:38px 48px;display:flex;flex-direction:column;font-size:21px}}
.pane.me{{flex:1;min-height:0;padding:38px 48px 28px;border-width:2px}}
.pt{{font-size:20px;line-height:30px;top:-16px;left:30px;padding:0 12px}}
.me h1{{font-size:78px;margin:18px 0 12px}} .me .tag{{font-size:34px;margin-bottom:22px}} .me .story{{font-size:29px;line-height:1.45;max-width:none}}
.status{{flex:none;flex-wrap:nowrap;font-size:18px;margin-top:24px;white-space:nowrap}} .status span{{padding:9px 16px}} .cursor{{width:13px;height:25px}}
</style><div class="term"><div class="pane me"><p class="pt">pablo</p>
<pre class="tty"><span class="l c"><b class="ps">$</b> whoami</span></pre>
<h1>{esc(M["name"])}</h1><p class="tag">{pagina.t(H["tagline"])}</p><p class="story">{pagina.t(H["story"])}</p></div>
<div class="status"><span class="name">{esc(H["window"])}</span>{barra}</div></div></html>""")
    destino = OUT / CARPETA[pagina.lang] / "og.png"
    navegador = shutil.which("chromium") or shutil.which("google-chrome-stable") or sys.exit("no hay chromium para --og")
    subprocess.run(
        [navegador, "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=1", "--force-dark-mode",
         "--window-size=1200,630", "--virtual-time-budget=4000", f"--screenshot={destino}", hoja.as_uri()],
        check=True, capture_output=True,
    )


def revisa(lang, pagina):
    """Lo que un error de texto rompería sin avisar."""
    anclas, ids = set(re.findall(r'href="#([^"]+)"', pagina)), set(re.findall(r'\bid="([^"]+)"', pagina))
    if anclas - ids:
        sys.exit(f"{lang}: enlaces a secciones que no existen: {sorted(anclas - ids)}")
    if "{" in re.sub(r"<(style|script)\b.*?</\1>", "", pagina, flags=re.S):
        sys.exit(f"{lang}: quedó una {{marca}} sin llenar")


def main():
    args = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    args.add_argument("--og", action="store_true", help="genera también las imágenes para compartir")
    args = args.parse_args()
    if sum(SERIE) != M["prs_merged"]:
        sys.exit(f"data/prs-por-dia.json suma {sum(SERIE)} y metrics.json dice {M['prs_merged']}: corre scripts/medir_prs.py")
    paginas = {lang: Pagina(lang, args.og or (OUT / carpeta / "og.png").exists()) for lang, carpeta in CARPETA.items()}
    if forma(paginas["en"].T) != forma(paginas["es"].T):
        sys.exit("web/en.toml y web/es.toml no tienen las mismas claves")
    limpia(conserva_og=not args.og)
    salida = {OUT / CARPETA[lang] / "index.html": pagina.html() for lang, pagina in paginas.items()}
    for destino, pagina in salida.items():
        revisa(destino.relative_to(OUT), pagina)
    salida[OUT / "404.html"] = paginas["en"].no_encontrada()
    nombres = fuentes(salida.values())
    for destino, pagina in salida.items():
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(sella(pagina, nombres))
    cv = OUT / SITIO["cv"]
    cv.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(WEB / SITIO["cv"], cv)
    (OUT / "vercel.json").write_text(json.dumps(servidor(salida.values()), indent=2) + "\n")
    (OUT / "favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#0F1B2D"/>'
        '<path d="M7 10l6 6-6 6" fill="none" stroke="#E8ECF2" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
        '<rect x="17" y="9" width="8" height="14" rx="1" fill="#F5B700"/></svg>\n'
    )
    if SITIO["url"]:
        urls = "".join(f"<url><loc>{SITIO['url']}{carpeta}</loc></url>" for carpeta in CARPETA.values())
        (OUT / "sitemap.xml").write_text(
            f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n'
        )
        (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITIO['url']}sitemap.xml\n")
    if args.og:
        for pagina in paginas.values():
            imagen(pagina, nombres)
    for archivo in sorted(p for p in OUT.rglob("*") if p.is_file() and ".git" not in p.parts):
        print(f"{archivo.relative_to(ROOT)}  {archivo.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()

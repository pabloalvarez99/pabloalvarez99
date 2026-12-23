#!/usr/bin/env python3
"""Imprime los CV públicos en PDF desde web/cv/cv.en.html y web/cv/cv.es.html. Necesita chromium.

    python3 scripts/build_cv.py

Son públicos: no llevan teléfono. El sitio los copia tal cual con scripts/build_site.py.
"""
import pathlib
import shutil
import subprocess
import sys
import tempfile
import tomllib
from concurrent.futures import ThreadPoolExecutor

WEB = pathlib.Path(__file__).resolve().parent.parent / "web"
SITIO = tomllib.loads((WEB / "sitio.toml").read_text())


def imprime(lang, clave):
    navegador = shutil.which("chromium") or shutil.which("google-chrome-stable") or sys.exit("no hay chromium")
    destino = WEB / SITIO[clave]
    with tempfile.TemporaryDirectory() as perfil:
        subprocess.run(
            [navegador, "--headless=new", f"--user-data-dir={perfil}", "--no-pdf-header-footer", f"--print-to-pdf={destino}",
             (WEB / "cv" / f"cv.{lang}.html").as_uri()],
            check=True, capture_output=True,
        )
    return destino


if __name__ == "__main__":
    with ThreadPoolExecutor() as hilos:
        for destino in hilos.map(imprime, ("en", "es"), ("cv", "cv_es")):
            print(destino.relative_to(WEB.parent))

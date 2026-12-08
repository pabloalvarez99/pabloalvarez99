"""Subconjuntos de iA Writer Quattro S y Mono S para los gráficos del perfil y para el sitio.

Un subconjunto es una versión modificada de la fuente. Para repartirla, la SIL OFL pide que
lleve otro nombre (PFA Text y PFA Mono) y que la licencia viaje con ella.
"""
import io
import pathlib
import sys

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT_DIR = pathlib.Path("/usr/share/fonts/ttf-ia-writer")
FAMILIA = {"iAWriterQuattroS": "PFA Text", "iAWriterMonoS": "PFA Mono"}


def recorta(archivo, letras):
    """Devuelve el WOFF2 de esa fuente con solo esas letras, y el aviso de derechos de la original."""
    origen, estilo = archivo.split("-")
    familia = FAMILIA[origen]
    fuente = TTFont(FONT_DIR / f"{archivo}.ttf", recalcTimestamp=False)
    faltan = sorted(ch for ch in letras if ord(ch) not in fuente.getBestCmap())
    if faltan:
        sys.exit(f"{archivo} no tiene las letras {faltan!r}: cámbialas en el texto")
    nombres = fuente["name"]
    derecho, original = nombres.getDebugName(0), nombres.getDebugName(4)
    opciones = subset.Options()
    opciones.layout_features = ["kern"]
    recorte = subset.Subsetter(opciones)
    recorte.populate(unicodes=[ord(ch) for ch in letras])
    recorte.subset(fuente)
    nombres.names = []
    for numero, texto in (
        (0, derecho), (1, familia), (2, estilo), (3, f"{familia} {estilo}, a subset of {original}"),
        (4, f"{familia} {estilo}"), (6, f"{familia.replace(' ', '')}-{estilo}"),
        (13, "This Font Software is licensed under the SIL Open Font License, Version 1.1."),
        (14, "https://openfontlicense.org"),
    ):
        nombres.setName(texto, numero, 3, 1, 0x409)
    fuente.flavor = "woff2"
    salida = io.BytesIO()
    fuente.save(salida)
    return salida.getvalue(), derecho


def licencia(derechos, donde):
    """El texto que acompaña a las fuentes: qué son, de quién son los derechos y la licencia entera."""
    return (
        "PFA Text and PFA Mono are subsets of iA Writer Quattro S and iA Writer Mono S\n"
        "(https://github.com/iaolo/iA-Fonts). They carry new names because they are modified\n"
        f"versions: each file holds only the characters {donde}.\n\n"
        + "\n".join(dict.fromkeys(derechos))
        + "\n\nThis Font Software is licensed under the SIL Open Font License, Version 1.1.\n"
        "This license is copied below, and is also available with a FAQ at:\nhttps://openfontlicense.org\n\n\n"
        + (ROOT / "web" / "OFL-1.1.txt").read_text()
    )

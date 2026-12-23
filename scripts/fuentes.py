"""Subconjuntos de iA Writer (gráficos del perfil y terminales del sitio) y de Mona Sans (sitio).

Un subconjunto es una versión modificada de la fuente. Para repartirla, la SIL OFL pide que
lleve otro nombre (PFA Text, PFA Mono, PFA Sans, PFA Display) y que la licencia viaje con ella.
"""
import io
import pathlib
import sys

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT_DIR = pathlib.Path("/usr/share/fonts/ttf-ia-writer")
FAMILIA = {"iAWriterQuattroS": "PFA Text", "iAWriterMonoS": "PFA Mono", "MonaSans": "PFA Sans", "MonaSansExpanded": "PFA Display"}
MONA = ROOT / "web" / "fuentes" / "MonaSans.ttf"  # variable, con ejes wdth y wght
AVISOS = {
    "ia": (
        "PFA Text and PFA Mono are subsets of iA Writer Quattro S and iA Writer Mono S\n"
        "(https://github.com/iaolo/iA-Fonts). They carry new names because they are modified\n"
        "versions: each file holds only the characters {donde}.\n\n"
    ),
    "sitio": (
        "PFA Sans and PFA Display are static subsets of Mona Sans (https://github.com/github/mona-sans).\n"
        "PFA Mono is a subset of iA Writer Mono S (https://github.com/iaolo/iA-Fonts). They carry new\n"
        "names because they are modified versions: each file holds only the characters {donde}.\n\n"
    ),
}


def abre(archivo, ejes):
    """La fuente completa. Con ejes, una versión fija de Mona Sans en ese ancho y ese peso."""
    if not ejes:
        return TTFont(FONT_DIR / f"{archivo}.ttf", recalcTimestamp=False)
    return instancer.instantiateVariableFont(TTFont(MONA, recalcTimestamp=False), ejes)


def recorta(archivo, letras, ejes=None):
    """Devuelve el WOFF2 de esa fuente con solo esas letras, y el aviso de derechos de la original."""
    origen, estilo = archivo.split("-")
    familia = FAMILIA[origen]
    fuente = abre(archivo, ejes)
    faltan = sorted(ch for ch in letras if ord(ch) not in fuente.getBestCmap())
    if faltan:
        sys.exit(f"{archivo} no tiene las letras {faltan!r}: cámbialas en el texto")
    nombres = fuente["name"]
    derecho, original = nombres.getDebugName(0), nombres.getDebugName(4)
    opciones = subset.Options()
    opciones.layout_features = ["kern", "tnum"] if ejes else ["kern"]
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


def licencia(derechos, donde, aviso="ia"):
    """El texto que acompaña a las fuentes: qué son, de quién son los derechos y la licencia entera."""
    return (
        AVISOS[aviso].format(donde=donde)
        + "\n".join(dict.fromkeys(derechos))
        + "\n\nThis Font Software is licensed under the SIL Open Font License, Version 1.1.\n"
        "This license is copied below, and is also available with a FAQ at:\nhttps://openfontlicense.org\n\n\n"
        + (ROOT / "web" / "OFL-1.1.txt").read_text()
    )

"""El edificio de la portada: seis pisos de vidrio en isometría, uno por cada capa del trabajo.

Cada piso es un enlace a su sección, con su color en --c. El SVG es solo para la vista: los mismos
enlaces, con texto, van en los rótulos que pone scripts/build_site.py. El estilo y el movimiento viven en web/estilo.css.
"""
import math

ANCHO, ALTO = 620, 772
KX, KY = 17.5, 7.6  # píxeles por unidad del piso, que mide 10 x 10
OX, OY = 190, 74  # esquina de atrás del piso más alto
PASO, LOSA = 104, 9  # distancia entre pisos y grosor de cada losa
RIEL = (9.35, 1.5)  # por dónde sube el cableado
PISOS = ["agents", "tools", "apps", "data", "infra", "doors"]  # de arriba a abajo


class Piso:
    def __init__(self, indice):
        self.i, self.y0, self.partes = indice, OY + indice * PASO, []

    def p(self, x, y, z=0):
        return f"{OX + (x - y) * KX:.0f} {self.y0 + (x + y) * KY - z:.0f}"

    def forma(self, clase, *puntos, cierra=True):
        self.partes.append(f'<path class="{clase}" d="M{"L".join(self.p(*q) for q in puntos)}{"Z" if cierra else ""}"/>')

    def linea(self, *puntos, clase="ln"):
        self.forma(clase, *puntos, cierra=False)

    def caja(self, x, y, w, d, h, z=0):
        self.forma("bl", (x, y + d, z), (x + w, y + d, z), (x + w, y + d, z + h), (x, y + d, z + h))
        self.forma("br", (x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h))
        self.forma("bt", (x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h))

    def circulo(self, clase, x, y, z, r):
        cx, cy = self.p(x, y, z).split()
        self.partes.append(f'<circle class="{clase}" cx="{cx}" cy="{cy}" r="{r}"/>')

    def cilindro(self, x, y, r, h):
        a, b = r * math.sqrt(2) * KX, r * math.sqrt(2) * KY
        cx, cy = OX + (x - y) * KX, self.y0 + (x + y) * KY
        self.partes.append(
            f'<path class="br" d="M{cx - a:.0f} {cy - h:.0f}V{cy:.0f}A{a:.0f} {b:.0f} 0 0 0 {cx + a:.0f} {cy:.0f}V{cy - h:.0f}"/>'
            f'<ellipse class="bt" cx="{cx:.0f}" cy="{cy - h:.0f}" rx="{a:.0f}" ry="{b:.0f}"/>'
        )
        for z in (h * 0.36, h * 0.68):
            self.partes.append(f'<path class="ln" d="M{cx - a:.0f} {cy - z:.0f}A{a:.0f} {b:.0f} 0 0 0 {cx + a:.0f} {cy - z:.0f}"/>')

    def losa(self):
        esquinas = (0, 0), (10, 0), (10, 10), (0, 10)
        self.forma("top", *esquinas)
        self.partes[-1] = self.partes[-1].replace("<path", f'<path fill="url(#luz{self.i})"')
        self.forma("el", (0, 10), (10, 10), (10, 10, -LOSA), (0, 10, -LOSA))
        self.forma("er", (10, 0), (10, 10), (10, 10, -LOSA), (10, 0, -LOSA))
        self.linea((0, 10), (10, 10), (10, 0), clase="brillo")

    def vidrio(self, alto=70):
        """Las dos paredes de adelante, casi invisibles, con sus montantes."""
        self.forma("muro", (0, 10), (10, 10), (10, 10, alto), (0, 10, alto))
        self.forma("muro", (10, 0), (10, 10), (10, 10, alto), (10, 0, alto))
        for t in (0, 2.5, 5, 7.5, 10):
            self.linea((t, 10), (t, 10, alto), clase="mt")
            if t < 10:
                self.linea((10, t), (10, t, alto), clase="mt")

    def svg(self):
        nombre = PISOS[self.i]
        return (
            f'<a class="piso" data-piso="{nombre}" href="#{nombre}" tabindex="-1" style="--c:var(--{nombre});--i:{len(PISOS) - 1 - self.i}">'
            f'<radialGradient id="luz{self.i}" cx=".5" cy=".55" r=".62"><stop stop-color="var(--{nombre})" stop-opacity=".42"/>'
            f'<stop offset="1" stop-color="var(--{nombre})" stop-opacity=".07"/></radialGradient>{"".join(self.partes)}</a>'
        )


def agentes(p):
    centro, satelites = (5, 5, 46), [(1.9, 4.6, 26), (4.6, 1.9, 26), (8.2, 5.2, 24), (5.2, 8.2, 24), (8, 8, 22)]
    for s in satelites:
        p.linea(centro, s)
        p.linea(s, (s[0], s[1], 0), clase="mt")
        p.circulo("orbe", *s, 9)
    p.circulo("halo", *centro, 34)
    p.circulo("orbe", *centro, 17)


def herramientas(p):
    altos = ((10, 22, 12, 30), (24, 14, 38, 16), (12, 34, 18, 26), (30, 16, 24, 12))
    for fila, valores in enumerate(altos):
        for columna, h in enumerate(valores):
            p.caja(1 + columna * 2.15, 1 + fila * 2.15, 1.45, 1.45, h)


def apps(p):
    p.caja(1.2, 6.4, 5, 0.35, 50)
    for z, largo in ((38, 4.2), (28, 2.6), (20, 3.4), (12, 1.8)):
        p.linea((1.6, 6.75, z), (1.6 + largo, 6.75, z), clase="luz")
    p.caja(8, 4.2, 0.35, 2.5, 58)
    for z, largo in ((46, 1.7), (36, 1.1), (14, 1.7)):
        p.linea((8.35, 6.3, z), (8.35, 6.3 - largo, z), clase="luz")


def datos(p):
    p.cilindro(8.1, 2.9, 1.25, 38)
    p.forma("tabique", (5.6, 4.4), (10, 4.4), (10, 4.4, 50), (5.6, 4.4, 50))
    p.cilindro(6.3, 6.3, 1.25, 38)
    p.forma("tabique", (4.4, 5.6), (4.4, 10), (4.4, 10, 50), (4.4, 5.6, 50))
    p.cilindro(2.9, 8.1, 1.25, 38)


def servidores(p):
    for x in (0.9, 3.1, 5.3):
        p.caja(x, 5.6, 1.6, 1.7, 56)
        for z in (12, 21, 30, 39, 48):
            p.linea((x + 0.25, 7.3, z), (x + 1.0, 7.3, z), clase="luz")
    p.caja(7.9, 4.4, 1.3, 1.8, 12)
    for x in (1.7, 3.9, 6.1):
        p.linea((x, 7.3), (x, 8.7), (8.6, 8.7), (8.6, 6.2), clase="cable")


def puertas(p):
    p.forma("cono", (7.6, 2.6, 60), (2.2, 9.2), (6.4, 9.4))
    p.caja(1.6, 6.2, 0.3, 0.3, 58)
    p.caja(4.3, 6.2, 0.3, 0.3, 58)
    p.caja(1.6, 6.2, 3, 0.3, 5, 58)
    p.forma("hoja", (1.9, 6.4), (3, 8.4), (3, 8.4, 54), (1.9, 6.4, 54))
    p.caja(5.2, 6.2, 0.3, 0.3, 26)
    p.circulo("punto", 5.35, 6.5, 22, 2.6)
    p.linea((8, 2.2), (8, 2.2, 64), clase="poste")
    p.caja(7.1, 2, 1.3, 0.6, 10, 58)
    x, y = p.p(4.6, 8.4).split()
    p.partes.append(f'<path class="persona" d="M{int(x) - 7} {y}v-17a7 7 0 0 1 14 0v17a7 3 0 0 1-14 0z"/><circle class="persona" cx="{x}" cy="{int(y) - 31}" r="5.5"/>')


DIBUJOS = [agentes, herramientas, apps, datos, servidores, puertas]


def torre():
    """El SVG completo. Los pisos se dibujan desde el suelo, así los de arriba tapan a los de abajo."""
    grupos = []
    for indice in reversed(range(len(PISOS))):
        piso = Piso(indice)
        piso.losa()
        DIBUJOS[indice](piso)
        if indice:
            piso.linea((*RIEL, 0), (*RIEL, PASO), clase="riel")
        piso.vidrio()
        x, y = piso.p(10, 0).split()
        piso.partes.append(f'<path class="guia" d="M{int(x) + 5} {y}H400"/>')
        grupos.append(piso.svg())
    base, techo = Piso(len(PISOS) - 1), Piso(0)
    x, y = base.p(*RIEL).split()
    recorrido = int(y) - int(techo.p(*RIEL).split()[1])
    pulso = f'<circle class="pulso" cx="{x}" cy="{y}" r="4.5" style="--sube:-{recorrido}px"/>'
    return f'<svg class="torre" viewBox="0 0 {ANCHO} {ALTO}" aria-hidden="true">{"".join(grupos)}{pulso}</svg>'


def altura(indice):
    """Dónde queda, en % del alto del dibujo, la esquina derecha de cada piso. Ahí va su rótulo."""
    return (OY + indice * PASO + 10 * KY) / ALTO * 100

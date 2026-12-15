#!/usr/bin/env python3
"""Genera los gráficos del perfil desde metrics.json.

    python3 scripts/build.py

Escribe assets/hero.svg, assets/route-dark.svg y assets/route-light.svg.
Las fuentes van dentro de cada SVG como subconjunto WOFF2, porque GitHub no deja que un SVG
cargue recursos externos. Son subconjuntos de iA Writer Mono S y Quattro S con nombre propio
(scripts/fuentes.py); su licencia, la SIL OFL, queda en assets/OFL.txt.
"""
import base64
import json
import pathlib
from html import escape

from fontTools.ttLib import TTFont

from fuentes import FONT_DIR, licencia, recorta

ROOT = pathlib.Path(__file__).resolve().parent.parent
FACES = {
    "m": ("iAWriterMonoS-Regular", "PfMono", 400),
    "mb": ("iAWriterMonoS-Bold", "PfMono", 700),
    "q": ("iAWriterQuattroS-Regular", "PfQuattro", 400),
    "qb": ("iAWriterQuattroS-Bold", "PfQuattro", 700),
}
NOTICES = []  # avisos de derechos de las fuentes que quedaron dentro de algún SVG
M = json.loads((ROOT / "metrics.json").read_text())


def n(value):
    return f"{value:,}"


class Svg:
    """Acumula elementos y recuerda qué letras usa cada fuente para subsetearla."""

    def __init__(self, width, height):
        self.w, self.h = width, height
        self.parts = []
        self.used = {key: set() for key in FACES}
        self._adv = {}

    def add(self, markup):
        self.parts.append(markup)

    def advance(self, face, text, size):
        if face not in self._adv:
            font = TTFont(FONT_DIR / f"{FACES[face][0]}.ttf")
            cmap, hmtx = font.getBestCmap(), font["hmtx"]
            self._adv[face] = (cmap, hmtx, font["head"].unitsPerEm)
        cmap, hmtx, upm = self._adv[face]
        return sum(hmtx[cmap[ord(ch)]][0] for ch in text) * size / upm

    def text(self, x, y, content, face="m", size=13, fill="#fff", anchor="start", extra=""):
        self.used[face].update(content)
        family, weight = FACES[face][1], FACES[face][2]
        return (
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-weight="{weight}" '
            f'font-size="{size}" fill="{fill}" text-anchor="{anchor}" xml:space="preserve" {extra}>{escape(content)}</text>'
        )

    def font_css(self):
        css = []
        for key, (file, family, weight) in FACES.items():
            chars = {ch for ch in self.used[key] if ch.isprintable()}
            if not "".join(chars).strip():
                continue
            font, notice = recorta(file, chars)
            NOTICES.append(notice)
            css.append(
                f"@font-face{{font-family:{family};font-weight:{weight};"
                f"src:url(data:font/woff2;base64,{base64.b64encode(font).decode()}) format('woff2')}}"
            )
        return "".join(css)

    def render(self, title, desc, css=""):
        body = "".join(self.parts)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}" role="img" aria-labelledby="t d">'
            f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>'
            f"<style>{self.font_css()}{css}</style>{body}</svg>\n"
        )


# ---------------------------------------------------------------- hero

INK, PANE, RULE = "#0F1B2D", "#132238", "#2A3C58"
PAPER, SOFT, MUTED, DIM, AMBER = "#E8ECF2", "#B9C4D4", "#8E9CB1", "#5F6F86", "#F5B700"
MONO_SIZE, LINE = 12.5, 18.5
CHAR = MONO_SIZE * 0.6

HERO_CSS = (
    # El estado base es el final: si un visor no anima, se ve todo el contenido.
    "@keyframes ty{from{opacity:1;transform:scaleX(1)}to{opacity:1;transform:scaleX(0)}}"
    "@keyframes fi{from{opacity:0}to{opacity:1}}"
    "@keyframes st{from{opacity:0;transform:scale(1.4)}to{opacity:1;transform:scale(1)}}"
    "@keyframes bl{0%,55%{opacity:1}56%,100%{opacity:0}}"
    ".cv{opacity:0;transform-box:fill-box;transform-origin:100% 50%}"
    ".st{transform-box:fill-box;transform-origin:50% 50%}"
    ".cur{animation:bl 1.1s steps(1) infinite}"
    "@media (prefers-reduced-motion:reduce){.cv,.f,.st,.cur{animation:none!important}}"
)


def pane(svg, x, y, w, h, title, focused=False):
    stroke = AMBER if focused else RULE
    svg.add(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PANE}" '
        f'stroke="{stroke}" stroke-width="{1.5 if focused else 1}"/>'
    )
    label_w = len(title) * 12 * 0.6 + 14
    svg.add(f'<rect x="{x + 14}" y="{y - 8}" width="{label_w:.1f}" height="16" fill="{PANE}"/>')
    svg.add(svg.text(x + 21, y + 4, title, "mb" if focused else "m", 12, AMBER if focused else MUTED))


def terminal(svg, x, y, lines):
    """lines: (inicio en segundos, texto). `$ …` se escribe; el resto aparece."""
    base = y + 33
    for index, (start, raw) in enumerate(lines):
        ly = base + index * LINE
        lx = x + 16
        if raw.startswith("$ "):
            command, _, comment = raw[2:].partition("  #")
            svg.add(svg.text(lx, ly, "$", "mb", MONO_SIZE, AMBER))
            svg.add(svg.text(lx + 2 * CHAR, ly, command, "m", MONO_SIZE, PAPER))
            if comment:
                svg.add(svg.text(lx + (len(command) + 4) * CHAR, ly, "#" + comment, "m", MONO_SIZE, DIM))
            chars = len(raw)
            duration = max(0.3, chars * 0.022)
            svg.add(
                f'<rect class="cv" x="{lx - 2:.1f}" y="{ly - 13}" width="{chars * CHAR + 6:.1f}" height="18" '
                f'fill="{PANE}" style="animation:ty {duration:.2f}s steps({chars},jump-none) {start}s backwards"/>'
            )
        else:
            svg.add(
                f'<g class="f" style="animation:fi .3s ease-out {start}s backwards">'
                + svg.text(lx, ly, raw, "m", MONO_SIZE, MUTED)
                + "</g>"
            )


def fit(svg, face, text, size, width):
    """Achica el tamaño hasta que el texto quepa en `width`."""
    while svg.advance(face, text, size) > width:
        size -= 0.5
    return size


def hero():
    svg = Svg(900, 576)
    svg.add(f'<rect width="900" height="576" rx="12" fill="{INK}"/>')

    # barra de pestañas del multiplexor
    svg.add(svg.text(20, 25, "herdr", "mb", 12, MUTED))
    tab_x = 76
    for label, active in (("1 fleet", True), ("2 release", False), ("3 ci", False), ("4 memory", False)):
        width = len(label) * 7.2 + 18
        if active:
            svg.add(f'<rect x="{tab_x}" y="11" width="{width:.1f}" height="20" rx="4" fill="{RULE}"/>')
        svg.add(svg.text(tab_x + 9, 25, label, "m", 12, PAPER if active else DIM))
        tab_x += width + 6
    svg.add(svg.text(880, 25, "6 panes", "m", 12, DIM, "end"))

    # panel enfocado: quién soy
    px, py, inner = 16, 48, 396
    pane(svg, px, py, 430, 300, "pablo", focused=True)
    tx = px + 18
    svg.add(svg.text(tx, py + 36, "$", "mb", MONO_SIZE, AMBER))
    svg.add(svg.text(tx + 2 * CHAR, py + 36, "whoami", "m", MONO_SIZE, PAPER))
    svg.add(svg.text(tx, py + 88, M["name"], "qb", fit(svg, "qb", M["name"], 42, inner), PAPER))
    tagline = "Own your intelligence. I built mine."
    svg.add(svg.text(tx, py + 119, tagline, "q", fit(svg, "q", tagline, 19, inner), AMBER))
    story = [
        "The harness, the data, the connections,",
        "the runtime, the agents. Built end to end.",
        "AI Engineer. Agents in production,",
        "native Android and iOS, DevOps and platform.",
    ]
    story_size = min(fit(svg, "q", sentence, 16, inner) for sentence in story)
    for index, sentence in enumerate(story):
        svg.add(svg.text(tx, py + 160 + index * 25, sentence, "q", story_size, SOFT))
    svg.add(svg.text(tx, py + 264, "$", "mb", MONO_SIZE, AMBER))
    svg.add(svg.text(tx + 2 * CHAR, py + 264, "status", "m", MONO_SIZE, PAPER))
    status = "  open to AI and platform roles"
    svg.add(svg.text(tx, py + 264 + LINE, status, "m", MONO_SIZE, MUTED))
    svg.add(
        f'<rect class="cur" x="{tx + len(status) * CHAR + 6:.1f}" y="{py + 264 + LINE - 12}" '
        f'width="8" height="15" fill="{AMBER}"/>'
    )

    pane(svg, 454, 48, 430, 146, "orq-general")
    terminal(svg, 454, 48, [
        (0.3, "$ orq-estado"),
        (0.8, "  24 panes   9 PRs open   CI 19 of 23 busy"),
        (1.2, "$ herdr-agente arregla-4288 ~/wt/4288 brief.md"),
        (2.3, "  arregla-4288   opus xhigh   working"),
        (2.7, "$ espera-ci 4288 --al-despertar verify"),
        (3.6, "  turn ended, resumes when CI reports"),
    ])

    pane(svg, 454, 202, 430, 146, "verify-4288")
    terminal(svg, 454, 202, [
        (5.6, "$ verify-pr 4288"),
        (6.1, "  unit 1,863 ok   e2e 390px 158 ok   android ok"),
        (6.4, "  author arregla-4288, verifier verify-4288"),
        (6.7, "  ledger  unit-test-verified"),
    ])
    stamp = "VERIFY APPROVED"
    stamp_w = len(stamp) * 13 * 0.6 + 26
    svg.add(
        f'<g class="st" style="animation:st .28s cubic-bezier(.2,1.4,.4,1) 7.2s backwards">'
        f'<rect x="{868 - stamp_w:.1f}" y="304" width="{stamp_w:.1f}" height="30" rx="5" fill="none" '
        f'stroke="{AMBER}" stroke-width="1.5"/>'
        + svg.text(868 - stamp_w / 2, 324, stamp, "mb", 13, AMBER, "middle")
        + "</g>"
    )

    pane(svg, 16, 364, 284, 164, "arregla-4288")
    terminal(svg, 16, 364, [
        (2.5, "$ wt-new 4288 fix/ronda-sin-senal"),
        (3.2, "$ heavy npm test -w server"),
        (3.8, "  1,863 passed"),
        (4.1, "$ gh pr create"),
        (4.7, "  PR #4288, owner arregla-4288"),
        (5.0, "$ espera-ci 4288"),
        (5.4, "  waiting on an event, 0 tokens"),
    ])

    pane(svg, 308, 364, 284, 164, "vigia-pr")
    terminal(svg, 308, 364, [
        (0.6, "$ vigia-pr  # every 10 min"),
        (1.2, "  red CI, no owner  -> arregla-*"),
        (1.5, "  no verdict        -> verify-*"),
        (1.8, "  PRs without an owner   0"),
        (3.0, "$ ci-idle-watch"),
        (3.5, "  idle runners           0 of 23"),
    ])

    pane(svg, 600, 364, 284, 164, "cerebro")
    terminal(svg, 600, 364, [
        (1.0, '$ cb q "why did the gate fail"'),
        (1.8, "  2026-11-24-release  12-16"),
        (2.6, "$ cb l orquestador/estado -s hoy"),
        (3.3, f"  38 lines, out of {n(M['notes'])} notes"),
        (4.2, "$ meditate  # nightly"),
        (4.8, "  3 lessons -> 1 lint, 2 hooks"),
    ])

    # barra de estado
    svg.add(f'<rect x="16" y="538" width="868" height="26" rx="5" fill="{PANE}" stroke="{RULE}"/>')
    svg.add(f'<rect x="16" y="538" width="58" height="26" rx="5" fill="{AMBER}"/>')
    svg.add(svg.text(45, 555.5, "fleet", "mb", 12, INK, "middle"))
    segments = [
        f"{n(M['prs_merged'])} PRs merged in {M['window']['days']} days",
        f"{M['runners']} runners on {M['machines']} machines",
        f"{n(M['agent_sessions'])} agent sessions",
    ]
    cursor = 90
    for index, segment in enumerate(segments):
        if index:
            svg.add(f'<rect x="{cursor - 13:.1f}" y="544" width="1" height="14" fill="{RULE}"/>')
        svg.add(svg.text(cursor, 555.5, segment, "m", 12, SOFT))
        cursor += len(segment) * 7.2 + 26
    svg.add(svg.text(872, 555.5, f"measured {M['measured']}", "m", 12, DIM, "end"))

    return svg.render(
        f"{M['name']}, AI Engineer. Own your intelligence. I built mine.",
        f"A terminal multiplexer with six panes. {M['name']} built his own intelligence stack end to end: the harness, "
        "the data, the connections, the runtime and the agents. AI Engineer with agents in production, native Android and iOS apps, "
        f"DevOps and platform work, and a fleet of coding agents: {n(M['prs_merged'])} pull requests merged in "
        f"{M['window']['days']} days, {M['runners']} self-hosted runners on {M['machines']} machines and "
        f"{n(M['agent_sessions'])} agent sessions, measured {M['measured']}. "
        "The panes show an orchestrator launching a fixer agent, the fixer opening a pull request, "
        "a watchdog assigning owners, the shared memory answering a question and a separate verifier approving. "
        "Open to AI and platform engineering roles.",
        HERO_CSS,
    )


# ---------------------------------------------------------------- ronda

STOPS = [
    ("Brief", "brief-lint", ["Short, and it points to", "notes, not a long prompt."]),
    ("Agent", "herdr-agente", ["Own pane, own worktree.", "One owner for each PR."]),
    ("Pull request", "wip-gate", ["The fix ships with the", "test that proves it."]),
    ("CI", "heavy, ci-local", [f"{M['runners']} self-hosted runners on", f"{M['machines']} machines, Android too."]),
    ("Verify", "verify-pr", ["A different agent checks", "and signs the verdict."]),
    ("Merge train", "merge_train", ["Ordered merges keep", "main green."]),
    ("Release gate", "release-gate", ["Evidence for each stage:", "command, log and SHA."]),
    ("Production", "verify-scg", ["Android, web and API,", "driven the way users do."]),
]

THEMES = {
    "dark": dict(bg=INK, ink=PAPER, soft=SOFT, muted=MUTED, rule="#3A4E6E", mark=AMBER, on_mark=INK),
    "light": dict(bg="#F3F5F8", ink="#13233A", soft="#3C4C63", muted="#5B6B82", rule="#AEBACB", mark="#F5B700", on_mark="#13233A"),
}


def route(theme):
    c = THEMES[theme]
    svg = Svg(900, 410)
    svg.add(f'<rect width="900" height="410" rx="12" fill="{c["bg"]}"/>')
    xs = [150, 350, 550, 750]
    top, bottom, x0, x1, r = 150, 262, 62, 838, 18

    # circuito: 1-4 por arriba, 5-8 de vuelta por abajo; el lado izquierdo cierra la ronda
    svg.add(
        f'<path d="M{x0},{top + r} Q{x0},{top} {x0 + r},{top} H{x1 - r} Q{x1},{top} {x1},{top + r} '
        f'V{bottom - r} Q{x1},{bottom} {x1 - r},{bottom} H{x0 + r} Q{x0},{bottom} {x0},{bottom - r}" '
        f'fill="none" stroke="{c["ink"]}" stroke-width="2"/>'
    )
    svg.add(
        f'<path d="M{x0},{bottom - r} V{top + r}" fill="none" stroke="{c["ink"]}" stroke-width="2" '
        f'stroke-dasharray="2 7" stroke-linecap="round"/>'
    )
    # sentido de la marcha
    def chevron(x, y, angle):
        return (
            f'<path d="M-5,-5 L1,0 L-5,5" transform="translate({x},{y}) rotate({angle})" fill="none" '
            f'stroke="{c["ink"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    for x in (250, 450, 650):
        svg.add(chevron(x, top, 0))
        svg.add(chevron(x, bottom, 180))
    svg.add(chevron(x1, (top + bottom) / 2, 90))
    svg.add(chevron(x0, (top + bottom) / 2, 270))

    note = ["A failure found in production comes back", "as a brief with a failing test."]
    for row, sentence in enumerate(note):
        svg.add(svg.text(x0 + 30, (top + bottom) / 2 - 4 + row * 19, sentence, "q", 13.5, c["muted"]))

    for index, (label, tool, lines) in enumerate(STOPS):
        upper = index < 4
        x = xs[index] if upper else xs[7 - index]
        y = top if upper else bottom
        for sentence in lines:
            width = svg.advance("q", sentence, 13.5)
            assert width <= 196, f"{sentence!r} mide {width:.0f} px"
        svg.add(f'<circle cx="{x}" cy="{y}" r="14" fill="{c["mark"]}" stroke="{c["bg"]}" stroke-width="4"/>')
        svg.add(svg.text(x, y + 4.5, str(index + 1), "mb", 13, c["on_mark"], "middle"))
        if upper:
            svg.add(svg.text(x, y - 104, tool, "m", 11.5, c["muted"], "middle"))
            svg.add(svg.text(x, y - 80, label, "qb", 17, c["ink"], "middle"))
            for row, sentence in enumerate(lines):
                svg.add(svg.text(x, y - 58 + row * 18, sentence, "q", 13.5, c["soft"], "middle"))
        else:
            svg.add(svg.text(x, y + 44, label, "qb", 17, c["ink"], "middle"))
            for row, sentence in enumerate(lines):
                svg.add(svg.text(x, y + 66 + row * 18, sentence, "q", 13.5, c["soft"], "middle"))
            svg.add(svg.text(x, y + 110, tool, "m", 11.5, c["muted"], "middle"))

    steps = "; ".join(f"{i + 1}. {label} ({tool}): {' '.join(lines)}" for i, (label, tool, lines) in enumerate(STOPS))
    return svg.render(
        "How a change reaches production",
        f"Eight checkpoints on a closed round. {steps}. {' '.join(note)}",
    )


def main():
    out = ROOT / "assets"
    out.mkdir(exist_ok=True)
    (out / "hero.svg").write_text(hero())
    for theme in THEMES:
        (out / f"route-{theme}.svg").write_text(route(theme))
    (out / "OFL.txt").write_text(licencia(NOTICES, "these graphics use"))
    for file in sorted(out.glob("*.svg")):
        print(f"{file.relative_to(ROOT)}  {file.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Logotipo PROVISORIO de Tek-Met: texto pasado a trazos (no depende de fuentes instaladas).
Fuentes: IBM Plex Sans Condensed Bold y IBM Plex Sans SemiBold (licencia OFL, en _build/fuentes).
Uso: ~/venvs/cad/bin/python _build/logo.py  (necesita fontTools)"""
import pathlib
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
RAIZ = pathlib.Path(__file__).resolve().parent.parent
FU = pathlib.Path(__file__).parent / "fuentes"
FONTS = {k: TTFont(FU / f) for k, f in [("b", "IBMPlexSansCondensed-Bold.ttf"), ("s", "IBMPlexSans-SemiBold.ttf")]}
AMBAR, AZUL = "#e0a526", "#10202c"

def texto(s, x, y, size, track, fill, f="b"):
    F = FONTS[f]; gs, cmap, upm = F.getGlyphSet(), F.getBestCmap(), F["head"].unitsPerEm
    esc = size / upm; pen = SVGPathPen(gs); cx = 0.0
    for ch in s:
        g = cmap[ord(ch)]
        gs[g].draw(TransformPen(pen, (esc, 0, 0, -esc, x + cx, y))); cx += gs[g].width * esc + track
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>', cx - track

def marca(x, y, s, fondo, perfil):
    """Cuadrado con un perfil doble T (viga) en el centro."""
    k = s / 64
    p = (f"M{x+14*k} {y+14*k}h{36*k}v8h{-14*k}v20h{14*k}v8h{-36*k}v-8h{14*k}v-20h{-14*k}z").replace("v8h", f"v{8*k}h").replace("v-8h", f"v{-8*k}h").replace("v20h", f"v{20*k}h").replace("v-20h", f"v{-20*k}h")
    return f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{6*k}" fill="{fondo}"/><path fill="{perfil}" d="{p}"/>'

def logo(claro, lema):
    t1 = "#ffffff" if claro else AZUL
    t3 = "#b9c6d0" if claro else "#4a5b68"
    fondo = AMBAR if claro else AZUL
    perfil = AZUL if claro else AMBAR
    y = 44 if lema else 50
    p1, w1 = texto("TEK", 78, y, 42, 0.5, t1)
    guion = f'<rect x="{78 + w1 + 4:.1f}" y="{y - 17}" width="14" height="6" fill="{AMBAR}"/>'
    p2, w2 = texto("MET", 78 + w1 + 22, y, 42, 0.5, t1)
    ancho = 78 + w1 + 22 + w2 + 4
    p3 = ""
    if lema:
        p3, w3 = texto(lema, 79, 66, 10.5, 1.6, t3, "s")
        ancho = max(ancho, 79 + w3 + 4)
    h = 76
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{ancho:.0f}" height="{h}" viewBox="0 0 {ancho:.0f} {h}" role="img" aria-label="Tek-Met">
{marca(4, 8, 60, fondo, perfil)}
{p1}{guion}{p2}{p3}
</svg>
''', ancho

for nombre, claro, lema in [("logo-tekmet", False, "ESTRUCTURAS · RECIPIENTES · PIEZAS A PLANO"),
                            ("logo-tekmet-blanco", True, "ESTRUCTURAS · RECIPIENTES · PIEZAS A PLANO"),
                            ("logo-tekmet-blanco-corto", True, None)]:
    svg, w = logo(claro, lema)
    (RAIZ / "img" / f"{nombre}.svg").write_text(svg, encoding="utf-8")
    print(nombre, round(w))
# favicon SVG: solo la marca
(RAIZ / "favicon.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">{marca(0, 0, 64, AZUL, AMBAR)}</svg>\n', encoding="utf-8")

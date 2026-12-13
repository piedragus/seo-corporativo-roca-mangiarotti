#!/usr/bin/env python3
"""Genera el logo con el texto pasado a trazos (no depende de fuentes instaladas).
Fuente: Liberation Sans Bold (métrica Arial). Uso: <venv>/python _build/logo.py"""
import pathlib
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
RAIZ = pathlib.Path(__file__).resolve().parent.parent
F = TTFont("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")
gs, cmap, upm = F.getGlyphSet(), F.getBestCmap(), F["head"].unitsPerEm

def texto(s, x, y, size, track, fill, ancho_max=None):
    esc = size / upm
    pen = SVGPathPen(gs); cx = 0.0
    for ch in s:
        g = cmap[ord(ch)]
        tp = TransformPen(pen, (esc, 0, 0, -esc, x + cx, y))
        gs[g].draw(tp); cx += gs[g].width * esc + track
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>', cx - track

ESTRIBO = '''<g transform="translate(2 8)">
  <rect x="5" y="5" width="62" height="62" rx="12" stroke="{o}" stroke-width="7" fill="none"/>
  <rect x="5" y="5" width="62" height="62" rx="12" stroke="url(#steel)" stroke-width="5" fill="none"/>
  <path d="M54 20 L68 6" stroke="{o}" stroke-width="9" stroke-linecap="round"/>
  <path d="M54 20 L68 6" stroke="#e65312" stroke-width="5" stroke-linecap="round"/>
</g>'''

def logo(claro, lema):
    t1 = "#ffffff" if claro else "#111820"; t3 = "#aeb8c4" if claro else "#2f3741"
    st = ("#c9d1d9", "#ffffff", "#9aa5b1") if claro else ("#111820", "#48505a", "#0c1116")
    o = "#5b6672" if claro else "#0b0f13"
    p1, w1 = texto("ARMADURAS", 88, 46 if lema else 54, 34, -0.6, t1)
    p2, w2 = texto("ROCA", 88 + w1 + 9, 46 if lema else 54, 34, -0.4, "#e65312")
    ancho = 88 + w1 + 9 + w2 + 4
    p3 = ""
    if lema:
        p3, w3 = texto(lema, 90, 68, 12.2, 1.55, t3)
        ancho = max(ancho, 90 + w3 + 4)
    h = 86
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{ancho:.0f}" height="{h}" viewBox="0 0 {ancho:.0f} {h}" role="img" aria-label="Armaduras Roca">
<defs><linearGradient id="steel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{st[0]}"/><stop offset="0.5" stop-color="{st[1]}"/><stop offset="1" stop-color="{st[2]}"/></linearGradient></defs>
{ESTRIBO.format(o=o)}
{p1}{p2}{p3}
</svg>
''', ancho

for nombre, claro, lema in [("logo-armaduras-roca", False, "CORTE Y DOBLADO DE HIERRO"),
                            ("logo-armaduras-roca-blanco", True, "CORTE Y DOBLADO DE HIERRO"),
                            ("logo-armaduras-roca-blanco-corto", True, None)]:
    svg, w = logo(claro, lema)
    (RAIZ / "img" / f"{nombre}.svg").write_text(svg, encoding="utf-8")
    print(nombre, round(w))

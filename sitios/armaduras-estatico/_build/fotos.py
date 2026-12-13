#!/usr/bin/env python3
"""Convierte las fotos reales a WebP + JPG en varios anchos (sin EXIF).
Uso: python3 -I _build/fotos.py /home/aroca/armaduras-fotos
- Recorta abajo la franja con la fecha que imprime la cámara.
- armaduras-pared: recorte para dejar afuera a la persona.
El generador lee el ancho real de cada archivo para el srcset."""
import sys, pathlib
from PIL import Image, ImageOps
SRC = pathlib.Path(sys.argv[1]); DST = pathlib.Path(__file__).resolve().parent.parent / "img/fotos"
DST.mkdir(parents=True, exist_ok=True)
USAR = ["armadura-larga-taller-1", "armadura-larga-taller-2", "armadura-taller-3",
        "armadura-viga-zanja-1", "armadura-viga-zanja-4", "armaduras-pared",
        "armadura-redonda-aros-taller", "columnas-reticuladas-taller-1", "columnas-reticuladas-taller-2",
        "columnas-reticuladas-taller-3", "columnas-alma-llena-y-reticuladas", "soldando-columna-reticulada",
        "soldando-viga-reticulada", "ilustrativa-andamios", "ilustrativa-mallas", "pilotes-en-pozo", "hierro-doblado-cajon"]
# recorte relativo x0, y0, x1, y1
RECORTE = {"pilotes-en-pozo": (0, .05, 1, 1), "armadura-larga-taller-1": (0, 0, 1, .90), "armadura-larga-taller-2": (0, 0, 1, .90),
           "armadura-viga-zanja-1": (0, 0, 1, .91), "armadura-viga-zanja-4": (0, 0, 1, .91),
           "armaduras-pared": (0, .30, .78, 1.0),
           "armadura-redonda-aros-taller": (0, 0, 1, .92), "columnas-reticuladas-taller-1": (0, 0, 1, .92),
           "columnas-reticuladas-taller-2": (0, 0, 1, .92), "columnas-reticuladas-taller-3": (0, 0, 1, .92),
           "columnas-alma-llena-y-reticuladas": (0, 0, 1, .90), "soldando-columna-reticulada": (0, 0, 1, .92),
           "soldando-viga-reticulada": (0, 0, 1, .92)}
ANCHOS = [1600, 1200, 800, 480]
for f in DST.glob("*"): f.unlink()
for n in USAR:
    im = ImageOps.exif_transpose(Image.open(SRC / f"{n}.jpg")).convert("RGB")
    if n in RECORTE:
        x0, y0, x1, y1 = RECORTE[n]; W, H = im.size
        im = im.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))
    anchos = sorted({min(im.width, 1600)} | {a for a in ANCHOS if a < im.width}, reverse=True)
    for a in anchos:
        c = im.resize((a, round(im.height * a / im.width)), Image.LANCZOS)
        c.save(DST / f"{n}-{a}.jpg", quality=72, optimize=True, progressive=True)
        c.save(DST / f"{n}-{a}.webp", quality=70, method=6)
        print(n, c.size)

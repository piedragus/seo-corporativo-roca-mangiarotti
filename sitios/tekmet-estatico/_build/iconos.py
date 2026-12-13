#!/usr/bin/env python3
"""favicon.ico (16/32/48), apple-touch-icon.png (180) e img/icono-512.png, dibujados con PIL (misma marca que favicon.svg)."""
import pathlib
from PIL import Image, ImageDraw
RAIZ = pathlib.Path(__file__).resolve().parent.parent
def icono(n, margen=0):
    S = 512; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = S / 64
    if margen: d.rectangle((0, 0, S, S), fill="#10202c")
    d.rounded_rectangle((0, 0, S - 1, S - 1), radius=int(6 * k), fill="#10202c")
    pts = [(14, 14), (50, 14), (50, 22), (36, 22), (36, 42), (50, 42), (50, 50), (14, 50), (14, 42), (28, 42), (28, 22), (14, 22)]
    d.polygon([(x * k, y * k) for x, y in pts], fill="#e0a526")
    return im.resize((n, n), Image.LANCZOS)
icono(512).save(RAIZ / "img/icono-512.png")
icono(180, margen=1).convert("RGB").save(RAIZ / "apple-touch-icon.png")
icono(48).save(RAIZ / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
print("ok")

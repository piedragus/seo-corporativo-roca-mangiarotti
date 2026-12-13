#!/usr/bin/env python3
"""Convierte las fotos reales a WebP + JPG en varios anchos (sin EXIF).
Uso: python3 -I _build/fotos.py /home/aroca/tekmet-fotos
- Recorta la franja de abajo donde la cámara imprime la fecha.
- Recorta personas o carteles que no deben salir.
El generador lee el ancho real de cada archivo para el srcset."""
import sys, json, pathlib
from PIL import Image, ImageOps
SRC = pathlib.Path(sys.argv[1]); DST = pathlib.Path(__file__).resolve().parent.parent / "img/fotos"
DST.mkdir(parents=True, exist_ok=True)
USAR = list(json.loads((pathlib.Path(__file__).parent / "fuentes-fotos.json").read_text(encoding="utf-8")))
# recorte relativo x0, y0, x1, y1
SIN_FECHA = (0, 0, 1, .92)
RECORTE = {
    "vigas-reticuladas-grises-1": (0, .04, 1, .92), "vigas-reticuladas-grises-2": SIN_FECHA,
    "viga-reticulada-detalle": SIN_FECHA, "viga-reticulada-taller": (0, 0, 1, .93),
    "escalera-estructura-planta": SIN_FECHA, "tanque-elevado-soporte": (0, 0, 1, .93),
    "bastidores-soporte": SIN_FECHA, "pieza-soldada-negra": (0, 0, 1, .93),
    "marco-herreria": (0, .30, 1, 1),            # afuera el almanaque colgado en la puerta
    "pieza-cilindrica-chapa": (0, .36, 1, 1),    # afuera la persona
    "fresadora-divisor": (0, 0, .78, 1),         # afuera la persona
}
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
    print(n, im.size)

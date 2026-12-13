#!/usr/bin/env python3
"""Exporta de Immich (local) las fotos elegidas a /home/aroca/tekmet-fotos/<nombre>.jpg, SIN EXIF.
Uso: python3 -I _build/exportar_immich.py   (necesita sudo -n para leer la biblioteca y docker para la base)
La lista nombre -> assetId está en FUENTES; las rutas se buscan en la base de Immich."""
import io, subprocess, pathlib, json
from PIL import Image, ImageOps
DST = pathlib.Path("/home/aroca/tekmet-fotos"); DST.mkdir(exist_ok=True)
FUENTES = json.loads((pathlib.Path(__file__).parent / "fuentes-fotos.json").read_text(encoding="utf-8"))
ids = ",".join(f"'{v['asset']}'" for v in FUENTES.values())
sql = f'select id, "originalPath" from asset where id in ({ids})'
out = subprocess.run(["docker", "exec", "immich_postgres", "psql", "-U", "postgres", "-d", "immich", "-t", "-A", "-F", "|", "-c", sql],
                     capture_output=True, text=True, check=True).stdout
rutas = dict(l.split("|", 1) for l in out.strip().splitlines())
for nombre, v in FUENTES.items():
    p = rutas[v["asset"]].replace("/data/", "/mnt/hdd6tb/immich-data/library/").replace("/mnt/external/", "/mnt/hdd6tb/")
    b = subprocess.run(["sudo", "-n", "cat", p], capture_output=True, check=True).stdout
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(b))).convert("RGB")
    im.save(DST / f"{nombre}.jpg", quality=92)   # re-guardada: sin EXIF ni GPS
    print(nombre, im.size)

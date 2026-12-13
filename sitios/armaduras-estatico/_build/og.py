#!/usr/bin/env python3
"""Genera img/og/<pagina>.jpg (1200×630) con chromium headless. Requiere el servidor local en :8765
(python3 -m http.server 8765 desde la raíz del sitio). Uso: python3 -I _build/og.py"""
import json, pathlib, subprocess, html
from PIL import Image
RAIZ = pathlib.Path(__file__).resolve().parent.parent
TMP = pathlib.Path("/home/aroca/armaduras-estatico-capturas/_og"); TMP.mkdir(parents=True, exist_ok=True)
for og, foto, txt in json.loads((RAIZ / "_build/og-lista.json").read_text(encoding="utf-8")):
    fondo = ""
    if foto:
        n = foto[5:]; v = sorted((RAIZ / "img/fotos").glob(f"{n}-*.jpg"), key=lambda p: Image.open(p).size[0])[-1]
        fondo = f"background:linear-gradient(90deg,rgba(13,20,27,.94) 0%,rgba(13,20,27,.78) 55%,rgba(13,20,27,.35) 100%),url(/img/fotos/{v.name}) center/cover;"
    doc = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="/css/estilo.css">
<style>html,body{{margin:0;width:1200px;height:630px;overflow:hidden}}
.og{{width:1200px;height:630px;background:#0d141b;{fondo}color:#fff;position:relative;padding:64px 80px;box-sizing:border-box}}
.og img{{width:400px}}.og h1{{text-wrap:balance;font-size:84px;margin:56px 0 18px;line-height:.95;max-width:900px}}
.og p{{font-size:30px;color:#e3e8ed;margin:0}}.og .f{{position:absolute;left:0;right:0;bottom:0;height:22px;background:repeating-linear-gradient(-45deg,#e65312 0 26px,#0d141b 26px 52px)}}</style></head>
<body><div class="og"><img src="/img/logo-armaduras-roca-blanco.svg" alt=""><h1>{html.escape(txt)}</h1><p>San Justo, La Matanza · Entregas en AMBA</p><div class="f"></div></div></body></html>'''
    (RAIZ / "_build/_og.html").write_text(doc, encoding="utf-8")
    png = TMP / f"{og}.png"
    subprocess.run(["/snap/bin/chromium", "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=4000",
                    "--window-size=1200,630", f"--screenshot={png}", "http://127.0.0.1:8765/_build/_og.html"],
                   stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL, check=True)
    Image.open(png).convert("RGB").save(RAIZ / f"img/og/{og}.jpg", quality=80, optimize=True)
    print(og)
(RAIZ / "_build/_og.html").unlink()

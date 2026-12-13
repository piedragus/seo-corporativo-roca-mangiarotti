#!/usr/bin/env python3
"""Genera img/og/<pagina>.jpg (1200×630) con chromium headless. Requiere el servidor local en :8766
(python3 -m http.server 8766 desde la raíz del sitio). Uso: python3 -I _build/og.py"""
import json, pathlib, subprocess, html
from PIL import Image
RAIZ = pathlib.Path(__file__).resolve().parent.parent
TMP = pathlib.Path("/home/aroca/tekmet-capturas/_og"); TMP.mkdir(parents=True, exist_ok=True)
for og, foto, txt in json.loads((RAIZ / "_build/og-lista.json").read_text(encoding="utf-8")):
    fondo = ""
    if foto:
        n = foto[5:]; v = sorted((RAIZ / "img/fotos").glob(f"{n}-*.jpg"), key=lambda p: Image.open(p).size[0])[-1]
        fondo = f"background:linear-gradient(90deg,rgba(16,32,44,.96) 0%,rgba(16,32,44,.82) 52%,rgba(16,32,44,.30) 100%),url(/img/fotos/{v.name}) center/cover;"
    doc = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="/css/estilo.css">
<style>html,body{{margin:0;width:1200px;height:630px;overflow:hidden}}
.og{{width:1200px;height:630px;background:#10202c;{fondo}color:#fff;position:relative;padding:64px 80px;box-sizing:border-box}}
.og img{{width:420px}}.og h1{{text-wrap:balance;font-size:76px;margin:60px 0 20px;line-height:1;max-width:860px}}
.og p{{font-size:28px;color:#d3dde4;margin:0}}.og .f{{position:absolute;left:0;right:0;bottom:0;height:14px;background:#e0a526}}</style></head>
<body><div class="og"><img src="/img/logo-tekmet-blanco.svg" alt=""><h1>{html.escape(txt)}</h1><p>Taller en San Justo, La Matanza · Trabajos en AMBA</p><div class="f"></div></div></body></html>'''
    (RAIZ / "_build/_og.html").write_text(doc, encoding="utf-8")
    png = TMP / f"{og}.png"
    subprocess.run(["/snap/bin/chromium", "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=4000",
                    "--window-size=1200,630", f"--screenshot={png}", "http://127.0.0.1:8766/_build/_og.html"],
                   stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL, check=True)
    Image.open(png).convert("RGB").save(RAIZ / f"img/og/{og}.jpg", quality=80, optimize=True)
    print(og)
(RAIZ / "_build/_og.html").unlink()

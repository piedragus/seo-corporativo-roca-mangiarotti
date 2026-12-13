#!/usr/bin/env python3
"""Genera las páginas HTML del sitio estático de Armaduras Roca (v2).

Uso:  python3 -I _build/generar.py
Lee contacto de js/datos.js y los anchos reales de img/fotos/. Escribe */index.html, 404.html y sitemap.xml.
La carpeta _build NO se sube al hosting (el .htaccess igual la bloquea).
"""
import json, re, math, pathlib, datetime
from PIL import Image

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DOM = "https://armadurasroca.com.ar"

datos = (RAIZ / "js/datos.js").read_text(encoding="utf-8")
def dato(k):
    m = re.search(k + r'\s*:\s*"([^"]*)"', datos)
    return m.group(1) if m else ""
WA, WA_VIS, TEL, EMAIL, DIR = dato("whatsapp"), dato("whatsapp_visible"), dato("telefono"), dato("email"), dato("direccion")
CP, HORARIO, ZONA = dato("codigo_postal"), dato("horario"), dato("zona")
HIERROS = [(int(a), float(b)) for a, b in re.findall(r"diametro:\s*(\d+),\s*kg_m:\s*([\d.]+)", datos)]
MAPS = "https://www.google.com/maps/search/?api=1&query=Mendoza+4053,+San+Justo,+Buenos+Aires"

ICO_WA = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 11.9 11.9 0 0 0 4.6 4c1.7.7 2.4.8 3.2.7.5-.1 1.5-.6 1.7-1.2s.2-1.1.2-1.2-.2-.2-.4-.3z"/></svg>')
ICO_TEL = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>'

# Mensajes de WhatsApp (cada página usa el suyo para saber de dónde viene la consulta)
M_PLANILLA = "Hola Armaduras Roca, les paso la planilla (o el plano) para presupuestar hierro doblado. La obra es en: "
M_ESTRIBOS = "Hola Armaduras Roca, necesito ___ estribos de ___×___ cm, hierro del ___. Obra en: "
M_CONSULTA = "Hola Armaduras Roca, quiero hacer una consulta: "

NAV = [("/corte-y-doblado-de-hierro/", "Corte y doblado"), ("/estribos/", "Estribos"), ("/armaduras/", "Columnas"),
       ("/#calculadora", "Calculadora"), ("/peso-del-hierro/", "Peso del hierro"), ("/#contacto", "Contacto")]

# ---------------------------------------------------------------- fotos
FOTOS_DIR = RAIZ / "img/fotos"
def variantes(n):
    vs = []
    for p in FOTOS_DIR.glob(f"{n}-*.jpg"):
        w, h = Image.open(p).size
        vs.append((w, h, p.stem))
    return sorted(vs)

def foto(img, alt, sizes="(min-width: 900px) 50vw, 92vw", lazy=True, prioridad=False, w=1200, h=900):
    """img = "foto:<nombre>" (foto real: picture WebP + JPG con anchos reales)."""
    carga = ' loading="lazy" decoding="async"' if lazy else (' fetchpriority="high"' if prioridad else "")
    n = img[5:]
    vs = variantes(n)
    W, H = vs[-1][0], vs[-1][1]
    sw = ", ".join(f"/img/fotos/{s}.webp {w_}w" for w_, h_, s in vs)
    sj = ", ".join(f"/img/fotos/{s}.jpg {w_}w" for w_, h_, s in vs)
    medio = min(vs, key=lambda v: abs(v[0] - 800))[2]
    return (f'<picture><source type="image/webp" srcset="{sw}" sizes="{sizes}">'
            f'<img src="/img/fotos/{medio}.jpg" srcset="{sj}" sizes="{sizes}" alt="{alt}" width="{W}" height="{H}"{carga}></picture>')

def foto_url(img):
    vs = variantes(img[5:]); return DOM + f"/img/fotos/{vs[-1][2]}.jpg"

# ---------------------------------------------------------------- dibujos (SVG propios, no son fotos)
def svg(cuerpo, vb="0 0 320 200", etiqueta=""):
    return f'<svg viewBox="{vb}" role="img" aria-label="{etiqueta}" fill="none" stroke-linecap="round" stroke-linejoin="round">{cuerpo}</svg>'
AC, NA = "#c9d1d9", "#e65312"
DIB_MALLA = svg("".join(f'<path d="M{40+i*30} 30 V150 l30 26" stroke="{AC}" stroke-width="4"/>' for i in range(8)) +
                "".join(f'<path d="M30 {40+j*24} H260" stroke="{AC}" stroke-width="4"/>' for j in range(5)) +
                f'<path d="M30 150 H260 l30 26" stroke="{NA}" stroke-width="6"/>', etiqueta="Esquema de malla especial doblada")
DIB_REDONDA = svg("".join(f'<ellipse cx="160" cy="{40+i*26}" rx="70" ry="16" stroke="{NA if i in (0,5) else AC}" stroke-width="4"/>' for i in range(6)) +
                  "".join(f'<path d="M{160+70*math.cos(a)} {40+16*math.sin(a)} V{170+16*math.sin(a)}" stroke="{AC}" stroke-width="5"/>' for a in [math.pi*k/4 for k in (0,1,3,4,5,7)]),
                  etiqueta="Esquema de armadura redonda con aros")
DIB_ANDAMIO = svg(f'<path d="M80 20 V190 M240 20 V190 M80 70 H240 M80 130 H240 M80 190 H240 M80 20 H240" stroke="{AC}" stroke-width="6"/>'
                  f'<path d="M80 70 L240 130 M240 70 L80 130" stroke="{NA}" stroke-width="4"/>', etiqueta="Esquema de cuerpo de andamio")
DIB_PESO = svg(f'<circle cx="90" cy="100" r="58" stroke="{AC}" stroke-width="6"/>' +
               "".join(f'<path d="M{50+k*16} {52+(k%2)*4} l14 96" stroke="#6b7682" stroke-width="3"/>' for k in range(6)) +
               f'<path d="M170 100 H300" stroke="{NA}" stroke-width="10"/><text x="235" y="80" fill="{AC}" font-size="20" stroke="none" text-anchor="middle" font-family="Barlow Condensed,Arial">kg/m</text>',
               etiqueta="Esquema de barra de hierro aletado")
DIB_PLANILLA = svg(f'<rect x="40" y="16" width="240" height="170" rx="6" stroke="{AC}" stroke-width="4"/>' +
                   "".join(f'<path d="M40 {50+k*28} H280" stroke="#6b7682" stroke-width="2"/>' for k in range(5)) +
                   f'<path d="M100 16 V186 M160 16 V186 M220 16 V186" stroke="#6b7682" stroke-width="2"/>'
                   f'<rect x="114" y="58" width="32" height="18" rx="3" stroke="{NA}" stroke-width="3"/><path d="M114 98 h32 v12" stroke="{NA}" stroke-width="3"/>',
                   etiqueta="Esquema de planilla de doblado")
DIB_ESTRIBOS = svg(f'<rect x="20" y="40" width="90" height="120" rx="8" stroke="{AC}" stroke-width="6"/><path d="M107 46 l-22 22 M104 43 l-22 22" stroke="{NA}" stroke-width="6"/>'
                   f'<rect x="140" y="70" width="70" height="70" rx="8" stroke="{AC}" stroke-width="6"/><path d="M207 76 l-18 18 M204 73 l-18 18" stroke="{NA}" stroke-width="6"/>'
                   f'<circle cx="270" cy="105" r="36" stroke="{AC}" stroke-width="6"/><path d="M290 78 l-16 18 M298 86 l-18 16" stroke="{NA}" stroke-width="6"/>',
                   etiqueta="Estribo rectangular, cuadrado y aro")

# ---------------------------------------------------------------- piezas comunes
def btn_wa(texto, msj, clase="btn btn-wa"):
    return f'<a class="{clase}" data-wa="{msj}" href="https://wa.me/{WA}">{ICO_WA}{texto}</a>'

BTN_ML = '<a class="btn btn-ml oculto" data-ml href="#">Comprá en MercadoLibre</a>'
TEK = "Tek-Met"  # empresa hermana: va como texto, sin link, hasta que su sitio exista

def negocio():
    s = {"@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "@id": DOM + "/#negocio",
         "name": "Armaduras Roca", "url": DOM + "/",
         "description": "Corte y doblado de hierro a medida en San Justo, La Matanza: estribos, hierro doblado según planilla, columnas armadas, mallas especiales y andamios. Entregas en AMBA.",
         "logo": DOM + "/img/icono-512.png", "image": foto_url("foto:armadura-larga-taller-1"),
         "telephone": TEL, "email": EMAIL,
         "address": {"@type": "PostalAddress", "streetAddress": "Mendoza 4053", "addressLocality": "San Justo",
                     "addressRegion": "Buenos Aires", "postalCode": CP, "addressCountry": "AR"},
         "hasMap": MAPS,
         "areaServed": [{"@type": "City", "name": "Ciudad Autónoma de Buenos Aires"},
                        {"@type": "AdministrativeArea", "name": "Gran Buenos Aires"}],
         "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                                        "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                                        "opens": "08:00", "closes": "17:00"}],
         "parentOrganization": {"@type": "Organization", "name": "Roca Ingeniería", "url": "https://rocaingenieria.com.ar/"}}
    m = re.search(r"geo:\s*\{\s*lat\w*:\s*(-?[\d.]+),\s*lon\w*:\s*(-?[\d.]+)", datos)
    if m: s["geo"] = {"@type": "GeoCoordinates", "latitude": float(m.group(1)), "longitude": float(m.group(2))}
    return s

def migas(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": DOM + u} for i, (u, n) in enumerate(items)]}

def servicio(nombre, tipo, desc, url, img=None):
    s = {"@context": "https://schema.org", "@type": "Service", "name": nombre, "serviceType": tipo, "description": desc,
         "url": DOM + url, "provider": {"@id": DOM + "/#negocio"},
         "areaServed": [{"@type": "City", "name": "Ciudad Autónoma de Buenos Aires"}, {"@type": "AdministrativeArea", "name": "Gran Buenos Aires"}]}
    if img: s["image"] = foto_url(img)
    return s

def limpiar(s): return re.sub(r"<[^>]+>", "", s)

def faq_schema(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": limpiar(a)}} for q, a in items]}

def head(titulo, desc, ruta, schemas, og, noindex=False):
    sj = "\n".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schemas)
    robots = '<meta name="robots" content="noindex,follow">' if noindex else '<meta name="robots" content="index,follow,max-image-preview:large">'
    return f'''<!DOCTYPE html>
<html lang="es-AR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{desc}">
{robots}
<link rel="canonical" href="{DOM}{ruta}">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_AR">
<meta property="og:site_name" content="Armaduras Roca">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{DOM}{ruta}">
<meta property="og:image" content="{DOM}/img/og/{og}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0d141b">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/barlow-condensed-800.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/barlow-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/estilo.css">
{sj}
</head>
<body>
<a class="saltar" href="#principal">Saltar al contenido</a>
'''

def cabecera(ruta):
    links = "".join(f'<a href="{u}"{" aria-current=\"page\"" if u == ruta else ""}>{t}</a>' for u, t in NAV)
    return f'''<header class="cab">
<div class="cont">
<a class="marca" href="/" aria-label="Armaduras Roca, inicio"><img src="/img/logo-armaduras-roca-blanco-corto.svg" alt="Armaduras Roca" width="418" height="86"></a>
<a class="cab-tel" href="tel:{TEL}" data-c-tel aria-label="Llamar al {WA_VIS}">{ICO_TEL}</a>
<button class="menu-btn" aria-label="Abrir menú" aria-expanded="false" aria-controls="nav"><span></span></button>
<nav class="nav" id="nav" aria-label="Principal">{links}<a class="nav-tel" href="tel:{TEL}" data-c-tel>{WA_VIS}</a>{btn_wa("WhatsApp", M_PLANILLA)}</nav>
</div>
</header>
<main id="principal">
'''

TAMBIEN = [("/mallas-especiales/", "Mallas especiales"), ("/andamios/", "Andamios"),
           ("/peso-del-hierro/", "Peso del hierro por metro"), ("/planilla-de-doblado/", "Planilla de doblado modelo")]

def pie():
    prods = "".join(f'<a href="{u}">{n}</a>' for u, n, *_ in PRODUCTOS) + "".join(f'<a href="{u}">{n}</a>' for u, n in TAMBIEN[:2])
    return f'''</main>
<footer class="pie">
<div class="cont">
<div>
<img src="/img/logo-armaduras-roca-blanco.svg" alt="Armaduras Roca" width="418" height="86" loading="lazy">
<p>Corte y doblado de hierro a medida.<br><span data-c="direccion">{DIR}</span><br><span data-c="horario">{HORARIO}</span></p>
<p><a data-wa="{M_CONSULTA}" href="https://wa.me/{WA}">WhatsApp <span data-c="whatsapp_visible">{WA_VIS}</span></a><br><a data-c-mail href="mailto:{EMAIL}"><span data-c="email">{EMAIL}</span></a></p>
</div>
<nav aria-label="Productos">{prods}</nav>
<nav aria-label="Sitio"><a href="/#calculadora">Calculadora de estribos</a><a href="/peso-del-hierro/">Peso del hierro</a><a href="/planilla-de-doblado/">Planilla de doblado</a><a href="/#preguntas">Preguntas frecuentes</a><a href="/#contacto">Contacto</a></nav>
<p class="grupo">Empresas del grupo: <a href="https://rocaingenieria.com.ar/">Roca Ingeniería</a> · <a href="https://lineamagna.com.ar/">Línea Magna</a> · <span class="nw">{TEK}</span> (estructuras y proyectos grandes)<br>© <span id="anio">2026</span> Armaduras Roca</p>
</div>
</footer>
<a class="wa-flota" data-wa="{M_PLANILLA}" href="https://wa.me/{WA}" aria-label="Escribinos por WhatsApp">{ICO_WA}</a>
<script src="/js/datos.js"></script>
<script src="/js/main.js" defer></script>
</body>
</html>
'''

def hero(etq, h1, bajada, puntos, media, cap, chico=False, miga=None, botones=None, alt_contacto=True):
    pts = "".join(f"<li>{p}</li>" for p in puntos)
    mg = f'<p class="miga"><a href="/">Inicio</a> / {miga}</p>' if miga else ""
    if botones is None: botones = btn_wa("Mandar planilla o plano", M_PLANILLA)
    alt = (f'<p class="contacto-alt">o llamá al <a href="tel:{TEL}" data-c-tel class="nw">{WA_VIS}</a></p>'
           f'<p class="contacto-alt solo-desk">o mandá la planilla por mail a <a href="mailto:{EMAIL}" data-c-mail>{EMAIL}</a></p>') if alt_contacto else ""
    if media.startswith("foto:"):
        fig = f'<figure class="hero-foto">{foto(media[0:], cap[1], sizes="(min-width: 900px) 45vw, 92vw", lazy=False, prioridad=True)}<figcaption>{cap[0]}</figcaption></figure>'
    else:
        fig = f'<figure class="hero-foto dibujo-hero">{media}<figcaption>{cap[0]}</figcaption></figure>'
    return f'''<section class="hero{' chico' if chico else ''}">
<div class="cont">
<div>
{mg}<p class="etiqueta">{etq}</p>
<h1>{h1}</h1>
<p class="bajada">{bajada}</p>
<div class="btns">{botones}{BTN_ML}</div>
{alt}
<ul class="hero-puntos">{pts}</ul>
</div>
{fig}
</div>
</section>
<div class="franja" aria-hidden="true"></div>
'''

# Tarjetas de la home: solo las que tienen foto real
PRODUCTOS = [
    ("/corte-y-doblado-de-hierro/", "Corte y doblado", "foto:armaduras-pared", "Pieza de hierro armada a medida con las cotas marcadas",
     "Mandás la planilla o el plano y te entregamos cada posición cortada y doblada. Doblado hasta Ø16.", True),
    ("/estribos/", "Estribos a medida", "foto:armadura-viga-zanja-1", "Estribos de hierro en una viga armada dentro de la zanja de obra",
     "Cuadrados, rectangulares, aros, espirales y trabas, del 6 al 16, en la medida que necesites.", False),
    ("/armaduras/", "Columnas armadas", "foto:columnas-alma-llena-y-reticuladas", "Columnas de alma llena y columnas reticuladas en el taller",
     "Columnas armadas, reticuladas y de alma llena, y armaduras para vigas y bases según planilla.", False),
    ("/armadura-redonda/", "Armadura redonda", "foto:armadura-redonda-aros-taller", "Armaduras redondas con aros de hierro en el taller",
     "Aros y espirales para columnas redondas y pilotes, con sus barras, en la medida que necesites.", False),
]

def grilla(excluir=None):
    cards = ""
    for u, n, img, alt, txt, estrella in PRODUCTOS:
        if u == excluir: continue
        sello = '<span class="sello">Lo que más hacemos</span>' if estrella else ""
        cards += (f'<a class="prod{" estrella" if estrella else ""}" href="{u}">{foto(img, alt, sizes="(min-width: 1000px) 380px, (min-width: 640px) 46vw, 92vw")}'
                  f'<div>{sello}<h3>{n}</h3><p>{txt}</p><span class="ver">Ver más →</span></div></a>')
    tamb = "".join(f'<a href="{u}">{n}</a>' for u, n in TAMBIEN if u != excluir)
    return f'<div class="grilla">{cards}</div><p class="tambien"><span>También:</span>{tamb}</p>'

PASOS = f'''<ol class="pasos">
<li><strong>Mandanos la planilla o el plano</strong><span>Foto, PDF o Excel, por WhatsApp o mail. Si solo tenés el plano de estructura, la planilla la armamos nosotros.</span></li>
<li><strong>Te pasamos presupuesto con kilos y plazo</strong><span>Revisamos posiciones, diámetros y cantidades. Plazo y mínimo, a convenir según el pedido.</span></li>
<li><strong>Cortamos, doblamos y rotulamos</strong><span>Corte con sierra sin fin en cualquier diámetro, doblado a máquina hasta Ø16. Atado y rotulado por posición.</span></li>
<li><strong>Retirás o te lo enviamos</strong><span>Retiro en el taller de San Justo o envío a obra en AMBA (CABA y GBA). El envío se cobra aparte.</span></li>
</ol>'''

def como_pedir(h2="Cómo pedir corte y doblado de hierro"):
    return f'''<section class="sec oscura">
<div class="cont doblado">
<div><p class="etiqueta">Cómo pedir</p><h2>{h2}</h2>
<p>Sin formularios ni registro. Nos mandás lo que tenés y te pasamos presupuesto.</p>
<div class="btns">{btn_wa("Mandar planilla o plano", M_PLANILLA)}</div>
<p class="contacto-alt solo-desk">o por mail a <a href="mailto:{EMAIL}" data-c-mail>{EMAIL}</a></p></div>
{PASOS}
</div>
</section>'''

FORMAS_SVG = {
    "rect": '<svg viewBox="0 0 40 40"><rect x="5" y="10" width="30" height="20" rx="3" fill="none" stroke="currentColor" stroke-width="3"/></svg>',
    "cuad": '<svg viewBox="0 0 40 40"><rect x="8" y="8" width="24" height="24" rx="3" fill="none" stroke="currentColor" stroke-width="3"/></svg>',
    "aro": '<svg viewBox="0 0 40 40"><circle cx="20" cy="20" r="13" fill="none" stroke="currentColor" stroke-width="3"/></svg>',
    "espiral": '<svg viewBox="0 0 40 40"><path d="M8 6c24 0 24 7 0 7s-24 7 0 7 24 7 0 7-24 7 0 7" fill="none" stroke="currentColor" stroke-width="3" transform="translate(12 0)"/></svg>',
    "traba": '<svg viewBox="0 0 40 40"><path d="M10 14a5 5 0 0 0 0 10h22v-8" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg>',
}

def calculadora(forma_ini="rect", h2="Calculá tus estribos: largo de corte y kilos"):
    formas = "".join(
        f'<label><input type="radio" name="forma" value="{k}"{" checked" if k == forma_ini else ""}><span>{FORMAS_SVG[k]}{n}</span></label>'
        for k, n in [("rect", "Rectangular"), ("cuad", "Cuadrado"), ("aro", "Aro"), ("espiral", "Espiral"), ("traba", "Traba")])
    T = 'type="text" inputmode="decimal" autocomplete="off"'
    return f'''<div class="sec-tit">
<p class="etiqueta">Calculadora</p>
<h2>{h2}</h2>
<p>Elegí forma, hierro y medidas. Te da el largo de corte y los kilos. Sumá varias medidas y mandá el pedido por WhatsApp para que te pasemos presupuesto.</p>
</div>
<div class="calc" id="calc">
<form class="calc-form" autocomplete="off" novalidate>
<fieldset><legend>Forma</legend><div class="opc formas">{formas}</div></fieldset>
<fieldset><legend>Hierro (diámetro en mm)</legend><div class="opc diams"></div></fieldset>
<fieldset><legend>¿Qué medida tenés?</legend><div class="opc dos">
<label><input type="radio" name="modo" value="est" checked><span>Medida del ESTRIBO</span></label>
<label><input type="radio" name="modo" value="col"><span>Medida de la columna o viga</span></label></div>
<span class="ayuda">El estribo es más chico que la columna: se descuenta el recubrimiento de los dos lados.</span></fieldset>
<div class="campos">
<label class="ancho"><span class="lbl lbl-a">Lado A del estribo (cm)</span><input {T} name="a" value="15"></label>
<label class="solo-b ancho"><span class="lbl lbl-b">Lado B del estribo (cm)</span><input {T} name="b" value="20"></label>
<label class="solo-col ancho"><span class="lbl">Recubrimiento (cm) · editable</span><input {T} name="rec" value=""><span class="ayuda">Usá el de tu plano. Viene cargado en 2 cm.</span></label>
<label class="solo-espiral"><span class="lbl">Paso (cm)</span><input {T} name="paso" value="10"></label>
<label class="solo-espiral"><span class="lbl">Largo de la armadura (cm)</span><input {T} name="alto" value="300"></label>
<label class="solo-espiral ancho check"><input type="checkbox" name="anclaje" checked> Sumar 1,5 vueltas de anclaje en cada punta</label>
<label class="ancho no-espiral"><span class="lbl">Ganchos</span><select name="gancho"></select></label>
</div>
<fieldset class="no-espiral"><legend>Cantidad</legend><div class="opc dos">
<label><input type="radio" name="qmodo" value="cant" checked><span>Sé cuántos son</span></label>
<label><input type="radio" name="qmodo" value="elem"><span>Calcular por columna o viga</span></label></div></fieldset>
<div class="campos">
<label class="solo-cant ancho"><span class="lbl lbl-cant">Cantidad (unidades)</span><input type="text" inputmode="numeric" name="cant" value="200"></label>
<label class="solo-elem"><span class="lbl">Largo del elemento (cm)</span><input {T} name="largo" value="300"></label>
<label class="solo-elem"><span class="lbl">Separación (cm)</span><input {T} name="sep" value="15"></label>
<label class="solo-elem ancho"><span class="lbl">Cantidad de columnas o vigas iguales</span><input type="text" inputmode="numeric" name="elem" value="1"></label>
<label class="ancho"><span class="lbl">Zona de entrega u obra (opcional)</span><input type="text" name="zona" placeholder="Ej.: San Justo, Morón, CABA"></label>
</div>
</form>
<div class="calc-res" aria-live="polite">
<div class="dibujo"><svg viewBox="0 0 260 170" role="img" aria-label="Esquema de la pieza"></svg></div>
<div class="cifras">
<div class="cifra grande"><small>Largo de corte por pieza</small><b data-r="largo">—</b></div>
<div class="cifra"><small>Metros totales</small><b data-r="metros">—</b></div>
<div class="cifra"><small>Peso total</small><b data-r="kg">—</b></div>
</div>
<p class="res-extra" data-r="estribo"></p>
<p class="res-extra" data-r="cant"></p>
<p class="aviso">Cálculo orientativo: desarrollo sobre el eje del hierro con dobleces de mandril 4d y ganchos de 6d (mín. 7,5 cm). El largo y los kilos finales te los confirmamos con el presupuesto. <a class="txt-link" href="/planilla-de-doblado/#formula">Cómo se calcula</a></p>
<button type="button" class="btn btn-sec btn-borde" data-accion="agregar">+ Agregar al pedido</button>
<p class="calc-aviso" role="status"></p>
<div class="pedido oculto"><h3>Tu pedido</h3><ol></ol><p class="total"></p></div>
<button type="button" class="btn btn-wa" data-accion="enviar">{ICO_WA}Pedir presupuesto por WhatsApp</button>
<button type="button" class="btn btn-sec btn-borde" data-accion="copiar">Copiar pedido (para mail)</button>
</div>
</div>
<div class="calc-mini" aria-hidden="true"></div>'''

# ---------------------------------------------------------------- FAQ
F_ENVIOS = ("¿Hacen envíos? ¿A qué zona?", f"Sí, a toda el AMBA (CABA y GBA). El envío se cobra según el pedido. También podés retirar en el taller: Mendoza 4053, San Justo (La Matanza), {HORARIO.lower()}.")
F_PLAZO = ("¿Cuánto tarda la entrega? ¿Hay pedido mínimo?", "El plazo y el mínimo se arreglan según el pedido: dependen de los kilos y de las formas. Mandá la planilla y te pasamos presupuesto con plazo.")
F_SINPLANILLA = ("¿No tenés planilla de doblado?", "Mandá el plano de estructura y la planilla la armamos nosotros. Si es algo chico, alcanza con la medida, el hierro y la cantidad: «200 estribos del 6 de 15×20».")
F_MEDIDAS = ("¿Hacen medidas especiales?", "Sí. Estribos, columnas, mallas y armaduras en la medida que necesites. Doblamos hasta Ø16 con la máquina que tenemos; para más grueso, consultanos.")
F_HIERRO = ("¿Qué hierro usan?", "Hierro aletado ADN 420 y hierro liso.")
F_MATERIAL = ("¿Ponen ustedes el hierro o puedo llevar el mío?", "Las dos cosas: ponemos el hierro, o cortamos y doblamos el que traés vos (a fasón).")
F_ENTREGA = ("¿Cómo se entrega el hierro doblado?", "Atado y rotulado por posición, para que en la obra se arme sin medir de nuevo.")
F_BARRAS = ("¿Venden barras enteras?", "No vendemos barras enteras: trabajamos hierro cortado y doblado.")
F_DIAMETROS = ("¿Qué diámetros cortan y doblan?", "Cortamos cualquier diámetro, con sierra sin fin. Doblamos hasta Ø16; si necesitás doblar más grueso, consultanos.")
F_KILOS = ("¿Los kilos de la calculadora son exactos?", "Son una estimación. La calculadora usa dobleces de mandril 4d y ganchos de 6d; el largo final depende del doblado. Los kilos definitivos van en el presupuesto.")
F_COMOPLANILLA = ("¿Cómo les paso la planilla?", f"Por WhatsApp o por mail a {EMAIL}: foto, PDF o Excel. Que se lea cada posición con diámetro, forma con medidas y cantidad. Tenés una <a href=\"/planilla-de-doblado/\">planilla modelo</a> para bajar.")
F_GRANDES = ("¿Hacen la estructura completa o proyectos grandes?", f"No. Los proyectos de ingeniería completos y las estructuras grandes los hace {TEK}, empresa hermana. Nosotros preparamos el hierro doblado, los estribos y las columnas.")

def faq_html(items):
    return '<div class="faq">' + "".join(f"<details><summary>{q}</summary><div><p>{a}</p></div></details>" for q, a in items) + "</div>"

def contacto():
    return f'''<section class="sec oscura" id="contacto">
<div class="cont">
<div class="sec-tit"><p class="etiqueta">Contacto</p><h2>Pedí presupuesto de hierro doblado</h2>
<p>Mandá la planilla o el plano por WhatsApp o mail. Horario: <span data-c="horario">{HORARIO}</span>.</p></div>
<div class="contacto">
<a class="wa" data-wa="{M_PLANILLA}" href="https://wa.me/{WA}"><small>WhatsApp</small><b data-c="whatsapp_visible">{WA_VIS}</b></a>
<a href="tel:{TEL}" data-c-tel><small>Teléfono</small><b>{WA_VIS}</b></a>
<a href="mailto:{EMAIL}" data-c-mail><small>Mail</small><b data-c="email">{EMAIL}</b></a>
<a href="{MAPS}" target="_blank" rel="noopener"><small>Taller · retiro</small><b data-c="direccion">{DIR}</b></a>
</div>
<p class="contacto-alt">Entregas en {ZONA}, con costo de envío.</p>
</div>
</section>'''

TEK_CAJA = f'<div class="caja tek"><strong>¿Proyecto completo o estructura grande?</strong><br>Eso lo hace <span class="nw">{TEK}</span>, empresa hermana: ingeniería, fabricación bajo plano y estructuras de gran escala.</div>'

def galeria(items, h2="Trabajos reales del taller"):
    figs = "".join(f'<figure class="gal{" grande" if i == 0 else ""}">{foto(img, alt, sizes="(min-width: 900px) 50vw, 92vw" if i == 0 else "(min-width: 900px) 25vw, 46vw")}<figcaption>{cap}</figcaption></figure>'
                   for i, (img, alt, cap) in enumerate(items))
    return f'''<div class="sec-tit"><p class="etiqueta">Trabajos reales</p><h2>{h2}</h2>
<p>Armaduras y estribos que salieron del taller de San Justo, en el taller y ya colocados en obra.</p></div>
<div class="galeria">{figs}</div>'''

# ---------------------------------------------------------------- escritura
def escribir(ruta, html):
    cab, cuerpo = html.split("<body>", 1)
    cuerpo = re.sub(r">([^<]*)<", lambda m: ">" + m.group(1).replace("Tek-Met", '<span class="nw">Tek-Met</span>').replace('<span class="nw"><span class="nw">', '<span class="nw">') + "<", cuerpo)
    html = cab + "<body>" + cuerpo
    p = RAIZ / "404.html" if ruta == "/404.html" else (RAIZ / ruta.strip("/") / "index.html" if ruta != "/" else RAIZ / "index.html")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(html, encoding="utf-8")

SITEMAP = []
OGS = []   # (archivo, foto o None, título corto) para _build/og.py
def pagina(ruta, titulo, desc, schemas, cuerpo, og, og_foto=None, og_txt="", noindex=False):
    escribir(ruta, head(titulo, desc, ruta, schemas, og, noindex) + cabecera(ruta) + cuerpo + pie())
    if not noindex: SITEMAP.append(ruta)
    OGS.append((og, og_foto, og_txt))

# ================================================================ HOME
t = "Hierro doblado y estribos a medida en La Matanza | Armaduras Roca"
d = "Hierro cortado y doblado a medida en San Justo, La Matanza. Estribos del 6 al 16, columnas armadas y mallas. ¿No tenés planilla? La armamos. Entregas en AMBA."
FAQ_HOME = [F_ENVIOS, F_PLAZO, F_SINPLANILLA, F_MATERIAL, F_ENTREGA, F_MEDIDAS, F_HIERRO, F_GRANDES]
cuerpo = hero("Hierro doblado · San Justo, La Matanza",
    "Hierro cortado y doblado <span>a medida</span>",
    "Taller en San Justo. Estribos, barras dobladas según planilla y columnas armadas, listas para el encofrado. Entregas en AMBA (CABA y GBA).",
    ["¿No tenés planilla? Mandá el plano y la armamos nosotros", "Doblado hasta Ø16, corte en cualquier diámetro", "Calculá largo y kilos antes de pedir"],
    "foto:armadura-larga-taller-1", ("Taller San Justo", "Armaduras largas de hierro para vigas y columnas, armadas en el taller de Armaduras Roca"),
    botones=btn_wa("Mandar planilla o plano", M_PLANILLA) + btn_wa("Pedir estribos", M_ESTRIBOS, "btn btn-borde"))
cuerpo += f'''<section class="sec" id="productos">
<div class="cont">
<div class="sec-tit"><p class="etiqueta">Qué hacemos</p><h2>Hierro elaborado para obra</h2>
<p>Todo el hierro de tu obra, cortado y doblado en el taller, en la medida que necesites.</p></div>
{grilla()}
</div>
</section>
{como_pedir()}
<section class="sec blanca" id="calculadora">
<div class="cont">{calculadora()}</div>
</section>
<section class="sec" id="preguntas">
<div class="cont">
<div class="sec-tit"><p class="etiqueta">Preguntas frecuentes</p><h2>Preguntas sobre hierro doblado y entregas</h2></div>
{faq_html(FAQ_HOME)}
</div>
</section>
{contacto()}'''
pagina("/", t, d, [negocio(), faq_schema(FAQ_HOME)], cuerpo, "home", "foto:armadura-larga-taller-1", "Hierro cortado y doblado a medida")

# ================================================================ CORTE Y DOBLADO
t = "Corte y doblado de hierro según planilla – San Justo, GBA | Armaduras Roca"
d = "Corte de hierro en cualquier diámetro y doblado hasta Ø16 según tu planilla. ¿Solo tenés el plano? Armamos la planilla. ADN 420 y liso. Entregas en AMBA."
FAQ_CD = [F_SINPLANILLA, F_MATERIAL, F_ENTREGA, F_DIAMETROS, F_COMOPLANILLA, F_KILOS, F_ENVIOS, F_PLAZO, F_BARRAS]
cuerpo = hero("Hierro doblado a medida", "Corte y doblado de hierro según planilla",
    "Mandás la planilla de doblado o el plano y te entregamos cada posición cortada y doblada: estribos, barras con ganchos y patas, aros y armaduras para hormigón.",
    ["¿Solo tenés el plano? Armamos la planilla nosotros", "Corte en cualquier diámetro y doblado hasta Ø16", "Atado y rotulado por posición", "Con nuestro hierro o con el tuyo (a fasón)"],
    "foto:armaduras-pared", ("Pieza a medida", "Pieza de hierro armada a medida con las cotas marcadas"),
    chico=True, miga="Corte y doblado de hierro")
cuerpo += f'''<section class="sec blanca">
<div class="cont ficha">
<div>
<h2>Qué cortamos y doblamos</h2>
<ul class="lista">
<li><a class="txt-link" href="/estribos/">Estribos</a> cuadrados, rectangulares, aros, espirales y trabas.</li>
<li>Barras con patas y ganchos para vigas, columnas, bases y losas.</li>
<li>Piezas con varios dobleces según plano.</li>
<li>Corte de barras en cualquier diámetro, con sierra sin fin.</li>
<li>Doblado hasta Ø16 con la máquina actual; más grueso, consultanos.</li>
</ul>
<p>Trabajamos con hierro aletado ADN 420 y con hierro liso. <strong>Ponemos el hierro o trabajamos el que traés vos (a fasón).</strong></p>
<div class="btns">{btn_wa("Mandar planilla o plano", M_PLANILLA)}{BTN_ML}</div>
</div>
<div>
<h2>¿Tenés la planilla de doblado?</h2>
<p>Si el calculista o el director de obra ya te la pasó, mandala como está. Tiene que figurar, por cada posición:</p>
<div class="tabla-wrap"><table class="tabla">
<thead><tr><th>Dato</th><th>Ejemplo</th></tr></thead>
<tbody>
<tr><td>Posición</td><td>P1, P2… o el nombre del elemento</td></tr>
<tr><td>Diámetro</td><td>hierro del 6, del 8, del 10…</td></tr>
<tr><td>Forma y medidas</td><td>Dibujo con cada tramo en cm</td></tr>
<tr><td>Cantidad</td><td>Unidades por posición</td></tr>
</tbody></table></div>
<p><strong>¿No la tenés?</strong> Mandá el plano de estructura y la planilla la armamos nosotros. Para la próxima, tenés una <a class="txt-link" href="/planilla-de-doblado/">planilla de doblado modelo</a> en Excel.</p>
</div>
</div>
</section>
{como_pedir("Cómo pedir: de la planilla al hierro doblado")}
<section class="sec">
<div class="cont ficha">
<div><h2>Por qué pedir el hierro doblado</h2>
<ul class="lista">
<li>Sin banco de doblado ni horas de doblado en la obra.</li>
<li>Menos recortes de barra en la obra.</li>
<li>Llega atado y rotulado por posición: se arma sin medir de nuevo.</li>
</ul>
{TEK_CAJA}</div>
<div><figure>{foto("foto:armadura-viga-zanja-4", "Viga armada con estribos de hierro doblado, colocada en la zanja de obra")}</figure><figure style="margin-top:14px">{foto("foto:hierro-doblado-cajon", "Cajón de madera lleno de barras de hierro aletado con dobleces y ganchos")}<figcaption>Barras dobladas listas para entrega.</figcaption></figure></div>
</div>
</section>
<section class="sec blanca" id="calculadora">
<div class="cont">{calculadora()}</div>
</section>
<section class="sec">
<div class="cont">
<div class="sec-tit"><h2>Preguntas sobre corte y doblado de hierro</h2></div>
{faq_html(FAQ_CD)}
</div>
</section>
{contacto()}'''
pagina("/corte-y-doblado-de-hierro/", t, d,
       [negocio(), migas([("/", "Inicio"), ("/corte-y-doblado-de-hierro/", "Corte y doblado de hierro")]),
        servicio("Corte y doblado de hierro según planilla", "Corte y doblado de hierro para hormigón armado", d, "/corte-y-doblado-de-hierro/", "foto:armaduras-pared"),
        faq_schema(FAQ_CD)], cuerpo, "corte", "foto:armaduras-pared", "Corte y doblado de hierro según planilla")

# ================================================================ FICHAS
def ficha(ruta, titulo, desc, etq, h1, bajada, puntos, media, cap, nombre, bloques, msj, tipo_servicio,
          con_calc=None, gal=None, faq=None, og_txt="", extra=""):
    cuerpo = hero(etq, h1, bajada, puntos, media, cap, chico=True, miga=nombre,
                  botones=btn_wa("Pedir presupuesto por WhatsApp", msj))
    cuerpo += f'<section class="sec blanca"><div class="cont ficha">{bloques}</div></section>' + extra
    if gal: cuerpo += f'<section class="sec oscura"><div class="cont">{galeria(gal)}</div></section>'
    if con_calc: cuerpo += f'<section class="sec" id="calculadora"><div class="cont">{calculadora(con_calc[0], con_calc[1])}</div></section>'
    if faq: cuerpo += f'<section class="sec blanca"><div class="cont"><div class="sec-tit"><h2>Preguntas frecuentes</h2></div>{faq_html(faq)}</div></section>'
    cuerpo += f'''<section class="sec"><div class="cont"><div class="sec-tit"><p class="etiqueta">También hacemos</p><h2>Más hierro elaborado para obra</h2></div>{grilla(ruta)}</div></section>'''
    cuerpo += contacto()
    img = media if media.startswith("foto:") else None
    sch = [negocio(), migas([("/", "Inicio"), (ruta, nombre)]), servicio(nombre, tipo_servicio, desc, ruta, img)]
    if faq: sch.append(faq_schema(faq))
    pagina(ruta, titulo, desc, sch, cuerpo, ruta.strip("/"), img, og_txt or nombre)

ficha("/estribos/",
    "Estribos a medida del 6 al 16 – La Matanza | Armaduras Roca",
    "Estribos de hierro a medida, del 6 al 16: cuadrados, rectangulares, aros, espirales y trabas. Calculá largo y kilos y pedí presupuesto. Entregas en AMBA.",
    "Estribos de hierro", "Estribos a medida",
    "Cuadrados, rectangulares, aros, espirales y trabas, del 6 al 16, en la medida que necesites.",
    ["Del 6 al 16, en la medida que necesites", "Con ganchos a 135°, a 90° o soldados", "Calculadora de largo y kilos"],
    "foto:armadura-viga-zanja-1", ("Estribos", "Estribos de hierro en una viga armada dentro de la zanja de obra"), "Estribos",
    f'''<div><h2>Estribos para columnas, vigas y encadenados</h2>
<p>Hacemos estribos en la medida que necesites, para columnas, vigas, encadenados y bases.</p>
<ul class="lista">
<li>Cuadrados y rectangulares, del 6 al 16.</li>
<li>Aros y espirales (zunchos) para columnas redondas y pilotes: ver <a class="txt-link" href="/armadura-redonda/">armadura redonda</a>.</li>
<li>Trabas con gancho a 135° y a 90°.</li>
<li>Con la forma y los ganchos que diga tu <a class="txt-link" href="/planilla-de-doblado/">planilla de doblado</a>.</li>
</ul>
<p class="caja"><strong>Ojo con la medida:</strong> el estribo es más chico que la columna. Para una columna de 20×20 con 2 cm de recubrimiento, el estribo es de 16×16. La calculadora hace la cuenta si cargás la medida de la columna.</p>
<div class="btns">{btn_wa("Pedir estribos", M_ESTRIBOS)}{BTN_ML}</div></div>
<figure class="dibujo-ficha">{DIB_ESTRIBOS}</figure>''',
    "Hola Armaduras Roca, consulto por estribos: ", "Fabricación de estribos de hierro a medida",
    con_calc=("rect", "Calculá tus estribos: largo de corte y kilos"), faq=[F_SINPLANILLA, F_KILOS, F_ENVIOS],
    og_txt="Estribos a medida del 6 al 16")

ficha("/armaduras/",
    "Columnas armadas, reticuladas y de alma llena – La Matanza | Armaduras Roca",
    "Columnas armadas de hierro, columnas reticuladas y de alma llena, y armaduras para vigas y bases según planilla, a medida. San Justo, entregas en AMBA.",
    "Armaduras para hormigón armado", "Columnas armadas y armaduras",
    "Columnas armadas, reticuladas y de alma llena, y armaduras para vigas y bases según tu planilla, en la medida que necesites.",
    ["Columnas armadas listas para el encofrado", "Columnas reticuladas y de alma llena", "Vigas y bases según planilla"],
    "foto:armadura-larga-taller-2", ("Columnas armadas", "Armaduras de hierro para columnas y vigas terminadas en el taller"), "Columnas armadas",
    f'''<div><h2>Columnas armadas a medida</h2>
<p>Columnas de hierro con sus estribos, armadas en el taller y listas para colocar, en la medida que necesites.</p>
<h2>Armaduras para vigas y bases</h2>
<ul class="lista">
<li>Armaduras para vigas, columnas, losas y bases, según planilla.</li>
<li><a class="txt-link" href="/estribos/">Estribos</a> y barras a medida para completar la armadura en obra.</li>
</ul>
<div class="btns">{btn_wa("Consultar columnas", "Hola Armaduras Roca, consulto por columnas armadas: ")}{BTN_ML}</div></div>
<figure>{foto("foto:armadura-taller-3", "Armadura de hierro en armado sobre la mesa del taller")}</figure>''',
    "Hola Armaduras Roca, consulto por columnas armadas: ", "Fabricación de columnas armadas y armaduras para hormigón",
    gal=[("foto:soldando-viga-reticulada", "Soldador con máscara trabajando sobre una viga reticulada en el taller", "Soldando una viga reticulada"),
         ("foto:soldando-columna-reticulada", "Soldador con máscara armando una columna reticulada en el taller", "Columna reticulada"),
         ("foto:armadura-larga-taller-1", "Armaduras largas de hierro para vigas y columnas en el taller", "Armaduras largas")],
    extra=f'''<section class="sec" id="reticuladas"><div class="cont">
<div class="sec-tit"><h2>Columnas reticuladas de hierro</h2>
<p>Columnas reticuladas de hierro aletado, soldadas en el taller, en la medida que necesites. Pasanos el plano o las medidas.</p></div>
<div class="galeria tres">{"".join(f'<figure class="gal">{foto(i, a, sizes="(min-width: 900px) 30vw, 46vw")}</figure>' for i, a in [("foto:columnas-reticuladas-taller-1", "Columnas reticuladas de hierro aletado apiladas en el taller"), ("foto:columnas-reticuladas-taller-2", "Columnas reticuladas de hierro terminadas, vistas de costado"), ("foto:columnas-reticuladas-taller-3", "Lote de columnas reticuladas de hierro aletado en el taller")])}</div>
</div></section>
<section class="sec blanca" id="alma-llena"><div class="cont ficha">
<div><h2>Columnas de alma llena</h2>
<p>Columnas de alma llena, de perfil armado de chapa, junto con las reticuladas para la misma obra.</p>
{TEK_CAJA}
<div class="btns">{btn_wa("Consultar columnas reticuladas o de alma llena", "Hola Armaduras Roca, consulto por columnas reticuladas / de alma llena: ")}</div></div>
<figure>{foto("foto:columnas-alma-llena-y-reticuladas", "Columnas de alma llena de chapa armada junto a columnas reticuladas en el taller")}</figure>
</div></section>''',
    og_txt="Columnas armadas a medida")

ficha("/mallas-especiales/",
    "Mallas especiales de hierro a medida – La Matanza | Armaduras Roca",
    "Mallas de hierro cortadas al paño y dobladas según plano, en la medida que necesites. Hierro ADN 420 y liso. Taller en San Justo, entregas en AMBA.",
    "Mallas de hierro", "Mallas especiales",
    "Mallas cortadas al paño y dobladas según plano, en la medida que necesites.",
    ["Cortadas a la medida del paño", "Dobladas según plano", "Hierro ADN 420 y liso"],
    "foto:ilustrativa-mallas", ("Imagen ilustrativa", "Imagen ilustrativa de mallas de hierro dobladas apoyadas contra la pared de un taller"), "Mallas especiales",
    f'''<div><h2>Mallas de hierro a medida</h2>
<ul class="lista">
<li>Mallas cortadas al paño.</li>
<li>Mallas con dobleces y formas especiales, según plano.</li>
<li>En la medida que necesites.</li>
</ul>
<p>Mandá el plano o el dibujo con medidas y te pasamos presupuesto.</p>
<div class="btns">{btn_wa("Consultar mallas", "Hola Armaduras Roca, consulto por mallas especiales: ")}{BTN_ML}</div></div>
<div>{TEK_CAJA}<p class="nota">¿Necesitás también estribos o columnas? Sumalos al mismo pedido: <a class="txt-link" href="/estribos/">estribos</a> · <a class="txt-link" href="/armaduras/">columnas armadas</a>.</p></div>''',
    "Hola Armaduras Roca, consulto por mallas especiales: ", "Fabricación de mallas de hierro a medida")

ficha("/armadura-redonda/",
    "Armadura redonda: aros y espirales a medida – La Matanza | Armaduras Roca",
    "Armadura redonda para columnas redondas y pilotes: aros y espirales de hierro a medida, del 6 al 16. Calculá largo y kilos y pedí presupuesto. Entregas en AMBA.",
    "Armaduras circulares", "Armadura redonda",
    "Aros y espirales para columnas redondas y pilotes, con sus barras, en la medida que necesites.",
    ["Aros cerrados o espiral continua", "Del 6 al 16", "Calculadora de aros y espirales"],
    "foto:armadura-redonda-aros-taller", ("Armadura redonda", "Armaduras redondas con aros de hierro en el taller"), "Armadura redonda",
    f'''<div><h2>Aros y espirales para pilotes y columnas redondas</h2>
<ul class="lista">
<li>Aros cerrados con ganchos o soldados.</li>
<li>Espiral continua, por paso y largo de la armadura.</li>
<li>Armadura completa con sus barras longitudinales, según planilla.</li>
</ul>
<p>En la calculadora elegí «Aro» o «Espiral». Para la espiral se carga el diámetro, el paso y el largo de la armadura.</p>
<div class="btns">{btn_wa("Consultar armadura redonda", "Hola Armaduras Roca, consulto por armadura redonda: ")}{BTN_ML}</div></div>
<div><figure>{foto("foto:pilotes-en-pozo", "Tres armaduras redondas con aros y barras, colocadas en perforaciones de una zanja de obra")}<figcaption>Armaduras redondas colocadas en obra.</figcaption></figure>{TEK_CAJA}</div>''',
    "Hola Armaduras Roca, consulto por armadura redonda: ", "Fabricación de armadura redonda, aros y espirales",
    con_calc=("aro", "Calculá aros y espirales: largo y kilos"))

ficha("/andamios/",
    "Andamios para obra, fabricación propia – La Matanza | Armaduras Roca",
    "Fabricamos andamios para obra con matriz propia, para la venta. Alquiler, a consultar. Taller en San Justo, La Matanza. Entregas en AMBA.",
    "Andamios", "Andamios para obra",
    "Fabricamos andamios con matriz propia, para la venta. Alquiler: consultanos.",
    ["Fabricación propia, con matriz", "Venta; alquiler a consultar", "Retiro en San Justo o envío en AMBA"],
    "foto:ilustrativa-andamios", ("Imagen ilustrativa", "Imagen ilustrativa de un andamio de obra armado frente a una casa en construcción"), "Andamios",
    f'''<div><h2>Andamios de fabricación propia</h2>
<p>Los andamios los fabricamos en el taller, con matriz propia, para la venta. Si buscás alquiler, consultanos.</p>
<p>Escribinos con la cantidad y el uso que le vas a dar, y te pasamos presupuesto.</p>
<div class="btns">{btn_wa("Consultar andamios", "Hola Armaduras Roca, consulto por andamios: ")}{BTN_ML}</div></div>
<div><p class="nota">¿Necesitás también hierro doblado para la obra? <a class="txt-link" href="/corte-y-doblado-de-hierro/">Corte y doblado</a> · <a class="txt-link" href="/estribos/">estribos</a>.</p></div>''',
    "Hola Armaduras Roca, consulto por andamios: ", "Fabricación y venta de andamios para obra")

# ================================================================ PESO DEL HIERRO
filas = "".join(f'<tr><td>Ø {dd} mm (hierro del {dd})</td><td class="n">{str(kg).replace(".", ",")}</td><td class="n">{f"{kg*12:.2f}".replace(".", ",")}</td><td class="n">{f"{1000/(kg*12):.0f}"}</td></tr>' for dd, kg in HIERROS)
t = "Peso del hierro por metro y por barra de 12 m | Armaduras Roca"
d = "Tabla de peso del hierro aletado y liso: kg por metro y por barra de 12 m para hierro del 6, 8, 10, 12 y 16, y la fórmula para cualquier diámetro."
cuerpo = hero("Tabla de pesos", "Peso del hierro por metro y por barra",
    "Cuánto pesa el hierro del 6, del 8, del 10, del 12 y del 16: por metro y por barra de 12 m.",
    ["Kilos por metro y por barra de 12 m", "Fórmula para cualquier diámetro", "Sirve para ADN 420 y liso"],
    DIB_PESO, ("Peso del hierro",), chico=True, miga="Peso del hierro",
    botones=btn_wa("Pedir presupuesto", M_PLANILLA), alt_contacto=False)
cuerpo += f'''<section class="sec blanca"><div class="cont ficha">
<div>
<h2>Tabla de peso del hierro</h2>
<div class="tabla-wrap"><table class="tabla">
<thead><tr><th>Diámetro</th><th>kg por metro</th><th>kg por barra de 12 m</th><th>Barras de 12 m por tonelada (aprox.)</th></tr></thead>
<tbody>{filas}</tbody></table></div>
<p class="nota">Pesos nominales. El hierro aletado (ADN 420) y el liso del mismo diámetro pesan lo mismo por metro. El peso real de una partida varía dentro de la tolerancia de fabricación.</p>
</div>
<div>
<h2>Fórmula para cualquier diámetro</h2>
<p class="caja"><strong>kg por metro = d² ÷ 162</strong> &nbsp;(d en mm)<br>Sale de la densidad del acero, 7.850 kg/m³: 0,00617 × d².</p>
<p>Ejemplo: hierro del 8 → 8 × 8 = 64 → 64 ÷ 162 = 0,395 kg/m → una barra de 12 m pesa 4,74 kg.</p>
<p>Para estribos y piezas dobladas, el peso depende del largo de corte. Usá la <a class="txt-link" href="/#calculadora">calculadora de estribos</a>, que te da largo y kilos.</p>
<div class="btns">{btn_wa("Pedir presupuesto de hierro doblado", M_PLANILLA)}</div>
</div>
</div></section>
{como_pedir()}
{contacto()}'''
pagina("/peso-del-hierro/", t, d, [negocio(), migas([("/", "Inicio"), ("/peso-del-hierro/", "Peso del hierro")])], cuerpo, "peso-del-hierro", None, "Peso del hierro por metro y por barra")

# ================================================================ PLANILLA DE DOBLADO
def largo_estribo(A, B, d, ang=(135, 135)):
    R = 2.5 * d; G = max(6 * d, 75); a, b = A * 10 - d, B * 10 - d
    return math.ceil((2 * a + 2 * b - 8 * R + 1.5 * math.pi * R + sum(x * math.pi / 180 * R + G for x in ang)) / 10)
ej = [("P1", "Columnas C1 a C8", "Estribo 16×16, ganchos 135°", 6, largo_estribo(16, 16, 6), 21, 8),
      ("P2", "Columnas C1 a C8", "Barra recta 350", 12, 350, 4, 8),
      ("P3", "Vigas V1 y V2", "Estribo 15×35, ganchos 135°", 6, largo_estribo(15, 35, 6), 26, 2),
      ("P4", "Vigas V1 y V2", "Barra con dos patas: 25 + 480 + 25", 10, None, 4, 2)]
kgm = dict(HIERROS)
filas = ""
for pos, elem, forma, dd, L, porE, nE in ej:
    tot = porE * nE
    kg = f'{L/100*tot*kgm[dd]:.1f}'.replace(".", ",") if L else "—"
    filas += f'<tr><td>{pos}</td><td>{elem}</td><td>{forma}</td><td class="n">{dd}</td><td class="n">{L if L else "lo calcula el taller"}</td><td class="n">{porE}</td><td class="n">{nE}</td><td class="n">{tot}</td><td class="n">{kg}</td></tr>'
t = "Planilla de doblado de hierro: modelo para descargar | Armaduras Roca"
d = "Planilla de doblado de hierro modelo en Excel: qué columnas lleva, cómo se completa y cómo se calcula el largo de un estribo. ¿No tenés planilla? La armamos."
cuerpo = hero("Planilla de doblado", "Planilla de doblado de hierro: modelo",
    "Qué tiene que tener la planilla de doblado, un modelo para bajar en Excel y cómo calculamos el largo de corte.",
    ["Modelo en Excel y CSV", "Ejemplo completo", "¿No tenés planilla? Mandá el plano y la armamos"],
    DIB_PLANILLA, ("Planilla de doblado",), chico=True, miga="Planilla de doblado")
cuerpo += f'''<section class="sec blanca"><div class="cont">
<div class="sec-tit"><h2>Planilla de doblado modelo</h2>
<p>Una fila por posición. Con estos datos te pasamos presupuesto sin idas y vueltas.</p></div>
<div class="tabla-wrap"><table class="tabla">
<thead><tr><th>Posición</th><th>Elemento</th><th>Forma y medidas (cm)</th><th>Ø (mm)</th><th>Largo de corte (cm)</th><th>Cant. por elemento</th><th>Elementos</th><th>Cant. total</th><th>kg</th></tr></thead>
<tbody>{filas}</tbody></table></div>
<p class="nota">Ejemplo ilustrativo. Cantidad por elemento de los estribos: largo ÷ separación + 1 (columnas de 300 cm con estribos cada 15 cm = 21; vigas de 500 cm cada 20 cm = 26).</p>
<div class="btns"><a class="btn btn-nar" href="/descargas/planilla-de-doblado-modelo.xlsx" download>Bajar planilla modelo (Excel)</a><a class="btn btn-borde" href="/descargas/planilla-de-doblado-modelo.csv" download>Bajar en CSV</a></div>
</div></section>
<section class="sec"><div class="cont ficha">
<div>
<h2>Cómo completar la planilla</h2>
<ul class="lista">
<li><strong>Posición:</strong> un código por cada pieza distinta (P1, P2…).</li>
<li><strong>Forma y medidas:</strong> el dibujo con cada tramo en cm. En estribos, la medida exterior del estribo, no la de la columna.</li>
<li><strong>Diámetro:</strong> en mm (hierro del 6, del 8…).</li>
<li><strong>Cantidad:</strong> por elemento y cuántos elementos iguales hay.</li>
<li><strong>Largo de corte:</strong> si no lo sabés, dejalo vacío: lo calculamos nosotros.</li>
</ul>
<p class="caja"><strong>¿No tenés planilla?</strong> Mandá el plano de estructura y la planilla la armamos nosotros.</p>
<div class="btns">{btn_wa("Mandar planilla o plano", M_PLANILLA)}</div>
</div>
<div id="formula">
<h2>Cómo calculamos el largo de un estribo</h2>
<p>Medidas exteriores del estribo A × B, hierro de diámetro d. Medidas sobre el eje: a = A − d, b = B − d.</p>
<p>Radio del doblez sobre el eje R = 2,5·d (mandril de 4d). Tramo recto de cada gancho G = 6·d, mínimo 7,5 cm.</p>
<p class="caja"><strong>Estribo con ganchos a 135°:</strong><br>L = 2a + 2b + 2G + 1,425·R<br><strong>Con ganchos a 90°:</strong> L = 2a + 2b + 2G − 0,15·R</p>
<p>Ejemplo: estribo de 20×30 del 8 con ganchos a 135° → 2·19,2 + 2·29,2 + 2·7,5 + 1,425·2 = 114,7 → 115 cm.</p>
<p class="nota">Es una estimación: el largo final depende de la máquina y del mandril. Lo confirmamos en el presupuesto.</p>
</div>
</div></section>
{contacto()}'''
pagina("/planilla-de-doblado/", t, d, [negocio(), migas([("/", "Inicio"), ("/planilla-de-doblado/", "Planilla de doblado")])], cuerpo, "planilla-de-doblado", None, "Planilla de doblado de hierro: modelo")
(RAIZ / "_build/planilla-ejemplo.json").write_text(json.dumps([list(e) for e in ej], ensure_ascii=False), encoding="utf-8")

# ================================================================ 404
html404 = head("Página no encontrada | Armaduras Roca", "Esta página no existe.", "/404.html", [], "home", noindex=True) + cabecera("") + f'''<section class="hero chico"><div class="cont"><div>
<p class="etiqueta">Error 404</p><h1>Esta página no existe</h1>
<p class="bajada">Puede que la hayamos movido. Lo que buscás seguro está acá:</p>
<div class="btns"><a class="btn btn-nar" href="/">Ir al inicio</a>{btn_wa("Consultar por WhatsApp", M_CONSULTA)}</div>
</div></div></section><div class="franja" aria-hidden="true"></div>
<section class="sec"><div class="cont">{grilla()}</div></section>''' + pie()
escribir("/404.html", html404)

# ================================================================ SITEMAP + lista de og
hoy = datetime.date.today().isoformat()
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
sm += "".join(f"  <url><loc>{DOM}{r}</loc><lastmod>{hoy}</lastmod></url>\n" for r in SITEMAP)
sm += "</urlset>\n"
(RAIZ / "sitemap.xml").write_text(sm, encoding="utf-8")
(RAIZ / "_build/og-lista.json").write_text(json.dumps(OGS, ensure_ascii=False), encoding="utf-8")
print("OK:", len(SITEMAP), "páginas en sitemap + 404")

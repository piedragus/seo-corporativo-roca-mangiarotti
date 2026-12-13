#!/usr/bin/env python3
"""Genera las páginas HTML del sitio estático de Tek-Met (BORRADOR).

Uso:  python3 -I _build/generar.py
Lee contacto de js/datos.js y los anchos reales de img/fotos/. Escribe */index.html, 404.html, sitemap.xml y _build/og-lista.json.
La carpeta _build NO se sube al hosting (el .htaccess igual la bloquea).
"""
import json, re, pathlib, datetime, html as H
from PIL import Image

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DOM = "https://tekmet.com.ar"
ARMADURAS = "https://armadurasroca.com.ar/"

datos = (RAIZ / "js/datos.js").read_text(encoding="utf-8")
def dato(k):
    m = re.search(k + r'\s*:\s*"([^"]*)"', datos)
    return m.group(1) if m else ""
WA, WA_VIS, TEL, EMAIL, DIR = dato("whatsapp"), dato("whatsapp_visible"), dato("telefono"), dato("email"), dato("direccion")
CP, HORARIO, ZONA = dato("codigo_postal"), dato("horario"), dato("zona")
MAPS = "https://www.google.com/maps/search/?api=1&query=Mendoza+4053,+San+Justo,+Buenos+Aires"

ICO_WA = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 11.9 11.9 0 0 0 4.6 4c1.7.7 2.4.8 3.2.7.5-.1 1.5-.6 1.7-1.2s.2-1.1.2-1.2-.2-.2-.4-.3z"/></svg>')
ICO_TEL = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>'

# Mensajes de WhatsApp: cada página usa el suyo para saber de dónde viene la consulta
M_PLANO = "Hola Tek-Met, les paso el plano (o un croquis con medidas) para presupuestar. La obra es en: "
M_CONSULTA = "Hola Tek-Met, quiero hacer una consulta: "
M_RECIP = "Hola Tek-Met, necesito presupuesto de un tanque / recipiente / pieza de chapa. Les paso el plano. Es para: "

NAV = [("/estructuras-metalicas/", "Estructuras para obra"), ("/recipientes-y-piezas-industriales/", "Recipientes y piezas"),
       ("/como-trabajamos/", "Cómo trabajamos"), ("/contacto/", "Contacto")]

# ---------------------------------------------------------------- fotos
FOTOS_DIR = RAIZ / "img/fotos"
def variantes(n):
    vs = [(*Image.open(p).size, p.stem) for p in FOTOS_DIR.glob(f"{n}-*.jpg")]
    if not vs: raise SystemExit(f"Falta la foto {n}: correr _build/fotos.py")
    return sorted(vs)

def foto(img, alt, sizes="(min-width: 900px) 50vw, 92vw", lazy=True, pos=None):
    """img = "foto:<nombre>": <picture> WebP + JPG con los anchos reales de cada archivo."""
    carga = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    if pos: carga += f' style="object-position:{pos}"'   # qué parte de la foto queda visible al recortar
    vs = variantes(img[5:])
    W, Hh = vs[-1][0], vs[-1][1]
    sw = ", ".join(f"/img/fotos/{s}.webp {w}w" for w, h, s in vs)
    sj = ", ".join(f"/img/fotos/{s}.jpg {w}w" for w, h, s in vs)
    medio = min(vs, key=lambda v: abs(v[0] - 800))[2]
    return (f'<picture><source type="image/webp" srcset="{sw}" sizes="{sizes}">'
            f'<img src="/img/fotos/{medio}.jpg" srcset="{sj}" sizes="{sizes}" alt="{alt}" width="{W}" height="{Hh}"{carga}></picture>')

def foto_url(img):
    return DOM + f"/img/fotos/{variantes(img[5:])[-1][2]}.jpg"

# ---------------------------------------------------------------- dibujos propios (no son fotos)
CL, AM, GR = "#c9d4dc", "#e0a526", "#6f8394"
def svg(cuerpo, etiqueta, vb="0 0 400 300"):
    return f'<svg viewBox="{vb}" role="img" aria-label="{etiqueta}" fill="none" stroke-linecap="round" stroke-linejoin="round">{cuerpo}</svg>'

DIB_CORREDIZO = svg(
    # viga superior con carros, hoja colgada, piso libre, flecha de desplazamiento, cotas
    f'<path d="M20 70 H380" stroke="{CL}" stroke-width="10"/>'
    f'<path d="M40 62 v-30 M360 62 v-30" stroke="{GR}" stroke-width="6"/>'
    f'<circle cx="110" cy="84" r="9" stroke="{AM}" stroke-width="4"/><circle cx="230" cy="84" r="9" stroke="{AM}" stroke-width="4"/>'
    f'<path d="M110 93 v12 M230 93 v12" stroke="{AM}" stroke-width="4"/>'
    f'<rect x="70" y="105" width="200" height="140" stroke="{CL}" stroke-width="5"/>'
    + "".join(f'<path d="M{90+i*20} 105 V245" stroke="{GR}" stroke-width="3"/>' for i in range(9)) +
    f'<path d="M70 175 H270" stroke="{CL}" stroke-width="4"/>'
    f'<path d="M20 268 H380" stroke="{GR}" stroke-width="3" stroke-dasharray="10 8"/>'
    f'<path d="M290 175 H360 m-14 -10 l14 10 -14 10" stroke="{AM}" stroke-width="4"/>'
    f'<path d="M70 252 v12 M270 252 v12" stroke="{GR}" stroke-width="2"/>',
    "Esquema de portón corredizo suspendido: la hoja cuelga de una viga superior y no apoya en el piso")

DIB_LEVADIZO = svg(
    f'<path d="M80 270 V40 H320 V270" stroke="{CL}" stroke-width="8"/>'
    f'<path d="M80 270 H320" stroke="{GR}" stroke-width="3" stroke-dasharray="10 8"/>'
    f'<path d="M95 60 L305 60 L305 120 L95 120 Z" stroke="{CL}" stroke-width="5"/>'
    + "".join(f'<path d="M{115+i*30} 60 V120" stroke="{GR}" stroke-width="3"/>' for i in range(7)) +
    f'<path d="M330 250 A150 150 0 0 0 330 110" stroke="{AM}" stroke-width="4"/><path d="M322 122 l8 -12 8 12" stroke="{AM}" stroke-width="4"/>'
    f'<path d="M95 150 h210" stroke="{GR}" stroke-width="2" stroke-dasharray="6 6"/><path d="M95 200 h210" stroke="{GR}" stroke-width="2" stroke-dasharray="6 6"/>',
    "Esquema de portón levadizo: la hoja sube y queda arriba del vano")

# ---------------------------------------------------------------- piezas comunes
def btn_wa(texto, msj, clase="btn btn-wa"):
    return f'<a class="{clase}" data-wa="{H.escape(msj)}" href="https://wa.me/{WA}">{ICO_WA}{texto}</a>'

def negocio():
    s = {"@context": "https://schema.org", "@type": "LocalBusiness", "@id": DOM + "/#negocio",
         "name": "Tek-Met", "url": DOM + "/",
         "description": "Metalúrgica en San Justo, La Matanza. Estructuras metálicas para obra (columnas, vigas, escaleras, pasarelas, barandas, portones y soportes) y recipientes y piezas industriales a plano. Trabajos en AMBA.",
         "logo": DOM + "/img/icono-512.png", "image": foto_url("foto:vigas-reticuladas-grises-1"),
         "telephone": TEL, "email": EMAIL,
         "address": {"@type": "PostalAddress", "streetAddress": "Mendoza 4053", "addressLocality": "San Justo",
                     "addressRegion": "Buenos Aires", "postalCode": CP, "addressCountry": "AR"},
         "hasMap": MAPS,
         "areaServed": [{"@type": "City", "name": "Ciudad Autónoma de Buenos Aires"},
                        {"@type": "AdministrativeArea", "name": "Gran Buenos Aires"}]}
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
<meta property="og:site_name" content="Tek-Met">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{DOM}{ruta}">
<meta property="og:image" content="{DOM}/img/og/{og}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#10202c">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/ibm-plex-sans-condensed-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/ibm-plex-sans-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/estilo.css">
{sj}
</head>
<body>
<a class="saltar" href="#principal">Saltar al contenido</a>
'''

def cabecera(ruta):
    links = "".join(f'<a href="{u}"{" aria-current=\"page\"" if ruta.startswith(u) else ""}>{t}</a>' for u, t in NAV)
    return f'''<header class="cab">
<div class="cont">
<a class="marca" href="/" aria-label="Tek-Met, inicio"><img src="/img/logo-tekmet-blanco-corto.svg" alt="Tek-Met" width="254" height="76"></a>
<a class="cab-tel" href="tel:{TEL}" data-c-tel aria-label="Llamar al {WA_VIS}">{ICO_TEL}</a>
<button class="menu-btn" aria-label="Abrir menú" aria-expanded="false" aria-controls="nav"><span></span></button>
<nav class="nav" id="nav" aria-label="Principal">{links}{btn_wa("Mandanos el plano", M_PLANO)}</nav>
</div>
</header>
<main id="principal">
'''

def pie():
    estr = "".join(f'<a href="{u}">{n}</a>' for u, n, *_ in PRODUCTOS)
    hor = f'<br><span data-c="horario">{HORARIO}</span>' if HORARIO else ""
    return f'''</main>
<footer class="pie">
<div class="cont">
<div>
<img src="/img/logo-tekmet-blanco.svg" alt="Tek-Met" width="391" height="76" loading="lazy">
<p>Metalúrgica: estructuras para obra, recipientes y piezas a plano.<br><span data-c="direccion">{DIR}</span>{hor}</p>
<p><a data-wa="{M_CONSULTA}" href="https://wa.me/{WA}">WhatsApp <span data-c="whatsapp_visible">{WA_VIS}</span></a><br><a data-c-mail href="mailto:{EMAIL}"><span data-c="email">{EMAIL}</span></a></p>
</div>
<nav aria-label="Estructuras para obra"><b>Estructuras</b><a href="/estructuras-metalicas/">Estructuras para obra</a>{estr}</nav>
<nav aria-label="Recipientes y piezas"><b>Industria</b><a href="/recipientes-y-piezas-industriales/">Recipientes y piezas</a><a href="/recipientes-y-piezas-industriales/#tanques-y-tolvas">Tanques y tolvas</a><a href="/recipientes-y-piezas-industriales/#chapa-y-rolado">Chapa y rolado</a><a href="/recipientes-y-piezas-industriales/#herreria">Herrería bajo plano</a></nav>
<nav aria-label="Empresa"><b>Tek-Met</b><a href="/como-trabajamos/">Cómo trabajamos</a><a href="/contacto/">Contacto</a><a href="{ARMADURAS}">Hierro doblado: Armaduras Roca</a></nav>
<p class="grupo">Empresas del grupo: <a href="https://rocaingenieria.com.ar/">Roca Ingeniería</a> · <a href="https://lineamagna.com.ar/">Línea Magna</a> · <a href="{ARMADURAS}">Armaduras Roca</a><br>© <span id="anio">2026</span> Tek-Met</p>
</div>
</footer>
<a class="wa-flota" data-wa="{M_PLANO}" href="https://wa.me/{WA}" aria-label="Escribinos por WhatsApp">{ICO_WA}</a>
<script src="/js/datos.js"></script>
<script src="/js/main.js" defer></script>
</body>
</html>
'''

def alt_contacto():
    return (f'<p class="contacto-alt">o llamá al <a href="tel:{TEL}" data-c-tel class="nw">{WA_VIS}</a>'
            f'<span class="solo-desk">o mandá el plano a <a href="mailto:{EMAIL}" data-c-mail>{EMAIL}</a></span></p>')

def hero(etq, h1, bajada, media, cap, miga=None, botones=None, puntos=(), extra=""):
    """Hero de página interna: texto + foto (o dibujo). miga = [(url, nombre), ...] sin incluir Inicio."""
    mg = ""
    if miga:
        mg = '<p class="miga"><a href="/">Inicio</a>' + "".join(
            f' / <a href="{u}">{n}</a>' if u else f" / {n}" for u, n in miga) + "</p>"
    if botones is None: botones = btn_wa("Mandanos el plano", M_PLANO)
    pts = ("<ul class=\"hero-puntos\">" + "".join(f"<li>{p}</li>" for p in puntos) + "</ul>") if puntos else ""
    if media.startswith("foto:"):
        fig = f'<figure class="hero-foto">{foto(media, cap[1], sizes="(min-width: 900px) 45vw, 92vw", lazy=False)}<figcaption>{cap[0]}</figcaption></figure>'
    else:
        fig = f'<figure class="hero-foto dibujo">{media}<figcaption>{cap[0]}</figcaption></figure>'
    return f'''<section class="hero chico plano">
<div class="cont">
<div>
{mg}<p class="etiqueta">{etq}</p>
<h1>{h1}</h1>
<p class="bajada">{bajada}</p>
<div class="btns">{botones}</div>
{alt_contacto()}
{pts}{extra}
</div>
{fig}
</div>
</section>
<div class="borde-amb" aria-hidden="true"></div>
'''

def hero_solo(etq, h1, bajada, miga, botones=None):
    mg = '<p class="miga"><a href="/">Inicio</a> / ' + miga + "</p>"
    if botones is None: botones = btn_wa("Mandanos el plano", M_PLANO)
    return f'''<section class="hero solo plano"><div class="cont"><div>
{mg}<p class="etiqueta">{etq}</p><h1>{h1}</h1><p class="bajada">{bajada}</p>
<div class="btns">{botones}</div>{alt_contacto()}
</div></div></section>
<div class="borde-amb" aria-hidden="true"></div>
'''

# Productos de la línea Estructuras para obra (tarjetas, menú del pie y subpáginas)
E = "/estructuras-metalicas/"
PRODUCTOS = [
    (E + "columnas-y-vigas/", "Columnas y vigas", "foto:columna-reticulada-colocada", "Columna reticulada de acero pintada, ya colocada junto a un portón",
     "Columnas soldadas a medida, reticuladas o de alma llena, y vigas y perfiles estructurales según plano."),
    (E + "escaleras/", "Escaleras metálicas", "foto:escalera-guardahombre", "Escalera marinera con guardahombres en el taller",
     "Escaleras rectas con baranda y escaleras marineras con guardahombres, a la medida del lugar."),
    (E + "pasarelas-y-barandas/", "Pasarelas y barandas", "foto:baranda-plataforma", "Baranda de caño pintada en amarillo en el borde de una plataforma",
     "Pasarelas, plataformas, barandas y rejas, para planta industrial o para obra."),
    (E + "portones/", "Portones industriales", "dib:corredizo", "Esquema de portón corredizo suspendido",
     "Corredizos y levadizos, también suspendidos: la hoja cuelga de arriba y no corre por el piso."),
    (E + "soportes-para-equipos/", "Soportes para equipos", "foto:soporte-equipo", "Bastidor de caño estructural con piso de metal desplegado, para soporte de equipo",
     "Bases, bastidores y estructuras para apoyar o levantar equipos, tanques y máquinas en obra."),
]
DIBUJOS = {"dib:corredizo": DIB_CORREDIZO, "dib:levadizo": DIB_LEVADIZO}

def tarjeta(u, n, img, alt, txt):
    media = (f'<div class="dib">{DIBUJOS[img]}</div>' if img.startswith("dib:")
             else foto(img, alt, sizes="(min-width: 1000px) 380px, (min-width: 620px) 46vw, 92vw"))
    return f'<a class="prod" href="{u}">{media}<div><h3>{n}</h3><p>{txt}</p><span class="ver">Ver {n.lower()}</span></div></a>'

def grilla(excluir=None):
    return '<div class="grilla">' + "".join(tarjeta(*p) for p in PRODUCTOS if p[0] != excluir) + "</div>"

PASOS = '''<ol class="pasos{c}">
<li><strong>Nos mandás el plano</strong><span>PDF, DWG, foto del plano o un croquis a mano con medidas. Si tenés fotos del lugar, sumalas.</span></li>
<li><strong>Revisamos y presupuestamos</strong><span>Miramos medidas, material, cantidades y terminación. Si falta algún dato, te lo pedimos antes de cotizar.</span></li>
<li><strong>Fabricamos en el taller</strong><span>Corte, armado y soldadura en nuestro taller de San Justo, La Matanza, según el plano aprobado.</span></li>
<li><strong>Retirás o coordinamos la entrega</strong><span>Retiro en el taller o entrega en obra en AMBA, a coordinar en el presupuesto.</span></li>
</ol>'''

def como_pedir(h2="Del plano a la pieza terminada"):
    return f'''<section class="sec oscuro plano">
<div class="cont">
<div class="sec-tit"><p class="etiqueta">Cómo se pide</p><h2>{h2}</h2>
<p>Sin formularios. Nos escribís por WhatsApp o mail con lo que tengas y arrancamos. <a class="txt-link" href="/como-trabajamos/">Ver cómo trabajamos</a></p></div>
{PASOS.format(c=" horiz")}
<div class="btns" style="margin-top:26px">{btn_wa("Mandanos el plano", M_PLANO)}</div>
</div>
</section>'''

QUE_MANDAR = '''<ul class="que-mandar">
<li><b>Plano o croquis</b><span>Con medidas. Si es una pieza que ya tenés, una foto con la cinta métrica también sirve para empezar.</span></li>
<li><b>Cantidad</b><span>Cuántas piezas iguales, o el listado si son varias distintas.</span></li>
<li><b>Material y terminación</b><span>Acero común o inoxidable, y cómo tiene que quedar: lo que pida el pliego o la obra.</span></li>
<li><b>Dónde y para cuándo</b><span>Localidad de la obra o la planta y la fecha en que lo necesitás.</span></li>
</ul>'''

def hermana(texto=None):
    texto = texto or "<strong>¿Necesitás hierro cortado y doblado para hormigón?</strong> Estribos, armaduras y columnas armadas los hace Armaduras Roca, del mismo grupo."
    return f'''<div class="hermana"><p>{texto}</p><a class="btn btn-borde" href="{ARMADURAS}">Ir a Armaduras Roca</a></div>'''

def contacto():
    hor = f'<p>Horario: <span data-c="horario">{HORARIO}</span>.</p>' if HORARIO else ""
    return f'''<section class="sec oscuro" id="contacto">
<div class="cont">
<div class="sec-tit"><p class="etiqueta">Contacto</p><h2>Pedí presupuesto con tu plano</h2>
<p>Mandá el plano o el croquis por WhatsApp o mail. Taller en San Justo, trabajos en {ZONA}.</p>{hor}</div>
<div class="contacto">
<a class="wa" data-wa="{M_PLANO}" href="https://wa.me/{WA}"><small>WhatsApp</small><b data-c="whatsapp_visible">{WA_VIS}</b></a>
<a href="tel:{TEL}" data-c-tel><small>Teléfono</small><b>{WA_VIS}</b></a>
<a href="mailto:{EMAIL}" data-c-mail><small>Mail</small><b data-c="email">{EMAIL}</b></a>
<a href="{MAPS}" target="_blank" rel="noopener"><small>Taller</small><b data-c="direccion">{DIR}</b></a>
</div>
</div>
</section>'''

def galeria(items, h2, bajada="", clase="sec blanca"):
    figs = "".join(
        f'<figure class="gal{" ancha" if i == 0 else ""}">{foto(img, alt, sizes="(min-width: 900px) 50vw, 92vw" if i == 0 else "(min-width: 900px) 25vw, 46vw")}<figcaption>{cap}</figcaption></figure>'
        for i, (img, alt, cap) in enumerate(items))
    b = f"<p>{bajada}</p>" if bajada else ""
    return f'<section class="{clase}"><div class="cont"><div class="sec-tit"><p class="etiqueta">Trabajos del taller</p><h2>{h2}</h2>{b}</div><div class="galeria n{len(items)}">{figs}</div></div></section>'

def faq_html(items):
    return '<div class="faq">' + "".join(f"<details><summary>{q}</summary><div><p>{a}</p></div></details>" for q, a in items) + "</div>"

# ---------------------------------------------------------------- escritura
def escribir(ruta, html):
    cab, cuerpo = html.split("<body>", 1)
    cuerpo = re.sub(r">([^<]*)<", lambda m: ">" + m.group(1).replace("Tek-Met", '<span class="nw">Tek-Met</span>') + "<", cuerpo)
    html = cab + "<body>" + cuerpo
    p = RAIZ / "404.html" if ruta == "/404.html" else (RAIZ / ruta.strip("/") / "index.html" if ruta != "/" else RAIZ / "index.html")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(html, encoding="utf-8")

SITEMAP, OGS = [], []   # OGS: (archivo, foto o None, título corto) para _build/og.py
def pagina(ruta, titulo, desc, schemas, cuerpo, og, og_foto=None, og_txt="", noindex=False):
    escribir(ruta, head(titulo, desc, ruta, schemas, og, noindex) + cabecera(ruta) + cuerpo + pie())
    if not noindex: SITEMAP.append(ruta)
    OGS.append((og, og_foto, og_txt))

# ---------------------------------------------------------------- FAQ comunes
F_SINPLANO = ("¿Y si no tengo plano?", "Con un croquis a mano con las medidas y fotos del lugar alcanza para empezar. Si falta algún dato para cotizar, te lo pedimos.")
F_GALPON = ("¿Hacen naves y galpones?", "Fabricamos la estructura metálica de naves y galpones a plano: columnas reticuladas, vigas y cabriadas, junto con escaleras, pasarelas, portones y soportes. Contanos el alcance de la obra y te decimos qué parte hacemos nosotros.")
F_INOX = ("¿Trabajan acero inoxidable?", "Sí. Fabricamos en acero común y en acero inoxidable, con uniones soldadas o abulonadas según el plano.")
F_ZONA = ("¿En qué zona trabajan?", f"El taller está en San Justo, La Matanza. Trabajamos para obras y plantas de {ZONA}. Si tu obra está más lejos, consultanos igual.")
F_PRECIO = ("¿Tienen lista de precios?", "No. Cada trabajo se cotiza con el plano: depende del material, los kilos, la cantidad y la terminación. Mandanos lo que tengas y te pasamos presupuesto.")
F_HIERRO = ("¿Hacen hierro doblado para hormigón?", f'Eso lo hace <a href="{ARMADURAS}">Armaduras Roca</a>, del mismo grupo: estribos, armaduras y columnas armadas de hierro para hormigón.')

# ================================================================ HOME
t = "Tek-Met | Estructuras metálicas y piezas industriales a plano – La Matanza"
d = "Metalúrgica en San Justo, La Matanza: columnas, vigas, escaleras, pasarelas, portones, tanques, tolvas y piezas soldadas a plano. Mandanos el plano y te pasamos presupuesto."
FAQ_HOME = [F_SINPLANO, F_GALPON, F_INOX, F_ZONA, F_PRECIO, F_HIERRO]
cuerpo = f'''<section class="hero portada">
{foto("foto:vigas-reticuladas-grises-1", "Vigas reticuladas de acero pintadas en gris, terminadas en el taller", sizes="100vw", lazy=False)}
<div class="cont"><div>
<p class="cota">Fabricación bajo plano</p>
<p class="etiqueta">Metalúrgica · San Justo, La Matanza</p>
<h1>Estructuras metálicas y piezas industriales <em>a plano</em></h1>
<p class="bajada">Columnas, vigas, escaleras, pasarelas, portones, tanques y tolvas. Nos mandás el plano o un croquis con medidas y te pasamos presupuesto. Taller propio en San Justo, trabajos en AMBA.</p>
<div class="btns">{btn_wa("Mandanos el plano", M_PLANO)}<a class="btn btn-borde" href="#lineas">Ver qué fabricamos</a></div>
{alt_contacto()}
</div></div>
</section>
<div class="borde-amb" aria-hidden="true"></div>
<section class="sec" id="lineas">
<div class="cont">
<div class="sec-tit"><p class="etiqueta">Qué fabricamos</p><h2>Dos líneas de trabajo, un mismo taller</h2>
<p>Piezas y estructuras de acero que no salen de catálogo: se fabrican según tu plano, en la cantidad que necesites.</p></div>
<div class="lineas">
<a class="linea" href="/estructuras-metalicas/">{foto("foto:vigas-reticuladas-grises-2", "Lote de vigas reticuladas de acero pintadas, con placas de apoyo", sizes="(min-width: 860px) 560px, 92vw")}
<div><span class="num">01</span><h3>Estructuras para obra</h3>
<ul><li>Columnas</li><li>Vigas</li><li>Escaleras</li><li>Pasarelas</li><li>Barandas</li><li>Portones</li><li>Soportes</li></ul>
<p>Piezas metálicas para la obra, soldadas o abulonadas, listas para colocar.</p><span class="ver">Estructuras para obra</span></div></a>
<a class="linea" href="/recipientes-y-piezas-industriales/">{foto("foto:tanque-elevado-soporte", "Tanque de chapa con fondo de tolva sobre estructura de soporte, en el taller", sizes="(min-width: 860px) 560px, 92vw", pos="50% 8%")}
<div><span class="num">02</span><h3>Recipientes y piezas industriales</h3>
<ul><li>Tanques</li><li>Tolvas</li><li>Recipientes</li><li>Chapa rolada</li><li>Herrería bajo plano</li><li>Mecanizado: torneado y fresado</li></ul>
<p>Para plantas e industria: en acero común o inoxidable, liviano, medio o pesado.</p><span class="ver">Recipientes y piezas</span></div></a>
</div>
</div>
</section>
{galeria([("foto:viga-reticulada-detalle", "Detalle de soldadura en los montantes y diagonales de una viga reticulada pintada", "Viga reticulada: detalle de uniones"),
          ("foto:recipiente-conico", "Recipiente cilíndrico de chapa con techo cónico, recién soldado", "Recipiente de chapa"),
          ("foto:escalera-guardahombre", "Escalera marinera con aros de guardahombres en el taller", "Escalera con guardahombres"),
          ("foto:baranda-escalera", "Baranda de caño amarilla en la bajada de una escalera", "Baranda de escalera"),
          ("foto:cilindro-rolado", "Cilindro de chapa rolada de gran diámetro sobre rodillos de giro", "Chapa rolada")],
         "Hecho en el taller de San Justo", "Algunos trabajos recientes. Sin nombres de clientes: lo que importa es la pieza.")}
{como_pedir()}
<section class="sec">
<div class="cont doble">
<div><p class="etiqueta">Para presupuestar</p><h2>Qué conviene mandar en la primera consulta</h2>
<p>Con estos cuatro datos te podemos pasar presupuesto sin idas y vueltas.</p>
<div class="btns">{btn_wa("Mandanos el plano", M_PLANO)}</div></div>
{QUE_MANDAR}
</div>
</section>
<section class="sec blanca" id="preguntas">
<div class="cont">
<div class="sec-tit"><p class="etiqueta">Preguntas frecuentes</p><h2>Preguntas sobre fabricación a plano</h2></div>
{faq_html(FAQ_HOME)}
<div style="margin-top:28px">{hermana()}</div>
</div>
</section>
{contacto()}'''
pagina("/", t, d, [negocio(), faq_schema(FAQ_HOME)], cuerpo, "home", "foto:vigas-reticuladas-grises-1", "Estructuras metálicas y piezas industriales a plano")

# ================================================================ HUB ESTRUCTURAS
t = "Estructuras metálicas para obra a medida – San Justo, GBA | Tek-Met"
d = "Columnas y vigas soldadas, escaleras, pasarelas, barandas, portones y soportes para equipos, fabricados a plano en San Justo, La Matanza. Acero común o inoxidable. AMBA."
FAQ_E = [F_GALPON, F_SINPLANO, F_INOX, F_ZONA]
indice = '<ul class="indice" style="margin-top:22px">' + "".join(f'<li><a href="{u}">{n}</a></li>' for u, n, *_ in PRODUCTOS) + "</ul>"
cuerpo = hero("Línea 01 · Estructuras para obra", "Estructuras metálicas para obra, a medida",
    "Piezas y estructuras de acero fabricadas en el taller según tu plano, que llegan a la obra listas para colocar.",
    "foto:viga-reticulada-taller", ("Viga reticulada", "Viga reticulada de acero sin pintar, apoyada en el piso del taller"),
    miga=[(None, "Estructuras para obra")], extra=indice)
cuerpo += f'''<section class="sec">
<div class="cont">
<div class="sec-tit"><p class="etiqueta">Qué fabricamos</p><h2>Estructuras y piezas metálicas para la obra</h2>
<p>Cada pieza se fabrica según plano. Elegí el tipo de estructura para ver qué hacemos y qué necesitamos para cotizar.</p></div>
{grilla()}
</div>
</section>
<section class="sec blanca">
<div class="cont ficha">
<div><h2>Soldadas o abulonadas, en acero común o inoxidable</h2>
<ul class="lista">
<li>Uniones soldadas en el taller o abulonadas para armar en obra, según lo que indique el plano.</li>
<li>Acero común o acero inoxidable.</li>
<li>Herrería liviana, media y pesada: desde una baranda hasta una columna de varios metros.</li>
</ul>
<p class="caja azul"><strong>Naves y galpones:</strong> fabricamos la estructura metálica a plano (columnas reticuladas, vigas y cabriadas). Contanos el alcance de la obra y te decimos qué parte hacemos nosotros.</p>
<div class="btns">{btn_wa("Mandanos el plano", M_PLANO)}</div></div>
<figure>{foto("foto:piezas-chapa-pintadas", "Piezas de chapa plegada y soldada, pintadas, apoyadas sobre caballetes en el taller")}<figcaption>Piezas de chapa soldada y pintada, en el taller.</figcaption></figure>
</div>
</section>
<section class="sec" id="naves">
<div class="cont"><div class="sec-tit"><p class="etiqueta">Trabajos del taller</p><h2>Nave industrial: columnas reticuladas y cabriadas</h2><p>Estructura metálica de una nave fabricada en el taller para un cliente.</p></div>
<div class="galeria n3">{"".join(f'<figure class="gal{" ancha" if i == 0 else ""}">{foto(im, alt, sizes="(min-width: 900px) 33vw, 92vw")}<figcaption>{cap}</figcaption></figure>' for i, (im, alt, cap) in enumerate([
 ("foto:nave-interior-arco", "Interior de una nave industrial con techo en arco sobre cabriadas reticuladas, con operarios en una plataforma elevadora", "Nave con cabriadas en arco"),
 ("foto:nave-columnas-galvanizadas", "Hilera de columnas reticuladas galvanizadas en el borde de una nave, con vigas de cierre", "Columnas reticuladas galvanizadas"),
 ("foto:nave-columnas-escalera", "Columnas reticuladas galvanizadas y cabriadas de una nave, con un operario subido a una escalera", "Columnas y cabriadas")]))}</div></div>
</section>
{como_pedir("Cómo pedir una estructura metálica")}
<section class="sec">
<div class="cont">
<div class="sec-tit"><h2>Preguntas sobre estructuras para obra</h2></div>
{faq_html(FAQ_E)}
<div style="margin-top:28px">{hermana()}</div>
</div>
</section>
{contacto()}'''
pagina(E, t, d, [negocio(), migas([("/", "Inicio"), (E, "Estructuras para obra")]),
                 servicio("Estructuras metálicas para obra a medida", "Fabricación de estructuras metálicas", d, E, "foto:viga-reticulada-taller"),
                 faq_schema(FAQ_E)], cuerpo, "estructuras-metalicas", "foto:viga-reticulada-taller", "Estructuras metálicas para obra, a medida")

# ================================================================ FICHAS DE ESTRUCTURAS
def ficha(ruta, titulo, desc, h1, bajada, media, cap, nombre, bloque, tipo, msj, gal=None, faq=None, og_txt="", puntos=()):
    cuerpo = hero("Estructuras para obra", h1, bajada, media, cap, miga=[(E, "Estructuras para obra"), (None, nombre)],
                  botones=btn_wa("Pedir presupuesto por WhatsApp", msj), puntos=puntos)
    cuerpo += f'<section class="sec blanca"><div class="cont ficha">{bloque}</div></section>'
    if gal: cuerpo += galeria(gal, f"{nombre}: trabajos reales", clase="sec")
    cuerpo += f'''<section class="sec{" blanca" if gal else ""}"><div class="cont doble">
<div><p class="etiqueta">Para presupuestar</p><h2>Qué mandarnos para cotizar</h2><p>Con esto te pasamos presupuesto. Si falta algo, te lo pedimos.</p>
<div class="btns">{btn_wa("Mandar plano o croquis", msj)}</div></div>{QUE_MANDAR}</div></section>'''
    if faq: cuerpo += f'<section class="sec{"" if gal else " blanca"}"><div class="cont"><div class="sec-tit"><h2>Preguntas frecuentes</h2></div>{faq_html(faq)}</div></section>'
    cuerpo += f'<section class="sec oscuro"><div class="cont"><div class="sec-tit"><p class="etiqueta">Estructuras para obra</p><h2>También fabricamos</h2></div>{grilla(ruta)}</div></section>'
    cuerpo += contacto()
    img = media if media.startswith("foto:") else None
    sch = [negocio(), migas([("/", "Inicio"), (E, "Estructuras para obra"), (ruta, nombre)]), servicio(nombre, tipo, desc, ruta, img)]
    if faq: sch.append(faq_schema(faq))
    pagina(ruta, titulo, desc, sch, cuerpo, ruta.strip("/").replace("/", "-"), img, og_txt or h1)

ficha(E + "columnas-y-vigas/",
    "Columnas y vigas de acero soldadas a medida – La Matanza | Tek-Met",
    "Columnas soldadas a medida, reticuladas o de alma llena, y vigas y perfiles estructurales fabricados según plano en San Justo, La Matanza. Entregas en AMBA.",
    "Columnas y vigas de acero a medida",
    "Columnas soldadas, reticuladas o de alma llena, y vigas y perfiles estructurales, fabricados según tu plano.",
    "foto:columna-reticulada-colocada", ("Columna reticulada", "Columna reticulada de acero pintada, ya colocada junto a un portón"), "Columnas y vigas",
    f'''<div><h2>Qué fabricamos</h2>
<ul class="lista">
<li>Columnas soldadas a medida: reticuladas o de alma llena (perfil armado de chapa).</li>
<li>Vigas reticuladas y de alma llena, con sus placas de apoyo y de unión.</li>
<li>Vigas y perfiles estructurales cortados, armados y soldados según plano.</li>
<li>Uniones soldadas o abulonadas, en acero común o inoxidable.</li>
</ul>
<p class="caja"><strong>¿Buscás columnas armadas de hierro para hormigón?</strong> Las de hierro aletado con estribos, para llenar con hormigón, las hace <a class="txt-link" href="{ARMADURAS}armaduras/">Armaduras Roca</a>.</p>
<div class="btns">{btn_wa("Consultar columnas o vigas", "Hola Tek-Met, necesito presupuesto de columnas / vigas de acero. Les paso el plano. La obra es en: ")}</div></div>
<figure>{foto("foto:viga-reticulada-detalle", "Detalle de las uniones soldadas de una viga reticulada pintada en gris")}<figcaption>Viga reticulada pintada: montantes, diagonales y cordones soldados.</figcaption></figure>''',
    "Fabricación de columnas y vigas de acero", "Hola Tek-Met, necesito presupuesto de columnas / vigas de acero. Les paso el plano. La obra es en: ",
    gal=[("foto:vigas-reticuladas-grises-2", "Lote de vigas reticuladas de acero pintadas en gris, con placas de apoyo", "Lote de vigas reticuladas"),
         ("foto:viga-reticulada-taller", "Viga reticulada de acero sin pintar en el piso del taller", "Viga reticulada"),
         ("foto:pieza-soldada-negra", "Pieza de acero soldada de perfiles y planchuelas, pintada de negro", "Pieza soldada"),
         ("foto:piezas-chapa-pintadas", "Piezas de chapa plegada y soldada pintadas en el taller", "Chapa soldada y pintada"),
         ("foto:vigas-reticuladas-grises-1", "Vigas reticuladas de acero pintadas, terminadas en el taller", "Vigas terminadas")],
    faq=[F_INOX, F_HIERRO, F_SINPLANO], og_txt="Columnas y vigas de acero a medida",
    puntos=["Reticuladas o de alma llena", "Soldadas o abulonadas", "Acero común o inoxidable"])

ficha(E + "escaleras/",
    "Escaleras metálicas a medida y escaleras con guardahombres | Tek-Met",
    "Escaleras metálicas rectas con baranda y escaleras marineras con guardahombres, fabricadas a medida en San Justo, La Matanza. Para planta industrial y obra en AMBA.",
    "Escaleras metálicas a medida",
    "Escaleras rectas con baranda y escaleras marineras con guardahombres, a la medida del lugar donde van.",
    "foto:escalera-guardahombre", ("Escalera con guardahombres", "Escalera marinera con aros de guardahombres en el taller"), "Escaleras",
    f'''<div><h2>Escaleras para planta y para obra</h2>
<ul class="lista">
<li>Escaleras marineras (verticales) con guardahombres.</li>
<li>Escaleras rectas con zancas, peldaños y baranda.</li>
<li>Escaleras de acceso a pasarelas, plataformas y techos de equipos.</li>
<li>Con la baranda y los descansos que pida el plano.</li>
</ul>
<p>Para cotizar necesitamos la altura a salvar, el espacio disponible en planta y dónde apoya arriba y abajo. Con fotos del lugar y esas medidas alcanza para empezar.</p>
<div class="btns">{btn_wa("Consultar escaleras", "Hola Tek-Met, necesito presupuesto de una escalera metálica. Altura a salvar: ___ m. La obra es en: ")}</div></div>
<figure class="alta">{foto("foto:baranda-escalera", "Baranda de caño pintada de amarillo en la bajada de una escalera con peldaños de chapa")}<figcaption>Baranda de caño en la bajada de una escalera.</figcaption></figure>''',
    "Fabricación de escaleras metálicas", "Hola Tek-Met, necesito presupuesto de una escalera metálica. Altura a salvar: ___ m. La obra es en: ",
    gal=[("foto:escalera-estructura-planta", "Escalera metálica con baranda dentro de una estructura de acero en una planta", "Escalera en estructura de planta"),
         ("foto:baranda-plataforma", "Baranda de caño amarilla en el borde de una plataforma", "Baranda de plataforma"),
         ("foto:soporte-equipo", "Bastidor de caño con piso de metal desplegado", "Plataforma con piso de metal desplegado")],
    faq=[F_SINPLANO, F_ZONA], og_txt="Escaleras metálicas a medida",
    puntos=["Escaleras marineras con guardahombres", "Rectas, con baranda y descansos", "A la medida del lugar"])

ficha(E + "pasarelas-y-barandas/",
    "Pasarelas, plataformas, barandas y rejas metálicas – GBA | Tek-Met",
    "Pasarelas y plataformas metálicas, barandas y rejas fabricadas a medida en San Justo, La Matanza, para planta industrial y obra. Acero común o inoxidable. AMBA.",
    "Pasarelas, plataformas y barandas",
    "Pasarelas y plataformas para llegar a equipos, y barandas y rejas a la medida, para planta industrial o para obra.",
    "foto:baranda-plataforma", ("Baranda de plataforma", "Baranda de caño pintada en amarillo en el borde de una plataforma"), "Pasarelas y barandas",
    f'''<div><h2>Pasarelas y plataformas</h2>
<ul class="lista">
<li>Pasarelas para recorrer o acceder a equipos y techos.</li>
<li>Plataformas de trabajo y de mantenimiento, con su estructura de apoyo.</li>
<li>Con piso, rodapié y baranda según plano.</li>
</ul>
<h2>Barandas y rejas</h2>
<ul class="lista">
<li>Barandas de caño o de perfil para escaleras, pasarelas, bordes de losa y entrepisos.</li>
<li>Rejas y cerramientos parciales de herrería, a medida.</li>
</ul>
<div class="btns">{btn_wa("Consultar pasarelas o barandas", "Hola Tek-Met, necesito presupuesto de pasarela / plataforma / baranda. Metros aproximados: ___. La obra es en: ")}</div></div>
<figure>{foto("foto:marco-herreria", "Bastidor de reja de caño estructural en armado sobre la mesa del taller")}<figcaption>Bastidor de reja en armado, en el taller.</figcaption></figure>''',
    "Fabricación de pasarelas, plataformas y barandas metálicas", "Hola Tek-Met, necesito presupuesto de pasarela / plataforma / baranda. Metros aproximados: ___. La obra es en: ",
    faq=[F_INOX, F_SINPLANO, F_ZONA], og_txt="Pasarelas, plataformas y barandas",
    puntos=["Pasarelas y plataformas de trabajo", "Barandas y rejas a medida", "Para planta industrial y obra"])

ficha(E + "portones/",
    "Portones industriales corredizos, levadizos y suspendidos | Tek-Met",
    "Portones industriales corredizos y levadizos a medida, también suspendidos (no corren por el piso). Fabricados en San Justo, La Matanza, para naves y depósitos en AMBA.",
    "Portones industriales a medida",
    "Corredizos y levadizos, para naves, depósitos y accesos de planta. También suspendidos: la hoja cuelga de arriba y no corre por el piso.",
    DIB_CORREDIZO, ("Esquema · portón corredizo suspendido",), "Portones",
    f'''<div><h2>Corredizos, levadizos y suspendidos</h2>
<ul class="lista">
<li><strong>Corredizos:</strong> la hoja se desplaza al costado del vano.</li>
<li><strong>Suspendidos:</strong> corredizos que cuelgan de una guía superior. El piso queda libre, sin riel donde se junte tierra o se trabe la hoja.</li>
<li><strong>Levadizos:</strong> la hoja sube y queda arriba del vano.</li>
</ul>
<p>Para cotizar mandanos el ancho y el alto del vano, el espacio libre al costado (corredizo) o arriba (levadizo), y fotos de la abertura y de dónde apoyaría la guía.</p>
<div class="btns">{btn_wa("Consultar portones", "Hola Tek-Met, necesito presupuesto de un portón. Vano de ___ m de ancho por ___ m de alto. Corredizo / levadizo. La obra es en: ")}</div></div>
<figure class="dibujo-ficha">{DIB_LEVADIZO}</figure>''',
    "Fabricación de portones industriales", "Hola Tek-Met, necesito presupuesto de un portón. Vano de ___ m de ancho por ___ m de alto. Corredizo / levadizo. La obra es en: ",
    faq=[F_SINPLANO, F_ZONA], og_txt="Portones industriales a medida",
    puntos=["Corredizos y levadizos", "Suspendidos: no corren por el piso", "A la medida del vano"])

ficha(E + "soportes-para-equipos/",
    "Estructuras de soporte para equipos, tanques y máquinas | Tek-Met",
    "Bases, bastidores y estructuras de soporte para equipos, tanques y máquinas, fabricados a plano en San Justo, La Matanza. Soldados o abulonados. AMBA.",
    "Soportes y bastidores para equipos",
    "Bases, bastidores y estructuras para apoyar o levantar equipos, tanques y máquinas en la obra o en la planta.",
    "foto:soporte-equipo", ("Bastidor de soporte", "Bastidor de caño estructural con piso de metal desplegado, para soporte de equipo"), "Soportes para equipos",
    f'''<div><h2>Estructuras para apoyar equipos</h2>
<ul class="lista">
<li>Bases y bastidores para máquinas, motores y tableros.</li>
<li>Estructuras para levantar tanques y tolvas a la altura de trabajo.</li>
<li>Bastidores con piso o plataforma de acceso.</li>
<li>Soldados de una pieza o abulonados para armar en el lugar.</li>
</ul>
<p>Para cotizar mandanos el plano o las medidas del equipo, el peso aproximado y cómo se fija al piso.</p>
<div class="btns">{btn_wa("Consultar soportes", "Hola Tek-Met, necesito presupuesto de una estructura de soporte para un equipo. Medidas y peso: ___. La obra es en: ")}</div></div>
<figure>{foto("foto:bastidores-soporte", "Bastidores de caño estructural soldados, terminados en el taller")}<figcaption>Bastidores de caño estructural soldados.</figcaption></figure>''',
    "Fabricación de estructuras de soporte para equipos", "Hola Tek-Met, necesito presupuesto de una estructura de soporte para un equipo. Medidas y peso: ___. La obra es en: ",
    gal=[("foto:tanque-elevado-soporte", "Tanque de chapa levantado sobre una estructura de cuatro patas", "Estructura para tanque elevado"),
         ("foto:tolva-con-soporte", "Tolva de chapa sobre su estructura de patas", "Tolva sobre soporte"),
         ("foto:pieza-soldada-negra", "Pieza soldada de perfiles pintada de negro", "Pieza soldada")],
    faq=[F_INOX, F_SINPLANO], og_txt="Soportes y bastidores para equipos",
    puntos=["Bases y bastidores", "Torres para tanques y tolvas", "Soldados o abulonados"])

# ================================================================ RECIPIENTES Y PIEZAS INDUSTRIALES
R = "/recipientes-y-piezas-industriales/"
t = "Tanques, tolvas, recipientes y piezas de chapa a plano – GBA | Tek-Met"
d = "Tanques, tolvas y recipientes de chapa, piezas roladas y herrería bajo plano liviana, media y pesada, en acero común o inoxidable. Taller en San Justo, La Matanza."
FAQ_R = [("¿Hacen recipientes sometidos a presión?", "Sí, fabricamos recipientes sometidos a presión. Mandanos el plano con la presión y la temperatura de diseño y el código o la norma que pida el proyecto, y te confirmamos las condiciones de fabricación."),
         F_INOX, F_SINPLANO, F_PRECIO]
indice_r = ('<ul class="indice" style="margin-top:22px">' + "".join(f'<li><a href="{R}#{a}">{n}</a></li>' for a, n in
            [("tanques-y-tolvas", "Tanques y tolvas"), ("chapa-y-rolado", "Chapa y rolado"), ("herreria", "Herrería bajo plano"), ("mecanizado", "Mecanizado")]) + "</ul>")
cuerpo = hero("Línea 02 · Recipientes y piezas industriales", "Recipientes, tanques y piezas industriales a plano",
    "Tanques, tolvas y recipientes de chapa (también a presión), piezas roladas, herrería bajo plano y mecanizado (torneado y fresado) para plantas e industria, en acero común o inoxidable.",
    "foto:recipiente-conico", ("Recipiente de chapa", "Recipiente cilíndrico de chapa con techo cónico, recién soldado en el taller"),
    miga=[(None, "Recipientes y piezas industriales")], botones=btn_wa("Mandanos el plano", M_RECIP), extra=indice_r)
cuerpo += f'''<section class="sec blanca" id="tanques-y-tolvas">
<div class="cont ficha">
<div><p class="etiqueta">Tanques, tolvas y recipientes</p><h2>Tanques, tolvas y recipientes de chapa</h2>
<ul class="lista">
<li>Tanques y recipientes de chapa, cilíndricos o prismáticos.</li>
<li>Tolvas y fondos cónicos, con su estructura de apoyo.</li>
<li>Bocas, conexiones, tapas y refuerzos según plano.</li>
<li>Recipientes sometidos a presión: mandanos el plano con la presión y la temperatura de diseño, y la norma que pida el proyecto.</li>
</ul>
<div class="btns">{btn_wa("Consultar tanques o tolvas", M_RECIP)}</div></div>
<figure class="alta">{foto("foto:tanque-elevado-soporte", "Tanque de chapa con fondo de tolva sobre estructura de cuatro patas, en el taller")}<figcaption>Tanque con fondo de tolva sobre su estructura.</figcaption></figure>
</div>
</section>
<section class="sec" id="chapa-y-rolado">
<div class="cont ficha inv">
<div><p class="etiqueta">Chapa y rolado</p><h2>Piezas de chapa cilindradas, roladas y plegadas</h2>
<ul class="lista">
<li>Cilindros y virolas de chapa rolada.</li>
<li>Piezas de chapa plegada y soldada: campanas, carcasas, conductos, tapas.</li>
<li>Transiciones y piezas a medida según desarrollo del plano.</li>
</ul>
<div class="btns">{btn_wa("Consultar piezas de chapa", "Hola Tek-Met, necesito presupuesto de una pieza de chapa rolada / plegada. Les paso el plano. Es para: ")}</div></div>
<figure>{foto("foto:pieza-cilindrica-chapa", "Pieza cilíndrica de chapa con boca superior, soldada en el taller")}<figcaption>Pieza cilíndrica de chapa con boca soldada.</figcaption></figure>
</div>
</section>
<section class="sec blanca" id="herreria">
<div class="cont ficha">
<div><p class="etiqueta">Herrería bajo plano</p><h2>Herrería y estructuras soldadas bajo plano</h2>
<ul class="lista">
<li>Herrería liviana, media y pesada.</li>
<li>Estructuras soldadas y abulonadas.</li>
<li>Acero común y acero inoxidable.</li>
<li>Piezas únicas o series, según el plano que nos pases.</li>
</ul>
<p>Si la pieza va en una línea de producción o en una máquina, mandanos también una foto de dónde va montada: ayuda a no errarle a las cotas que importan.</p>
<div class="btns">{btn_wa("Mandanos el plano", M_RECIP)}</div></div>
<figure class="alta">{foto("foto:pieza-soldada-negra", "Pieza de acero soldada de perfiles y planchuelas, pintada de negro")}<figcaption>Pieza soldada de perfiles y planchuelas.</figcaption></figure>
</div>
</section>
<section class="sec" id="mecanizado">
<div class="cont">
<div><p class="etiqueta">Mecanizado</p><h2>Torneado y fresado de piezas</h2>
<ul class="lista">
<li>Torneado y fresado de piezas a plano.</li>
<li>Piezas sueltas o series, según el plano.</li>
<li>Ensambles: armamos el conjunto con piezas mecanizadas, soldadas y de chapa.</li>
<li>Servicio solo: trabajamos con el material que nos trae el cliente.</li>
</ul>
<div class="btns">{btn_wa("Consultar mecanizado", "Hola Tek-Met, necesito presupuesto de una pieza mecanizada (torneado / fresado). Les paso el plano. Es para: ")}</div></div>
</div>
</section>
<section class="sec blanca" id="mecanizado-trabajos">
<div class="cont"><div class="sec-tit"><p class="etiqueta">Trabajos del taller</p><h2>Mecanizado en el taller</h2></div>
<div class="galeria n5">{"".join(f'<figure class="gal{" ancha" if i == 0 else ""}">{foto(im, alt, sizes="(min-width: 900px) 25vw, 46vw")}<figcaption>{cap}</figcaption></figure>' for i, (im, alt, cap) in enumerate([
 ("foto:eje-terminado-eslingado", "Eje de acero con brida y chavetero, colgado de eslingas sobre una zorra hidráulica", "Eje con brida y chavetero"),
 ("foto:eje-aporte-soldadura", "Muñón de un eje con cordones de soldadura de aporte, montado en el torno", "Muñón con cordones de aporte"),
 ("foto:eje-torneado", "Muñón de un eje ya torneado, montado en el torno", "Muñón torneado a medida"),
 ("foto:eje-en-torno", "Eje con brida eslingado y montado en el torno, con el portaherramientas en primer plano", "Eje en el torno"),
 ("foto:fresadora-divisor", "Fresadora con cabezal divisor y plato de divisiones montado", "Fresadora con divisor"),
 ("foto:bujes-torneados", "Tres piezas cilíndricas con brida, torneadas y pintadas de negro", "Piezas torneadas con brida"),
 ("foto:calibre-pieza-torno", "Medición con compás de exteriores de una pieza montada en el torno", "Medición en el torno"),
 ("foto:cilindro-torneado-punto", "Cilindro de acero torneado, sostenido entre plato y punto en el torno", "Pieza torneada entre puntos"),
 ("foto:taladrado-torno", "Taladrado en el torno de una pieza cilíndrica, con viruta y refrigerante", "Taladrado en el torno")]))}</div></div>
</section>
{galeria([("foto:cilindro-rolado", "Cilindro de chapa rolada de gran diámetro sobre rodillos de giro", "Cilindro de chapa rolada"),
          ("foto:tolva-con-soporte", "Tolva de chapa con fondo cónico sobre estructura de patas", "Tolva sobre soporte"),
          ("foto:pieza-chapa-plegada", "Pieza de chapa plegada y soldada con techo piramidal", "Chapa plegada y soldada"),
          ("foto:tolva-chapa", "Pieza de chapa con techo a dos aguas y aberturas circulares", "Pieza de chapa a plano"),
          ("foto:recipiente-conico", "Recipiente de chapa con techo cónico", "Recipiente de chapa"),
          ("foto:helices-sinfin-y-canos", "Hélices de sinfín y tramos de caño con bridas apoyados en el piso del taller", "Hélices de sinfín y caños con bridas")],
         "Recipientes y piezas que salieron del taller", clase="sec")}
{como_pedir("Cómo pedir un recipiente o una pieza a plano")}
<section class="sec">
<div class="cont">
<div class="sec-tit"><h2>Preguntas sobre recipientes y piezas industriales</h2></div>
{faq_html(FAQ_R)}
</div>
</section>
{contacto()}'''
pagina(R, t, d, [negocio(), migas([("/", "Inicio"), (R, "Recipientes y piezas industriales")]),
                 servicio("Recipientes, tanques y piezas industriales a plano", "Fabricación de recipientes y piezas de chapa", d, R, "foto:recipiente-conico"),
                 faq_schema(FAQ_R)], cuerpo, "recipientes-y-piezas-industriales", "foto:recipiente-conico", "Recipientes, tanques y piezas industriales a plano")

# ================================================================ CÓMO TRABAJAMOS
C = "/como-trabajamos/"
t = "Cómo trabajamos: del plano a la obra | Tek-Met"
d = "Cómo se pide una estructura o pieza metálica a Tek-Met: qué mandar, cómo presupuestamos, fabricación en el taller de San Justo y entrega en AMBA."
cuerpo = hero("Cómo trabajamos", "Del plano a la obra",
    "Qué pasa desde que nos mandás el plano hasta que la pieza está en tu obra o en tu planta.",
    "foto:soldador-taller", ("Taller de San Justo", "Soldador trabajando de espaldas en una mesa del taller"), miga=[(None, "Cómo trabajamos")])
cuerpo += f'''<section class="sec blanca">
<div class="cont doble">
<div><p class="etiqueta">Paso a paso</p><h2>Cinco pasos, sin vueltas</h2>
<p>Si tenés dudas antes de pedir presupuesto, preguntá por WhatsApp: no hace falta tener todo definido.</p>
<div class="btns">{btn_wa("Mandanos el plano", M_PLANO)}</div></div>
<ol class="pasos">
<li><strong>La consulta</strong><span>Nos mandás el plano (PDF, DWG o foto), o un croquis con medidas y fotos del lugar, por WhatsApp o mail.</span></li>
<li><strong>Revisión</strong><span>Revisamos medidas, material, cantidades y terminación. Si algo no cierra o falta un dato, te preguntamos antes de cotizar.</span></li>
<li><strong>Presupuesto</strong><span>Te pasamos el presupuesto por escrito con lo que incluye y el plazo de fabricación.</span></li>
<li><strong>Fabricación</strong><span>Con el presupuesto aprobado, cortamos, armamos y soldamos en el taller de San Justo, según el plano.</span></li>
<li><strong>Entrega</strong><span>Retiro en el taller o entrega en obra en AMBA, como lo acordemos en el presupuesto.</span></li>
</ol>
</div>
</section>
<section class="sec">
<div class="cont ficha">
<div><p class="etiqueta">Antes de presupuestar</p><h2>Lo que conviene aclarar en la primera consulta</h2>
<p>Cada obra es distinta. Decinos desde el principio si tu proyecto necesita alguna de estas cosas, y te contestamos qué parte hacemos nosotros y cómo se resuelve el resto:</p>
<ul class="lista">
<li><strong>Medidas en obra:</strong> si hay que tomar o verificar medidas en el lugar.</li>
<li><strong>Cálculo:</strong> si la estructura tiene cálculo hecho o hay que hacerlo o verificarlo.</li>
<li><strong>Terminación:</strong> antióxido, pintura, galvanizado o la que pida el pliego.</li>
<li><strong>Material:</strong> ponemos el material nosotros o trabajamos con el que traés (servicio solo).</li>
<li><strong>Montaje:</strong> si la pieza se entrega para que la coloque tu gente o hay que montarla.</li>
</ul></div>
<figure>{foto("foto:viga-reticulada-detalle", "Detalle de uniones soldadas en una viga reticulada pintada")}<figcaption>Uniones soldadas en una viga reticulada.</figcaption></figure>
</div>
</section>
<section class="sec blanca">
<div class="cont doble">
<div><p class="etiqueta">Para presupuestar</p><h2>Qué mandarnos</h2><p>Con estos datos arrancamos.</p></div>
{QUE_MANDAR}
</div>
</section>
{contacto()}'''
pagina(C, t, d, [negocio(), migas([("/", "Inicio"), (C, "Cómo trabajamos")])], cuerpo, "como-trabajamos", "foto:soldador-taller", "Del plano a la obra")

# ================================================================ CONTACTO
K = "/contacto/"
t = "Contacto y presupuestos – Taller en San Justo, La Matanza | Tek-Met"
d = f"Pedí presupuesto de estructuras metálicas, recipientes y piezas a plano: WhatsApp {WA_VIS}, mail {EMAIL}. Taller en Mendoza 4053, San Justo, La Matanza."
cuerpo = hero_solo("Contacto", "Mandanos el plano y te pasamos presupuesto",
    f"Por WhatsApp o mail, con el plano, un croquis o fotos. Taller en San Justo, La Matanza; trabajos en {ZONA}.", "Contacto")
cuerpo += re.sub(r'<div class="sec-tit">.*?</div>\n', "", contacto(), count=1, flags=re.S).replace('<section class="sec oscuro" id="contacto">', '<section class="sec oscuro" id="contacto" style="padding-top:40px">')
cuerpo += f'''<section class="sec blanca">
<div class="cont doble">
<div><p class="etiqueta">Para presupuestar</p><h2>Qué conviene mandar</h2>
<p>No hace falta tener todo. Con el plano o un croquis con medidas ya podemos empezar a hablar.</p>
<p><a class="txt-link" href="{MAPS}" target="_blank" rel="noopener">Ver el taller en Google Maps</a></p></div>
{QUE_MANDAR}
</div>
</section>
<section class="sec"><div class="cont">{hermana()}</div></section>'''
pagina(K, t, d, [negocio(), migas([("/", "Inicio"), (K, "Contacto")])], cuerpo, "contacto", None, "Mandanos el plano y te pasamos presupuesto")

# ================================================================ 404
html404 = head("Página no encontrada | Tek-Met", "Esta página no existe.", "/404.html", [], "home", noindex=True) + cabecera("") + f'''<section class="hero solo plano"><div class="cont"><div>
<p class="etiqueta">Error 404</p><h1>Esta página no existe</h1>
<p class="bajada">Puede que la hayamos movido. Lo que buscás seguro está acá:</p>
<div class="btns"><a class="btn btn-amb" href="/">Ir al inicio</a>{btn_wa("Consultar por WhatsApp", M_CONSULTA)}</div>
</div></div></section><div class="borde-amb" aria-hidden="true"></div>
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

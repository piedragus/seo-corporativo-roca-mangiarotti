# Tek-Met: sitio estático (BORRADOR)

Sitio para **tekmet.com.ar**, la metalúrgica del grupo. Está hecho en HTML, CSS y JS propios, sin WordPress ni frameworks.
Tiene dos líneas de trabajo: **Estructuras para obra** y **Recipientes y piezas industriales**.
**No está publicado.** Todo se armó en local y no se tocó ningún servidor.

La arquitectura es la misma que la del sitio hermano `/home/aroca/armaduras-estatico/`: un generador en Python, `datos.js`, `.htaccess`, sitemap, robots, schema, OG y fotos WebP + JPG.
La identidad visual es propia:
- **Paleta:** azul pizarra `#10202c`, acero `#5f707d`, ámbar de señalización `#e0a526` y fondo `#f3f4f2`.
- **Tipografía:** IBM Plex Sans y IBM Plex Sans Condensed, con licencia OFL. Las woff2 están en el propio sitio.
- **Fondo de "plano":** cuadrícula en el hero y en las secciones oscuras.
- **Logotipo PROVISORIO:** la marca es un cuadrado con un perfil doble T, y al lado va "TEK-MET" con el guion en ámbar. El texto está pasado a trazos. Es un placeholder hasta que haya un logo definitivo.

## Estructura

```
index.html                                   Home: hero a sangre con foto real, las 2 líneas, galería, cómo se pide,
                                             qué mandar, FAQ (6), link a Armaduras Roca, contacto
estructuras-metalicas/                       Hub de la línea 1: tarjetas de producto, soldadas/abulonadas, "lo que no hacemos", FAQ
  columnas-y-vigas/                          Ficha + galería (5 fotos)
  escaleras/                                 Ficha + galería (3)
  pasarelas-y-barandas/                      Ficha
  portones/                                  Ficha con dibujos propios (no hay fotos de portones)
  soportes-para-equipos/                     Ficha + galería (3)
recipientes-y-piezas-industriales/           Línea 2: tanques y tolvas, chapa y rolado, herrería bajo plano (anclas #), galería, FAQ
como-trabajamos/                             Del plano a la obra: 5 pasos + "lo que conviene aclarar" (medidas, cálculo, terminación, montaje)
contacto/                                    Datos, qué mandar, mapa
404.html
css/estilo.css                               Todo el estilo, mobile first
js/datos.js                                  << EL ARCHIVO QUE SE EDITA: contacto, horario, zona, GA4, coordenadas
js/main.js                                   Menú, links de WhatsApp, botón flotante
fonts/                                       IBM Plex Sans 400/600 y Plex Sans Condensed 600/700 (woff2, subset latin)
img/logo-tekmet*.svg                         Logo provisorio (texto en trazos)
img/fotos/                                   Fotos reales: WebP + JPG en 1600/1200/800/480 px, sin EXIF y sin la fecha impresa
img/og/                                      Una imagen para redes por página (1200×630)
img/icono-512.png, favicon.ico, favicon.svg, apple-touch-icon.png, robots.txt, sitemap.xml, .htaccess
_build/                                      Generadores. NO se sube (el .htaccess igual lo bloquea)
  generar.py                                 Textos y páginas
  fotos.py                                   Recortes y variantes de las fotos
  exportar_immich.py + fuentes-fotos.json    De dónde sale cada foto (assetId de Immich) y cómo se exporta sin EXIF
  logo.py, iconos.py, og.py                  Logo, favicons e imágenes OG
  fuentes/                                   TTF de IBM Plex (OFL), usados solo para el logo
```

## Cómo editar

- **Contacto, horario, zona, Analytics y coordenadas:** se cambian en `js/datos.js`. Después hay que correr `python3 -I _build/generar.py` para actualizar también el HTML base y el schema.
  - `horario: ""` deja el horario oculto, tanto en la web como en el schema. Cuando lo confirmen, cargar por ejemplo `"Lunes a viernes de 8 a 17"`.
  - `geo: null`. Cuando estén las coordenadas, cargar `geo: { lat: -34.xxx, lon: -58.xxx }`.
  - `ga4: null`. Todavía no hay una propiedad de Analytics para Tek-Met.
- **Textos y páginas:** se editan en `_build/generar.py`. Cada página tiene su bloque, marcado con `# ====`.
  - Las tarjetas de productos están en la lista `PRODUCTOS`. De ahí salen también el menú del pie y los "También fabricamos".
  - Cada página manda su propio mensaje de WhatsApp (`M_PLANO`, `M_RECIP` y los mensajes de cada ficha).
- **Precios:** no hay, por decisión. No agregar.
- **Fotos nuevas:**
  1. Agregarlas en `_build/fuentes-fotos.json` con un nombre y su assetId de Immich.
  2. Correr `python3 -I _build/exportar_immich.py`. Escribe en `/home/aroca/tekmet-fotos/` sin EXIF.
  3. Si hace falta recortar la fecha impresa o una persona, agregar el recorte en `RECORTE` dentro de `_build/fotos.py`.
  4. Correr `python3 -I _build/fotos.py /home/aroca/tekmet-fotos`.
  5. Usarlas como `"foto:<nombre>"` en `generar.py`. El parámetro `pos="50% 10%"` elige qué parte queda visible al recortar.
- **Logo:** se genera con `~/venvs/cad/bin/python _build/logo.py`, que necesita fontTools. Ese script escribe también `favicon.svg`. Después correr `python3 -I _build/iconos.py`.

Orden completo para regenerar todo:

```
python3 -I _build/exportar_immich.py          # solo si cambian las fotos (necesita sudo -n y docker)
python3 -I _build/fotos.py /home/aroca/tekmet-fotos
~/venvs/cad/bin/python _build/logo.py && python3 -I _build/iconos.py
python3 -I _build/generar.py
python3 -m http.server 8766 --bind 127.0.0.1 &   # y después:
python3 -I _build/og.py
```

## Probar local

```
cd /home/aroca/tekmet-estatico && python3 -m http.server 8766 --bind 127.0.0.1
```
Abrir http://127.0.0.1:8766/. Las redirecciones y el 404 propio solo andan en Apache.

Las capturas están en `/home/aroca/tekmet-capturas/`. Hay una por página, `<pagina>-desktop.png` a 1300 px y `<pagina>-mobile.png` a 390 px, más los trozos `-tN.jpg` para leerlas.
Se revisaron todas. Antes de cerrar se corrigieron tres cosas: los títulos invisibles de las tarjetas sobre fondo oscuro, la galería de 3 fotos y el encuadre del tanque en la home.
También se verificó que el JSON-LD sea válido, que no haya enlaces internos rotos y que ninguna foto tenga EXIF.

## Fotos usadas

Son 22 fotos reales de la biblioteca Immich, elegidas con hojas de contacto. No hay fotos de stock ni de IA.
- Ninguna sale de `/home/aroca/armaduras-fotos` y no se usan las del 2026-06-05 que ya tiene Armaduras.
- **Hero de la home:** vigas reticuladas pintadas en gris, del 2026-08-05.
- **Recortes:** se recortó la fecha impresa de las fotos del celular, el almanaque colgado en la puerta (`marco-herreria`) y a la persona de `pieza-cilindrica-chapa`.
- **Descartadas:** la viga azul de 2025-10-21, porque tenía una cara visible y carteles de terceros, y el tanque vertical azul, porque parece el pulmón de aire del propio taller.
- Las fotos de una estructura en una casa (2026-10-03) quedaron afuera porque son de una vivienda.

La lista con el assetId de cada foto está en `_build/fuentes-fotos.json`.

## Preguntas para Agustín (lo que no se inventó)

En la web no hay ningún dato inventado. Los textos que necesitaban uno de estos datos se redactaron sin él.

**Servicios a confirmar.** Hoy figuran solo como "decinos si lo necesitás" en /como-trabajamos/:
1. **Montaje en obra:** ¿lo hacen? ¿En toda el AMBA?
2. **Cálculo estructural:** ¿hacen cálculo o verificación? ¿Con firma de profesional matriculado?
3. **Pintura y terminación:** ¿antióxido, esmalte, epoxi? ¿Galvanizado tercerizado? Las vigas grises de las fotos sugieren que pintan, pero no se afirma.
4. **Relevamiento de medidas en obra:** ¿van a medir? ¿Con costo?
5. **Ingeniería o planos de taller:** ¿desarrollan el plano de fabricación desde un croquis?
6. **Entrega en obra:** ¿con flete propio? ¿Con costo? Hoy dice "a coordinar en el presupuesto".
7. **Recipientes sometidos a presión:** figuran en ARQUITECTURA-TEKMET.md. En la web solo dice "consultanos con el plano y la especificación".
   ¿Qué norma o habilitación tienen? ¿Hacen prueba hidráulica? Sin eso, conviene no prometer más.

**Capacidades y datos técnicos.** No figura nada de esto:
8. Espesores máximos de chapa que cortan, pliegan y rolan, diámetros de rolado y largo máximo de pieza.
9. Procesos de soldadura (MIG, TIG, electrodo) y soldadores calificados u homologados.
10. Certificaciones o normas (CIRSOC 301, IRAM, ISO 9001) y si entregan certificados de material.
11. Plazos típicos de fabricación y tiempo de respuesta del presupuesto.
12. Peso o tamaño máximo que pueden mover en el taller (puente grúa, autoelevador).

**Datos de la empresa:**
13. **Horario:** Armaduras tiene confirmado de lunes a viernes de 8 a 17 en el mismo taller. ¿Vale también para Tek-Met?
14. **Código postal:** B1754 se tomó como el de San Justo (igual que en Armaduras). Hay que verificar el CPA.
15. **Mail:** queda aroca@rocaingenieria.com.ar, como se pidió. ¿Crear ventas@tekmet.com.ar (o un alias)?
16. **Razón social:** ¿"Tekton Metalúrgica" va en el pie o en el schema? Hoy no figura.
17. **Relación con el grupo:** el roadmap pide no usar "Roca" en el nombre. Hoy el pie dice "Empresas del grupo: Roca Ingeniería · Línea Magna · Armaduras Roca", con links.
    ¿Se deja así? ¿Se agrega `parentOrganization` o `sameAs` en el schema?
18. **Obra civil:** galpones, cabreadas y cerramientos aparecen como "lo hace otra empresa del grupo", sin nombre.
    ¿Se nombra a Tekton Construcciones? ¿Tiene dominio?
19. **Alcance:** el pedido decía "proyectos de ingeniería completos que deriva Armaduras". ARQUITECTURA-TEKMET.md excluye galpones y naves completas, y la web sigue ese archivo.
    Si Tek-Met sí toma proyectos completos de estructura (sin la obra civil), hay que ajustar el texto del hub.
20. **Perfil de Google Business** para Tek-Met: ¿crearlo con Mendoza 4053? Después cargar `geo` y `sameAs`.

**Fotos a confirmar o que faltan:**
21. Confirmar que son trabajos propios, y que se pueden mostrar, `escalera-estructura-planta` (planta industrial, 2024-09-18), `cilindro-rolado` (nave grande, 2024-07-13) y `baranda-escalera` / `baranda-plataforma` (2024-03-12).
22. `columna-reticulada-colocada` (2026-08-27) muestra una columna junto a un portón de chapa. Si el portón es de ustedes, puede ilustrar la página de portones.
23. **Faltan fotos de:** portones (hoy hay un dibujo), pasarelas armadas, escaleras rectas terminadas, piezas de acero inoxidable y obras con la estructura ya colocada.
24. **Logo definitivo:** el actual es provisorio.

## Despliegue (NO ejecutado)

Según el buzón, tekmet.com.ar ya está registrado con DNS de LatinCloud. El ticket WFD-FVQQX-061 pregunta si se puede sumar como sitio en la misma cuenta.
1. Esperar la respuesta del ticket y crear el sitio tekmet.com.ar en el panel de LatinCloud, con su certificado SSL.
2. Subir el contenido de esta carpeta **sin** `_build/` ni `LEEME.md`: `rsync -av --exclude _build --exclude LEEME.md ./ <destino>/`. El dominio es nuevo, así que el `.htaccess` va tal cual.
3. Probar:
   - `/`, cada página, `/estructuras` → `/estructuras-metalicas/` y una URL inexistente → 404 propio;
   - en el celular, el menú y los botones de WhatsApp (que abran con el mensaje de cada página);
   - que `/_build/` dé 403.
4. Si el hosting no fuerza HTTPS, descomentar el bloque http→https del `.htaccess` y probar que no haga bucle.
5. Search Console:
   - dar de alta la propiedad;
   - enviar `sitemap.xml`;
   - pedir la indexación de la home, `/estructuras-metalicas/` y `/recipientes-y-piezas-industriales/`.
6. **Interlinking (otro paso, en otros sitios):**
   - en Armaduras Roca, cambiar la constante `TEK` de `generar.py` por el link a https://tekmet.com.ar y cambiar el 301 de `/metalurgica/`;
   - en Roca Ingeniería, sumar Tek-Met al desplegable "Grupo Roca".

# Armaduras Roca: sitio estático v2 (BORRADOR)

Este sitio reemplaza en HTML, CSS y JS al WordPress de armadurasroca.com.ar. Como no usa PHP ni base de datos, no ocupa memoria PHP del hosting.
El eje comercial es el **hierro cortado y doblado a medida**: estribos, hierro doblado según planilla y columnas armadas.
**No está publicado.** Todo se armó en local; del servidor de producción solo se leyó.

La v2 aplica la crítica de ROCA SOFT (31 puntos), la revisión de Gemini y los datos que confirmó Agustín. Ver "Cambios de la v2" al final.

## Estructura

```
index.html                     Home: hero (2 botones + teléfono + mail), qué hacemos (3 tarjetas con foto real), cómo pedir,
                               calculadora, FAQ (6), contacto
corte-y-doblado-de-hierro/     Página principal del servicio: qué se corta y dobla, planilla, cómo pedir, calculadora, FAQ
estribos/                      Estribos del 6 al 16, con calculadora (URL vieja, se conserva)
armaduras/                     Columnas armadas, reticuladas y de alma llena; galería (URL vieja, se conserva)
mallas-especiales/             Mallas a medida (dibujo, sin foto)
armadura-redonda/              Aros y espirales, con calculadora (dibujo, sin foto)
andamios/                      Andamios de fabricación propia (indexable, sin medidas)
peso-del-hierro/               Tabla kg/m y kg por barra de 12 m (Ø6 a Ø16) + fórmula d²/162
planilla-de-doblado/           Planilla modelo + cómo se calcula el largo de un estribo
descargas/                     planilla-de-doblado-modelo.xlsx (con fórmulas) y .csv
404.html
css/estilo.css                 Todo el estilo (propio, sin frameworks)
js/datos.js                    << EL ARCHIVO QUE SE EDITA: contacto, horario, zona, MercadoLibre, GA4, geo, diámetros y ganchos
js/main.js                     Menú, WhatsApp, calculadora
fonts/                         Barlow 400/700 y Barlow Condensed 700/800 (woff2 locales)
img/                           Logos (texto pasado a curvas), íconos
img/fotos/                     Fotos reales: WebP + JPG en 1600/1200/800/480 px (sin EXIF, sin la fecha impresa)
img/og/                        Una imagen para redes por página
favicon.ico, favicon.svg, apple-touch-icon.png, robots.txt, sitemap.xml, .htaccess
_build/                        Generadores. NO se sube (el .htaccess igual lo bloquea)
```

## Cómo editar

- **Contacto, horario, zona, MercadoLibre, Analytics y coordenadas:** en `js/datos.js`.
  Después de editarlo, correr `python3 -I _build/generar.py` para que también se actualicen el HTML base y los datos estructurados para Google.
  - `mercadolibre_url: null` deja oculto el botón amarillo "Comprá en MercadoLibre". Si se carga una URL, el botón aparece en todo el sitio.
  - `geo: null`: cuando estén las coordenadas del taller (por ejemplo, las del perfil de Google Business), cargar `geo: { lat: -34.xxx, lon: -58.xxx }` y regenerar.
  - `ga4`: con `null` se saca Analytics. Se carga sin pedir consentimiento (en Argentina se puede).
- **Precios:** no hay, por decisión comercial. La calculadora da largo y kilos y arma el pedido de presupuesto.
- **Textos y páginas:** están en `_build/generar.py`. Después de editarlos, regenerar con `python3 -I _build/generar.py`.
- **Planilla modelo:** se genera con `<python con openpyxl> _build/planilla.py`, después de `generar.py`.
- **Imágenes para redes:** se generan con `python3 -I _build/og.py`. Necesita el servidor local en el puerto 8765.
- **Logo:** se genera con `<python con fonttools> _build/logo.py`. El texto queda en curvas, con la fuente Liberation Sans Bold.
- **Fotos nuevas:**
  1. Agregar el nombre en `USAR` de `_build/fotos.py`.
  2. Correr `python3 -I _build/fotos.py /home/aroca/armaduras-fotos`.
  3. Usarlas como `"foto:<nombre>"` en `generar.py`.
  El generador lee el ancho real de cada archivo para el `srcset`.

Orden completo para regenerar todo:

```
python3 -I _build/fotos.py /home/aroca/armaduras-fotos
python3 -I _build/generar.py
/tmp/.../venv/bin/python _build/planilla.py
python3 -m http.server 8765 &   # y después:
python3 -I _build/og.py
```

## Calculadora (fórmulas)

d = diámetro del hierro. Las medidas del estribo son **exteriores** (de afuera a afuera del hierro).

- **Radio del doblez sobre el eje:** R = (mandril/2 + d/2) = 2,5·d, con mandril 4d. Es el mínimo del CIRSOC 201-25 para estribos, Tabla 25.3.2.
- **Tramo recto de cada gancho:** G = max(6·d; 75 mm). Es la misma tabla, para 135° y 90°. La opción de 10d se sacó.

| Forma | Largo de corte |
|---|---|
| Rectangular / cuadrado, con ganchos | 2a + 2b − 8R + 3·(π/2)·R + Σ(θ·R + G), con a = A − d, b = B − d |
| Ídem, en neto | ganchos a 135°: 2a + 2b + 2G + 1,425·R · ganchos a 90°: 2a + 2b + 2G − 0,15·R |
| Rectangular / cuadrado, soldado | 2a + 2b − 8R + 2π·R |
| Aro | π·(D − d) + Σ(θ·R + G) · soldado: π·(D − d) |
| Espiral | vueltas = H/p (+ 1,5 por punta si se tilda anclaje) · L = vueltas·√((π(D − d))² + p²) |
| Traba (A entre caras exteriores de las barras que abraza) | A + d − 2R + Σ(θ·R + G) · barra recta: A |

- **Modo columna/viga:** el estribo se calcula como la medida del elemento − 2 × recubrimiento. El recubrimiento viene en 2 cm y el cliente lo puede cambiar. En la traba se restan además 2·d.
- **Cantidad por elemento:** n = ⌊largo ÷ separación⌋ + 1 por elemento, multiplicado por la cantidad de elementos.
- **Redondeo y kilos:** el largo se redondea al cm para arriba. Kilos = largo (m) × cantidad × kg/m.
- **Pesos por metro:** 6: 0,222 · 8: 0,395 · 10: 0,617 · 12: 0,888 · 16: 1,578.
  El de 16 lo calculé yo (0,00617·d²); hay que verificarlo contra la tabla del proveedor de hierro.
- **"Sin ganchos":** solo existe como "soldado" (estribo y aro) o como "barra recta" (traba).
- **Pedido:** se puede editar y quitar cada ítem. Muestra un resumen de kilos por diámetro y tiene botones para copiar el pedido y para mandarlo por WhatsApp.

Casos verificados en el navegador contra la cuenta a mano:
- 20×30 Ø8 135°: **115 cm** (coincide con lo que calculó ROCA SOFT). 100 u. = 45,4 kg.
- 15×15 Ø6 135°: 75 cm · 25×60 Ø12 135°: 185 cm · 20×30 Ø8 90°: 112 cm · 20×30 Ø8 soldado: 94 cm.
- Columna 20×20, recubrimiento 2 cm, Ø6: estribo de 16×16 → 79 cm. Columnas de 300 cm con estribos cada 15 cm, 8 columnas → 168 u., 29,5 kg.
- Aro de Ø30 Ø8 135°: 117 cm · espiral de Ø40 Ø8, paso 10, largo 300, con anclaje: 33 vueltas → 40,78 m por espiral.
- Traba de 20 Ø6, 135° + 90°: 39 cm · 30×40 Ø16 135°: 159 cm · el decimal con coma ("20,5") funciona.

## Mapa de URLs: vieja → nueva

| URL vieja | Qué pasa |
|---|---|
| `/` (WordPress "Inicio", slug `inicio-wp`) | Nueva home. `/inicio-wp/` → 301 a `/` |
| `/estribos/` | Se conserva |
| `/armaduras/` | Se conserva: ahora es la página de columnas armadas y armaduras |
| `/armaduras-de-hierro-para-hormigon-armado/` | 301 → `/armaduras/` |
| `/piezas-a-medida/` | 301 → `/corte-y-doblado-de-hierro/` |
| `/metalurgica/` | **301 → `/corte-y-doblado-de-hierro/`** (en la v1 era un aviso; Tek-Met todavía no tiene sitio) |
| `/shop/`, `/cart/`, `/checkout/`, `/my-account/`, `/product/…` | 301 → `/#productos` |
| `/refund_returns/`, `/feed/`, `/category/…`, `?p=`, `?page_id=` | 301 → `/` |
| `/wp-sitemap.xml`, `/sitemap_index.xml` | 301 → `/sitemap.xml` |
| `/wp-admin`, `/wp-login.php`, `/xmlrpc.php`, `/wp-content/…` | 410 |
| `estribos.html`, `armaduras.html`, `metalurgica.html`, `piezas-a-medida.html` (estático viejo) | 301 a la página nueva |

Páginas nuevas: `/corte-y-doblado-de-hierro/`, `/mallas-especiales/`, `/armadura-redonda/`, `/andamios/`, `/peso-del-hierro/` y `/planilla-de-doblado/`.

## Datos para Google (schema)

- **Todas las páginas:** `HomeAndConstructionBusiness` con dirección, `postalCode` B1754, `hasMap` (link de Google Maps), `areaServed` (CABA y GBA), horario de lunes a viernes de 8 a 17 (confirmado) y `parentOrganization` Roca Ingeniería. El `geo` se agrega solo cuando se cargue en `datos.js`.
- **Fichas:** `Service` en lugar de `Product`, para que Search Console no marque la falta de `offers`. Llevan `BreadcrumbList`.
- **FAQPage:** incluye todas las preguntas que se ven en cada página (home, corte, estribos).

## Lo que sigue pendiente (preguntas para Agustín)

Confirmado por Agustín y ya cargado: horario de lunes a viernes de 8 a 17; material propio o del cliente (a fasón); entrega atada y rotulada por posición; no venden barras enteras (solo figura en un FAQ de /corte/). Fotos nuevas del 13/12 cargadas: armadura redonda (foto principal y tarjeta en la home), columnas reticuladas (3, sección en /armaduras/), alma llena con reticuladas y dos de soldadura (galería de /armaduras/; el soldador tiene la cara tapada por la máscara).

En la web no queda ningún [DATO A CONFIRMAR] visible: los bloques que dependían de esos datos se sacaron o se redactaron sin el dato.

1. **Mandril de doblado real de la máquina:** la calculadora usa 4d, el mínimo de la norma. Si usan otro, se cambia `mandril_d` en `datos.js`.
2. **Tiempo de respuesta del presupuesto** (por ejemplo, "en el día hábil"): solo si es real.
3. **Columnas:** confirmar el nombre que usa el taller ("columnas armadas", "electrosoldadas", "columnetas"). Por ahora se usa "columnas armadas". También qué son exactamente las "reticuladas" y las "de alma llena", para describirlas mejor.
4. **Perfil de Google Business de Armaduras Roca:** crearlo o reclamarlo con la dirección de Mendoza 4053. Después, cargar su URL en `sameAs` (pedirlo) y las coordenadas en `geo`.
5. **Código postal B1754:** se tomó como el de San Justo. Verificar el CPA exacto.
6. **Peso del Ø16 (1,578 kg/m):** verificar contra la tabla del proveedor.
7. **Tek-Met:** va como texto, sin link. Cuando exista tekmet.com.ar, poner el link (constante `TEK` en `generar.py`).
8. **Fotos que faltan** para estribos sueltos apilados por medida, mallas y andamios. Hasta tenerlas, esas páginas usan un dibujo técnico propio (en la home las tarjetas son solo las que tienen foto real). Armadura redonda y columnas reticuladas/alma llena ya tienen fotos reales (13/12).
9. **Mail:** queda aroca@rocaingenieria.com.ar, como pidió Agustín. ventas@armadurasroca.com.ar quedaría mejor para una marca aparte, pero es decisión suya.

## Despliegue (NO ejecutado)

1. Backup del WordPress: `public/` + base de datos (`wp db export`) en `/www/rocaingenieria.com.ar/backups-armaduras/AAAAMMDD/`.
2. Mover el WordPress fuera de `public/` (por ejemplo, a `public-wp-AAAAMMDD/`) para poder volver atrás.
3. Subir el contenido de esta carpeta **sin** `_build/` ni `LEEME.md`: `rsync -av --exclude _build --exclude LEEME.md ./ destino/`.
   El `.htaccess` hay que fusionarlo con el del hosting, no pisarlo.
4. Probar:
   - `/`, cada página, `/shop/` → `/#productos`, `/metalurgica/` → `/corte-y-doblado-de-hierro/` y una URL inexistente → 404 propio;
   - la descarga del `.xlsx`;
   - en el celular, la calculadora y los botones de WhatsApp.
5. Si el hosting no fuerza HTTPS, descomentar el bloque http→https del `.htaccess` y probar que no haga bucle.
6. En Search Console, enviar el sitemap y pedir la indexación de la home, `/corte-y-doblado-de-hierro/`, `/estribos/` y `/peso-del-hierro/`.
7. Verificar que ya no corra el mu-plugin `roca-grupo`: la franja del grupo ahora está en el pie del estático.

## Probar local

```
cd /home/aroca/armaduras-estatico && python3 -m http.server 8765
```
Abrir http://127.0.0.1:8765/. Las redirecciones y el 404 propio solo andan en Apache. La prueba de la calculadora está en `/_build/test-calc.html`.

## Cambios de la v2

- **Críticos:**
  - En la home solo quedan las tarjetas con foto real (3); el resto va como links en "También". Las páginas sin foto usan un dibujo técnico, sin el recuadro "FOTO PENDIENTE".
  - Tek-Met va sin link.
  - Andamios: primero quedó en noindex. Cuando Agustín confirmó que los fabrican, volvió a ser indexable, con texto sin medidas.
  - Calculadora: rótulo «Medida del ESTRIBO», modo columna/viga con recubrimiento y botón «Pedir presupuesto».
- **Conversión:**
  - Hero con dos botones (planilla o plano / pedir estribos), teléfono con `tel:` y, en desktop, el mail.
  - Cada página manda su propio mensaje de WhatsApp.
  - El botón flotante es redondo y se esconde sobre el hero y sobre la calculadora.
  - "Presupuesto" aparece en los pasos y en los CTA.
- **Textos:**
  - "Qué hacemos / Hierro elaborado para obra".
  - Se sacaron "Ferretería técnica" y "Sin vueltas", y también la sección "Por qué" de la home.
  - Léxico de obra ("hierro del 8").
  - Se usan los datos confirmados: AMBA, envío con costo, retiro, plazo y mínimo a convenir, corte con sierra sin fin, doblado hasta Ø16, ADN 420 y liso, armado de planilla desde el plano, "la medida que necesites".
- **Calculadora:**
  - Dobleces reales (135° +1,425R), sin la opción de 10d, soldado y barra recta.
  - Aro y espiral por separado; traba con 135° + 90°.
  - Cantidad por elemento, resumen por diámetro, editar ítem, copiar pedido.
  - `inputmode=decimal`, botones de 44 px, mini barra con el resultado en mobile y resultado fijo al costado en desktop.
- **SEO:**
  - Titles con La Matanza, San Justo y GBA; home y /corte/ diferenciadas.
  - H2 con palabra clave, `Service` en lugar de `Product`, LocalBusiness completo, FAQPage sincronizado y una og:image por página.
  - Páginas nuevas de peso del hierro y de planilla modelo; enlaces internos; "Estribos" en el menú.
  - Sitemap sin `priority`, con `lastmod` de la fecha de generación.
- **Velocidad y visual:**
  - Variantes de 1200 y 480 px, `srcset` con el ancho real de cada archivo, `sizes` de 92vw.
  - Se sacó Barlow 600.
  - Tarjetas en 4:3 y ninguna foto repetida tres veces.
  - Logo con el texto en curvas y el lema «CORTE Y DOBLADO DE HIERRO» (en el header, sin lema).
  - Fotos recortadas sin la fecha.
  - En mobile, los botones del hero ocupan todo el ancho.

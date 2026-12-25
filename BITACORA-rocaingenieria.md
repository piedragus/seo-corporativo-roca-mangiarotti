# Bitácora técnica — rocaingenieria.com.ar

Este repo ya tenía las herramientas SEO de rocaingenieria.com.ar (`woo_content_generator.py`, `link_auditor.py`) y el roadmap del grupo, así que los scripts del servidor quedan acá, en `tools/`. El modelo que se siguió fue la ronda SEO de Línea Magna del mismo día (`piedragus/linea-magna`, commits 395e4a0 y 5c31e8e).

## 2026-11-24 — Visibilidad en Google (pedido de Agustín: "hacer todo lo posible sin que tenga que intervenir")

Objetivo de negocio: vender mucha granalla de acero (esférica y angular).
Reglas que se respetaron:
- precio USD 1,35/kg + IVA, con entrega en AMBA o por el transporte del cliente;
- nada de tramos de descuento, solo "consultá descuentos por volumen";
- nunca se menciona la granalla angular tipo E;
- no se inventaron calibres ni datos;
- no se tocaron precios, stock, usuarios ni credenciales.

### Backup y cómo revertir

Todo está en `/www/rocaingenieria.com.ar/backups-roca/20261124/`, fuera de `htdocs` y con permisos 700.

| Archivo | Qué es |
|---|---|
| `db-antes.sql.gz` | Dump completo de la base antes de tocar nada (`wp db export --ssl=0`). |
| `htaccess.bak`, `robots.txt.bak`, `llms.txt.bak` | Originales. |
| `mu-plugins-antes/` | Copia de los mu-plugins que ya había. |
| `seo_backup.json` | Valores anteriores de todo lo que tocó `seo_roca_20261124.php`: metas, contenido, descripciones de categoría, ALT, opciones de Yoast y widgets. |
| `links_backup.json` | Contenido anterior de los 3 posts/layouts tocados por `links_redireccion_20261124.php`. |
| `borradores.json` | IDs de los borradores creados. |
| `mu-plugins-nuevos/` | Copia de los mu-plugins nuevos. |

Para revertir, parado en `/www/rocaingenieria.com.ar/htdocs`:

1. **Base de datos (metas, textos, ALT, Yoast, widgets):** `wp eval-file ../backups-roca/20261124/revertir_seo_roca_20261124.php aplicar`. Sin `aplicar` solo simula.
2. **Links:** restaurar `post_content` de los IDs de `links_backup.json`. Son 25861, la plantilla de producto de Divi; 26723; y 26773.
3. **mu-plugins:** borrar `wp-content/mu-plugins/roca-seo-schema.php`, `roca-seo-locale.php`, `roca-velocidad.php`, `roca-velocidad-header.php` y `roca-feed-google.php`. Ojo, tardan 1 o 2 minutos en dejar de verse en todos los nodos.
4. **.htaccess:** `cp ../backups-roca/20261124/htaccess.bak .htaccess`. También se puede borrar solo el bloque `# BEGIN Roca SEO … # END Roca SEO`.
5. **llms.txt:** `cp ../backups-roca/20261124/llms.txt.bak llms.txt`.
6. **IndexNow:** borrar `38879130abf5195006ae8fc21ed981e2.txt`.
7. **Borradores:** `wp post delete 26985 26986`.
8. Purgar WP Rocket y la caché de Divi (`ET_Core_PageResource::remove_static_resources('all','all',true)`).

### 1. Velocidad

La API de PageSpeed no se usó: la cuota suele estar agotada. Se midió con Lighthouse 12 local en celular simulado, 2 corridas por página. Las mediciones de laboratorio varían entre corridas.

**Diagnóstico:**
- WP Rocket ya estaba bien configurado: minify, defer, delay JS, RUCSS, lazyload y precarga. Las páginas cacheadas responden en unos 0,06 s y las no cacheadas en 4 a 7 s.
- El problema grave era el **CLS (salto de contenido), de 0,96 a 1,08** en `/granalla-de-acero/`, en la ficha de granalla y en categorías. Lo normal es menos de 0,1.
- **Causa:** el "Critical CSS" de Divi mandaba al pie de la página el CSS del encabezado del Theme Builder. Ese CSS es el que lo oculta en el celular y le da `margin-top`. Al cargar tarde, todo el contenido saltaba.

**Cambios:**
- **`roca-velocidad.php`:**
  - `et_pb_critical_css_enabled` en false, sin tocar la base; el CSS deja de quedar "diferido";
  - el logo del encabezado queda fuera del lazyload de WP Rocket. En la ficha de producto era el LCP y se cargaba en diferido.
  - Solo con esto el CSS seguía impreso al final del `<body>`, porque Divi tiene "Static CSS File Generation" en off. El CLS bajó apenas, de 0,96 a 0,81.
- **`roca-velocidad-header.php`:** copia en el `<head>` las reglas `*_tb_header` del encabezado del Theme Builder (layout 773). La copia sale de ese bloque de CSS del pie con un script de Python que separa las reglas, incluidas las de `@media`, y guarda solo las que tienen `_tb_header` en el selector.
  - Las reglas de Divi siguen saliendo al final y, como son iguales y posteriores, el resultado final no cambia: solo se evita el salto.
  - **Si alguien edita el encabezado en Divi**, hay que regenerar la copia o borrar el archivo. Si queda vieja, solo afecta el primer pintado.
- **Se probó y se descartó** forzar "Static CSS File Generation" en on (`roca-velocidad-css.php`, por filtro, sin tocar la base). Divi regeneró `et-cache/global/et-divi-customizer-global.min.css` incompleto: 237 bytes contra 9,2 KB inline. Las páginas regeneradas en ese rato perdieron el CSS del personalizador y, por ejemplo, apareció el sidebar "Categorías" en `/granalla-de-acero/`.
  - Se borró a los 4 minutos (00:46 a 00:50 UTC) y se limpiaron las cachés de Divi y de WP Rocket. Se verificó con captura que la página volvió a verse como antes.
  - No reintentar sin revisar primero por qué Divi genera mal ese archivo en este hosting.

**Lighthouse móvil:** ver la tabla "Mediciones" al final.

### 2. Redirecciones, 404, sitemap y robots

**.htaccess:** se agregó un bloque propio `# BEGIN Roca SEO` arriba del de WP Rocket. WP Rocket no lo pisa.
- `https://www.` → `https://` sin www lo hace ahora Apache, en 0,1 s. Antes lo hacía WordPress y tardaba 6 s.
- `http://www.` hace 2 saltos: el 308 del proxy de LatinCloud y después el 301. No se puede bajar a uno desde el sitio.
- Las URLs sin barra final (`/granalla-de-acero`) respondían 200 desde la caché de WP Rocket, como contenido duplicado. Ahora hacen 301 a la versión con barra. La regla aplica solo cuando existe esa carpeta de caché.
- Los cambios de `.htaccess` tardaron alrededor de 1 minuto en verse.

**Sitemap:**
- se sacó `/shop/` (hace 301 a `/productos/`);
- `/presupuesto/` quedó en noindex: es el carrito de cotización de YITH, sin contenido;
- la categoría Granalla tiene canonical a la página madre (ver punto 4).

**Crawl de links internos:**
- 52 páginas del sitemap y 211 links internos, sin ningún 404;
- 3 links pasaban por un 301 y ahora apuntan directo con `links_redireccion_20261124.php`:
  - el botón "Volver a la tienda" de la plantilla de producto (`/tienda` → `/productos/`), presente en 28 páginas;
  - `/producto/cartucho-filtrante/`;
  - `/servicio-tecnico-2/`.

Revisado y sin cambios: `robots.txt`; la búsqueda (`noindex`); tags de producto (`noindex`); adjuntos y autor (desactivados); 404 reales; canonical en todas las páginas.

### 3. Schema (sin duplicar Yoast)

Mu-plugin `roca-seo-schema.php`.

**Organization:** el de Yoast pasa a `["Organization","LocalBusiness"]`. Se usaron solo datos visibles en la home y en el mapa:
- dirección Dr. Enrique Eizaguirre 737, B1754FLA San Justo;
- coordenadas del mapa embebido;
- teléfono +54 9 11 5005-2904;
- email;
- `areaServed` AMBA y Argentina;
- `contactPoint` de ventas con el WhatsApp de granalla, +54 9 11 3901-6625.

No se cargaron horarios: el sitio no dice qué días.

**Product:** WooCommerce no lo emitía, porque el cuerpo de la ficha es de Divi. Ahora hay uno solo, con `@id …#product`, en las dos fichas de granalla:
- `Offer` de USD 1,35;
- `UnitPriceSpecification` por kg (`KGM`), con `valueAddedTaxIncluded=false`;
- InStock y New;
- `areaServed` AMBA.

Para que el precio del schema coincida con lo visible, se agregó una línea de precio en la descripción de las dos fichas: "Precio: USD 1,35 por kg + IVA. Entrega en AMBA o despacho por el transporte que indique el cliente. Consultá descuentos por volumen. Cotizar por WhatsApp". Es el mismo dato que ya estaba en `/granalla-de-acero/`.

No se agregó Product en el resto de los productos: no tienen precio, y un Product sin `offers` da error en Search Console.

**Idioma:**
- `<html lang="es-AR">`;
- `og:locale` es `es_AR` (antes `es_ES`).

El `og:locale` va en un mu-plugin aparte, `roca-seo-locale.php`, porque `wpseo_locale` no alcanza y el PHP editado no se recarga.

### 4. Títulos y meta descripciones

El script es `seo_roca_20261124.php`. Antes había 10 páginas del sitemap sin meta descripción; ahora hay 0. Antes había 1 título duplicado; ahora hay 0.

**Home:**
- título "Granalla de acero y granalladoras en Buenos Aires | Roca Ingeniería" (antes "Roca Ingeniería - Soluciones industriales");
- meta con San Justo, granalla esférica y angular, AMBA.

**`/granalla-de-acero/`:**
- título "Granalla de acero esférica y angular: precio y stock en AMBA";
- meta con el precio y "Consultá descuentos por volumen" (antes 177 caracteres, cortada por Google).

**Fichas de granalla:**
- títulos con las granulometrías que ya figuran en la ficha (S-110 a S-660 y G-16 a G-120);
- metas con precio y AMBA;
- la meta vieja de la esférica decía "S-70 a S-780", que no coincide con la ficha, y se reemplazó.

**Categoría Granalla (`/categoria-producto/granalla-de-acero/`):**
- título "Comprar granalla de acero esférica y angular | Roca Ingeniería";
- canonical a `/granalla-de-acero/`, para que no compitan por la misma búsqueda.

**Otras:**
- metas nuevas en Nosotros, Políticas de calidad, Repuestos (página), Sistema de movimiento de materiales, Goma 6 mm, Mangas filtrantes, Tambor rotativo y Tolva 250;
- títulos arreglados en "Filtros de mangas" y "Granalladora para estructuras", que repetían "Roca Ingeniería" dos veces, y en Productos.

Yoast guarda las metas de categorías en indexables. Hay que disparar `edited_term` después de tocar `wpseo_taxonomy_meta`, si no, no se ven.

### 5. Enlazado interno hacia `/granalla-de-acero/`

Se agregó una línea con link al final de la descripción de:
- 8 equipos: T4, ganchera, tumblast, granalladora de estructuras, cuartos, cabinas por succión, tolva 250 y tambor rotativo;
- 5 categorías: Abrasivos, Granalladoras, Aire comprimido, Turbina y Repuestos de turbinas.

El texto es "¿Necesitás abrasivo para tu equipo? También vendemos granalla de acero esférica y angular en stock, con entrega en AMBA."

En Abrasivos el texto es distinto y nombra la guía. Las descripciones de categoría las inserta por JS un snippet del sitio, con el texto escapado en JSON. Están, aunque un `grep` del HTML no las encuentre.

### 6. Granalla angular tipo E (regla de negocio)

Estaba publicada:
- en la tabla de durezas de `/granalla-de-acero/`, como "E > 697 Hv (> 60 HRC)", más la frase "E permanece angular…";
- en la ficha angular, como "GH (>60 HRC)" y "(GH, GL o GP)".

Se sacó y se dejó "Otras durezas, bajo consulta.", igual que en el folleto técnico PDF, que ya no la nombraba.

### 7. Imágenes, Open Graph y widgets

- **ALT:** se cargó el texto alternativo en 37 imágenes de producto que no lo tenían. Las de granalla tienen un ALT descriptivo; el resto lleva el nombre del producto y "foto N".
- **Imagen OG por defecto:** el muestrario de granalla angular (G10 a G120). La home y 22 páginas no tenían `og:image`; ahora la tienen todas.
- **Widgets:** el sidebar de páginas tenía un widget "Conócenos" con *Lorem Ipsum* y links de redes falsos (`www.twitter.com`, etc.). Se movieron a widgets inactivos. No estaban a la vista, porque el CSS del tema oculta el sidebar, pero estaban en el HTML de `/granalla-de-acero/`.
- **llms.txt:** agrega el precio y las dos fichas de granalla.
- **Imágenes y fuentes:** Imagify ya sirve AVIF/WebP, OMGF ya aloja las fuentes en el sitio y WP Rocket hace lazyload. No hacía falta más.

### 8. Feed para Google Merchant Center

`mu-plugins/roca-feed-google.php` publica **https://rocaingenieria.com.ar/feed-google-merchant.xml**:
- RSS 2.0 con `g:`, `noindex` y caché de 6 h;
- 2 ítems, granalla esférica y angular, con precio `1.35 USD` y `unit_pricing_measure` de 1 kg.

**OJO:** para Argentina, Merchant Center puede exigir el precio en ARS. Si lo pide, definir `ROCA_FEED_ARS_POR_USD` (por ejemplo en `wp-config.php`) con la cotización que decida Agustín y el feed pasa solo a ARS.

### 9. IndexNow

- Clave en `/38879130abf5195006ae8fc21ed981e2.txt`.
- `roca-seo-schema.php` avisa a api.indexnow.org al publicar o editar productos, páginas y entradas. El aviso es no bloqueante y se repite como máximo cada 10 min por URL.
- Envío masivo de 52 URLs: HTTP 202 (aceptado). Script reutilizable: `tools/indexnow_ping.sh`.
- `tools/calentar_cache.sh` pide todo el sitemap para dejar armada la caché de WP Rocket.

### 10. Borradores (NO publicados)

- **ID 26985:** «Granalla esférica o angular: cuál elegir según la pieza y el acabado», en `/granalla-esferica-o-angular/`.
- **ID 26986:** «Granalla de acero vs. arena para granallado: costo por m², polvo y residuos», en `/granalla-de-acero-vs-arena/`.

Usan solo datos del sitio: tablas y FAQ de `/granalla-de-acero/` y el PDF "Comparación de abrasivos". Tienen meta descripción, palabra clave, links a las fichas y a la página madre, y el precio. Los crea el script `borradores_granalla_20261124.php`.

### Incidentes

- **CSS de Divi incompleto durante unos 4 minutos** (00:46 a 00:50 UTC, 21:46 a 21:50 hora de Argentina). Pasó al probar "Static CSS File Generation" (ver punto 1). Se revirtió y se verificó.
- Ninguna caída. Cada PHP se probó con `php -l` en el servidor antes de copiarlo, y después con curl a varias páginas, todas 200.
- Dos respuestas raras y transitorias mientras WP Rocket regeneraba la caché recién purgada:
  - un `403 Forbidden` en la categoría Granalla;
  - una home servida sin el `<html lang>` nuevo.

  Al reintentar, a los pocos segundos, todo dio 200 y correcto.
- Como en Línea Magna, los mu-plugins nuevos y el `.htaccess` tardaron entre 1 y 2 minutos en verse en todos los nodos.

### Pendiente / necesita a Agustín

- **Revisar y publicar** los 2 borradores.
- **Google Merchant Center:**
  - abrir la cuenta y verificar el dominio;
  - cargar el feed programado;
  - decidir la moneda (USD o ARS, y en ese caso la cotización);
  - configurar el envío a AMBA.
- **Search Console:** pedir "Solicitar indexación" de `/granalla-de-acero/` y de las 2 fichas de granalla. Windsor está bloqueado (plan Free) y no tengo acceso de escritura.
- **Datos contradictorios en textos viejos** (no los toqué para no inventar):
  - **Categoría Abrasivos:** dice "G10 a G300 / S70 a S780" y "40 a 68 HRC". El tramo de más de 60 HRC equivale a la dureza de la tipo E.
  - **Ficha angular:** "Corte de piedra y granito (durezas altas)" es un uso de las durezas altas.
  - **Las dos fichas:** dicen "Dureza GL/GP (53-60 HRC)", mientras la página madre dice C/D (48-52 / 54-61 HRC).

  Conviene que Agustín defina un solo juego de datos.
- **Categoría vacía llamada "62":** aparece en el filtro de productos con 0 ítems. Borrarla queda a su criterio.
- **Teléfonos:** la home muestra el +54 9 11 5005-2904 y la granalla usa el WhatsApp +54 9 11 3901-6625. Para Google Business conviene un solo número principal.
- **LatinCloud** (igual que en Línea Magna): `opcache.validate_timestamps=0` hace que un PHP editado no se recargue.
- **Merchant/schema:** si hay presentación fija (bolsas de N kg) o una política de devoluciones, sumarlas al feed y al schema.

### Mediciones

Las páginas estaban cacheadas por WP Rocket. Se hicieron 2 corridas por página; "antes" es de las 00:10 UTC y "después" de las 01:05 UTC.

| Página | Rendimiento | CLS | LCP | SEO |
|---|---|---|---|---|
| `/granalla-de-acero/` | 68-69 → **90-92** | 0,961 → **0,002** | 3,1 → 3,2-3,3 s | 100 → 100 |
| Ficha granalla esférica | 64 → **88-89** | 1,083 → **0,033** | 3,7-3,8 → 3,3-3,4 s | 100 → 100 |
| Categoría Abrasivos | 62-65 → **84-86** | 0,958 → **0,105** | 3,6 → 3,6 s | 100 → 100 |
| Home | 66-90 → **73-74** | 0-1 → **0,361** | 3,4-3,5 → 3,4 s | 100 → 100 |

- **Home:** el CLS que queda viene del CSS de las secciones de la propia home, que Divi también imprime al pie. El arreglo de fondo es "Static CSS File Generation", pero hoy genera mal el CSS global (ver punto 1).
- **SEO en Lighthouse:** ya daba 100. Lo que se ganó no lo mide Lighthouse: metas, títulos, schema, canonical, idioma, OG, sitemap y enlaces internos.

**Crawl del sitemap:**

| Medida | Antes | Después |
|---|---|---|
| URLs en el sitemap | 55 | 52 (sin `/shop/`, sin `/presupuesto/` en noindex y sin la categoría Granalla, que tiene canonical a la página madre) |
| Páginas sin meta descripción | 10 | 0 |
| Títulos duplicados | 1 | 0 |
| Páginas sin `og:image` | 23 | 0 |
| `lang` / `og:locale` es-AR | 0 | todas |
| Fichas con Product schema | 0 | 2 (granalla) |
| Organization con LocalBusiness | no | sí |
| www → sin www | 6,8 s (WordPress) | 0,1 s (Apache) |
| Links internos rotos (404) | 0 | 0 |
| Links internos que pasan por 301 | 3 | 0 |


## 2026-11-24 (más tarde) — Teléfono único +54 9 11 3901-6625 (decisión de Agustín)

Se reemplazó el +54 9 11 5005-2904 en:
- la home (1599), Servicio técnico (26051) y el layout de Divi «Sección Contacto» (26177), que mostraban `+549-1150052904`;
- la caché `_et_pb_truncate_post` de 1599, 1610, 1620 y 26051;
- el snippet de WPCode «Schema Organization» (26851, y su caché en la opción `wpcode_snippets`);
- el schema LocalBusiness de Yoast. Lo corrige el mu-plugin nuevo `roca-seo-telefono.php`, porque el hosting no recarga PHP editados; la copia del repo de `roca-seo-schema.php` también quedó con el número nuevo.

No había links `tel:` ni widgets con el número viejo. Los WhatsApp ya usaban 541139016625.

**Script:** `tools/scripts-wp/telefono_unico_20261124.php`.
- Backup en `backups-roca/20261124/telefono_backup.json`.
- Revertir: `wp eval-file …/telefono_unico_20261124.php revertir` y borrar `roca-seo-telefono.php`.

**Verificado con curl:** 0 apariciones del número viejo en la home, Nosotros, Repuestos, Servicio técnico y Granalla, y en todas responde 200. WP Rocket y la caché de Divi se purgaron y se volvió a precargar el sitemap.

**Ojo (pendiente):** el snippet WPCode 26851 emite un **segundo** Organization en todas las páginas, además del de Yoast. Tiene `legalName`, `taxID` y `foundingDate`. Conviene pasar esos datos al de Yoast y desactivar el snippet, para que no haya dos entidades distintas.

## 2026-11-24 (más tarde) — Un solo Organization

- El snippet WPCode 26851 «Schema Organization» emitía un segundo Organization en todas las páginas. Sus datos pasaron al Organization de Yoast con el mu-plugin `roca-seo-org-datos.php`:
  - `legalName` "Roca Agustin Federico";
  - `taxID` 23-32507446-9;
  - `foundingDate` 2021.
- El snippet se **desactivó sin borrarlo**: quedó en `post_status` draft con `WPCode_Snippet::force_deactivate()`. Se usó ese método porque `deactivate()` pide permisos de usuario y en WP-CLI no los hay.
  - WPCode puede mostrar en el admin un aviso de "snippet desactivado"; es esperado.
- **Script:** `tools/scripts-wp/wpcode_org_20261124.php`.
  - Backup en `backups-roca/20261124/wpcode_org_backup.json`.
  - Revertir: `wp eval-file …/wpcode_org_20261124.php revertir`, que reactiva el snippet por SQL, y borrar `roca-seo-org-datos.php`.
- **Verificado:** un solo Organization, con los 3 datos y el teléfono único, en la home, Productos, Nosotros, `/granalla-de-acero/` y la ficha angular. Se purgó WP Rocket y se precargó el sitemap: 52 URLs, todas 200.

## 2026-11-25 — Pendientes técnicos sin Agustín (tipo E, categoría "62", H1, CLS de la home, links)

No se tocaron cuentas de Google, Merchant ni Search Console (las maneja otra sesión), ni precios, stock, usuarios o credenciales. No se borró contenido.

### Backup y cómo revertir

Todo en `/www/rocaingenieria.com.ar/backups-roca/20261125/` (permisos 700):
- `db-antes.sql.gz`: dump completo previo (`wp db export --ssl=0`).
- `mu-plugins-antes/`: copia de los mu-plugins previos. `mu-plugins-nuevos/`: copia de los nuevos.
- `pendientes_backup.json`: contenido anterior de los posts 26714, 26601, 1599, 1610 y de la descripción del term 62.
- **Revertir la base:** `wp eval-file ../backups-roca/20261125/pendientes_roca_20261125.php revertir` (script en `tools/scripts-wp/`).
- **Revertir los mu-plugins:** borrar `roca-h1.php`, `roca-cat-oculta2.php` y/o `roca-velocidad-home.php` (1-2 min en todos los nodos) y purgar WP Rocket.

### 1. Granalla tipo E / durezas > 60 HRC
- Categoría Abrasivos (term 62): "40 a 68 HRC" → "40 a 60 HRC; otras durezas, bajo consulta".
- Ficha angular (26714): se sacó el ítem "Corte de piedra y granito (durezas altas)".
- Barrido de todo el sitio (contenido, metas, términos, opciones, HTML de las 52 URLs, schema y los 14 PDFs enlazados). Queda, a propósito o para decidir:
  - `/granalla-de-acero/` y el folleto técnico PDF: tipo **D 577–720 Hv (54–61 HRC)**. Es la ficha de la granalla D (tipo que sí se vende); el tope de 61 HRC pasa apenas de 60. No lo cambié para no alterar un dato técnico: **decide Agustín**.
  - Guías de normas en PDF (J1993 rango H "60 HRC o más", J827 "40 a 65", J1830 "57 a 63", guía general "55–62"): por la regla del 2026-10-01 las guías deben ser completas aunque incluyan productos que no se venden. No se tocaron.
  - Turbina T4: "placas de desgaste de fundición templada (60-64 Hrc)": es la dureza de una pieza del equipo, no de la granalla. Sin cambios.
  - Las copias viejas en opciones `post_content_bak*_20261001` (no se publican) siguen nombrando GH/E; no se borraron.

### 2. Durezas GL/GP (fichas) vs C/D (página madre)
No hay fuente para GL/GP en el sitio ni en los repos. La tabla C/D de la página madre sale del catálogo del proveedor (`~/folletos/src/cym/…angular-grit-ficha-tecnica…pdf`: C 48-52, D 54-61, H >60). GL/GP es nomenclatura SAE J1993 (L 54-61, la guía propia no define GP). **No se unificó**: la ficha angular sigue diciendo "GL/GP (53-60 HRC aprox.)". Decide Agustín.

### 3. Categoría vacía "62" (term 107, slug `62`, 0 productos)
Mu-plugin `roca-cat-oculta2.php`: se excluye de `get_terms()` en el frontend (filtro Themify de /productos/ y categorías, listados), `/categoria-producto/62/` queda `noindex, follow` y fuera del sitemap de Yoast. No se borró.
- Incidente: la v1 (`roca-cat-oculta.php`) la excluía también al resolver la URL y `/categoria-producto/62/` dio **404 unos 3 minutos** (11:36-11:40 UTC). Se reemplazó por la v2, que no toca las búsquedas por slug/nombre/ID. Ninguna otra URL se afectó.

### 4. CLS de la home (mu-plugin `roca-velocidad-home.php`)
Divi imprimía el CSS de diseño de los módulos (`et-builder-module-design-tb-773-tb-1150-1599-cached-inline-styles`, 48 KB) al final del `<body>`; la fila `#Fondo` de la primera sección saltaba. El mu-plugin mueve ese bloque, sin modificarlo, al final del `<head>` solo en la home (buffer de salida antes de WP Rocket). **No** se activó "Static CSS File Generation". Capturas antes/después idénticas (celular y escritorio).

| Home (Lighthouse 12 móvil, 3 corridas, cacheada) | Antes | Después |
|---|---|---|
| CLS | 0,361 | **0** |
| Rendimiento | 73-74 | **89-91** |
| LCP | 3,4-3,5 s | 3,35 s |

### 5. Un solo H1 (mu-plugin `roca-h1.php`)
Antes (DOM renderizado): 20 URLs del sitemap sin H1 (17 categorías, Nosotros, Políticas de calidad, Servicio técnico, Productos, Repuestos) y 9 fichas con 2 H1 (título de la plantilla + H1 en la descripción).
- Si hay más de un H1, los siguientes pasan a H2 (solo en la salida HTML).
- Si no hay ninguno, el primer párrafo del primer módulo de texto (el título visible: "Quiénes somos", "Políticas de calidad", "Nuestros productos"…) pasa a `<h1>` con estilo heredado: se ve igual (capturas comparadas). En categorías el H1 dice "Nuestros productos: **<categoría>**".
- Las descripciones de categoría que se insertan por JS con un H1 pasan a H2.

### 6. Links internos
- Botón "Cotizar por WhatsApp" de la Válvula dosificadora (26601): el href era solo el texto (`Hola%2C…`), daba 404. Ahora `https://wa.me/541139016625?text=…`, como las fichas de granalla.
- Home (1599) y Nosotros (1610): botones a `/nosotros`, `/productos`, `/repuestos` y `/servicios` (301) ahora apuntan directo con barra final (`/servicios` → `/mantenimiento-industrial-integral/`).

### Hallazgo (no resuelto, para decidir)
Las descripciones de categoría (con sus textos SEO) las inserta un snippet por JS **dentro de un `rocketlazyloadscript`**: el "Delay JS" de WP Rocket no las ejecuta hasta que el usuario interactúa, así que Google probablemente no las ve. Arreglo posible: excluir ese script del Delay JS (`rocket_delay_js_exclusions`) o imprimirlas en el servidor. No lo hice porque puede agregar CLS al final de la página y conviene medirlo aparte.

### Barrido final del sitemap
Ver la tabla al final de esta entrada.

| Barrido (52 URLs del sitemap, después de purgar y precargar) | Antes | Después |
|---|---|---|
| Respuesta 200 | 52/52 | 52/52 |
| Sin H1 / con 2 H1 (DOM renderizado) | 20 / 9 | **0 / 0** |
| Sin title / sin meta description | 0 / 0 | 0 / 0 |
| Organization o Product duplicados | 0 | 0 |
| Links internos rotos | 1 (WhatsApp de la válvula) | **0** (159 links) |
| Links internos que pasan por 301 | 4 | **0** |

Capturas antes/después en frankia: `~/capturas-20261125/` (cmp-*.png). Purgados WP Rocket y la caché de Divi, sitemap precargado (escritorio y celular).

## 2026-11-25 (tarde) — Feed de Merchant: precio con IVA y descripciones sin doble escape

**Backup** en `/www/rocaingenieria.com.ar/backups-roca/20261125/feed-iva/`: `mu-plugins-antes/`, `feed-antes.xml` (feed tal como salía), copia del mu-plugin nuevo.
**Revertir:** `bash /www/rocaingenieria.com.ar/backups-roca/20261125/feed-iva/revertir_feed_iva_20261125.sh aplicar` (sin `aplicar` simula). Copia en `tools/scripts-wp/revertir_feed_iva_20261125.sh`.

mu-plugin nuevo `roca-feed-google-iva.php`, copia en `tools/mu-plugins/`. Es un archivo aparte por el opcache. Se engancha en `init` con prioridad 19, antes que `roca-feed-google.php` (20), con su propio generador y el transient `roca_feed_google_iva`. `roca-feed-google.php` queda instalado pero ya no responde.
1. **`g:price` = `1.63 USD`:** 1,35 × 1,21 = 1,6335, redondeado.
   - El comentario final del XML ahora dice "con IVA 21 % incluido (USD 1,35 + IVA)".
   - Si algún día se define `ROCA_FEED_ARS_POR_USD`, el precio en ARS también sale con IVA.
   - **`unit_pricing_measure`:** quedó `1 kg` / `1 kg`, porque el precio es por kg y el precio unitario sale igual (1,63 USD/kg). No hacía falta cambiarlo.
   - **Web sin cambios:** `/granalla-de-acero/` sigue con "USD 1,35 por kg + IVA". Ojo: Merchant compara el precio del feed con la landing. Si marca "precio no coincide", hay que mostrar en la ficha también el precio con IVA.
2. **Descripciones:**
   - Antes salían `Densidad &amp;gt; 7.4` (en las 2 fichas) y `&amp;nbsp;` (esférica).
   - Ahora: se quitan los tags, se decodifican las entidades (`html_entity_decode`, también las dobles), el nbsp pasa a espacio y se escapa una sola vez. Resultado: `Densidad &gt; 7.4` (es decir, "> 7.4").
   - El orden es strip → decode, y no al revés: si se decodifica primero, un "<" de texto (por ejemplo "< 60 HRC") haría que strip_tags se coma el resto.
   - "Consultá descuentos por volumen" sigue igual.

El diff contra `feed-antes.xml` muestra solo las 2 descripciones, los 2 precios y el comentario. XML válido, 2 ítems, 0 entidades dobles. WP Rocket purgado. Verificado con curl: 10 de 10 respuestas con 1.63 USD.

## 2026-11-25 (tarde) — Precio de la granalla con y sin IVA en la web y en el schema

Pedido de Agustín: que la web muestre las dos cifras, para que coincida con el feed de Merchant (1.63 USD con IVA).

**Backup** en `/www/rocaingenieria.com.ar/backups-roca/20261125/precio-iva-web/`: `db-antes.sql.gz` (`wp db export --ssl=0`), `originales.json` (contenidos y metas tocados), `llms-antes.txt`, `mu-plugins-antes/`.
**Revertir:** `bash /www/rocaingenieria.com.ar/backups-roca/20261125/precio-iva-web/revertir_precio_iva_web_20261125.sh aplicar` (sin `aplicar` simula). Copias en `tools/scripts-wp/` (`precio_iva_web_20261125.php`, que también simula/aplica/revierte, y `revertir_precio_iva_web_20261125.sh`).

El precio de WooCommerce de las fichas está vacío (`_price` sin valor, impuestos desactivados): el precio solo existe en el texto y en el schema. No se tocó WooCommerce.

Dónde figuraba el precio y qué dice ahora (cambios por base de datos, sin editar PHP existente):
- **Fichas esférica (25760) y angular (26714):** "Precio: USD 1,35 por kg + IVA (USD 1,63 por kg con IVA incluido). Entrega en AMBA... Consultá descuentos por volumen."
- **`/granalla-de-acero/` (26873):** bajo "Desde 1,35 USD por kg + IVA" se agregó la línea "USD 1,63 por kg con IVA incluido"; sigue "Descuentos por volumen: consultanos".
- **Metas Yoast** (fichas, madre y categoría 105): "USD 1,35/kg + IVA (USD 1,63 con IVA)", 154–162 caracteres, con "Consultá descuentos por volumen" donde ya estaba. Se borraron sus filas de `yoast_indexable` para que se regeneren.
- **Borradores 26985 y 26986:** misma aclaración entre paréntesis.
- **`llms.txt`:** las dos cifras.
- **Home:** no muestra precio, no se tocó.

**Schema Product:** mu-plugin nuevo `roca-seo-precio-iva.php` (copia en `tools/mu-plugins/`), filtro `wpseo_schema_graph` con prioridad 30, después de `roca-seo-schema.php`. Deja `offers.price` = `1.63` y `UnitPriceSpecification` 1.63 USD/KGM con `valueAddedTaxIncluded: true`, igual que el feed. Sin tramos ni tipo E.

Verificado con curl, después de purgar y precargar WP Rocket: fichas, madre, categoría, `llms.txt` y metas con las dos cifras; JSON-LD de las 2 fichas con `"price":"1.63"` y `"valueAddedTaxIncluded":true`; feed con `1.63 USD`. Capturas de celular en frankia: `~/capturas-20261125/iva-madre-m.png` e `iva-esf-m.png`.

## 2026-11-27 — Tocar la foto del producto abre el visor (roca-galeria-toque.php)

Mismo problema y arreglo que en Línea Magna: la capa .zoomImg tapaba el link y la foto no se podía abrir bien desde el celular (pedido por Agustín para cintas transportadoras; aplica a todos los productos). Script en línea con `nowprocket`. Probado con toque simulado en /producto/cintas-transportadoras/. Revertir: borrar el archivo y vaciar WP Rocket.

## 2026-12-07 — Publicados 7 repuestos de movimiento de materiales
Pedido de Agustín ("solo algunos", los de mejor nota). Publicados: 26970 sinfín completo, 26936 espira XAR 450, 26934 espira acero, 26932/26930/26928/26926 cangilones plásticos. Imágenes revisadas (renders 1200–1400 px + diagrama "cómo medir"). Se agregó antes del botón de WhatsApp el párrafo "Otros repuestos de la misma línea" con enlaces cruzados (todos dan 200). Backups en `/www/rocaingenieria.com.ar/backups-roca/20261207/` (html + meta.json con status=draft). Revertir: restaurar post_content y volver a draft.
Quedan en borrador: cinta/rodillos (11), kit tolvas, manguera dual, 8 cartuchos (datos técnicos sin fuente confirmada), criba y sinfín a medida (sin imagen), 2 notas de blog ("Consultá descuentos por volumen" a sacar) y 4 basura (26979, 26706, 26870, 26869).

## 2026-12-07 — Ronda Search Console (pedido de Agustín: 1 granalla, 2 cintas, 3 granalladoras)
Datos GSC 28 d vs 28 d previos: clics ~122 vs ~156, impresiones estables; problema = CTR bajo ("granalla" pos 4 con 0 clics; cintas 2.563 impr / 0,9 %; estructuras 674 impr / 5 clics; gancho pos 5,5 / 1 clic).
Cambios (scripts y textos en `tools/ronda-20261207/`, backups en `/www/rocaingenieria.com.ar/backups-roca/20261207/`):
- Granalla esférica, angular y guía: precio USD 1,35/kg + IVA en el título de Yoast; se sacó "Consultá descuentos por volumen" de metas y cuerpos; FAQ y enlaces a granalladoras; ortografía.
- Cintas transportadoras (26546): reescritura completa (tipos, repuestos enlazados a los 7 publicados hoy + rodillo de acero, qué necesitamos, FAQ, WhatsApp), título y meta nuevos.
- Granalladora de gancho, de estructuras y tumblast: H1 del contenido pasado a H2 (había dos H1), ortografía, sección de turbinas y repuestos (T4, rueda, rotor, caja de control, codo, sapitos), qué necesitamos, FAQ, WhatsApp, títulos/metas orientados a CTR. Tumblast reposicionada como "granalladora de cinta de goma" (no se creó página nueva para no canibalizar).
- Windsor: se deseleccionaron 6 cuentas (GA4 x3, GBP, GSC armaduras y lineamagna) para volver al plan Free; queda solo GSC rocaingenieria.
Medir en 3–4 semanas: CTR de "granalla", "cinta transportadora", "granalladora de gancho/estructuras".

## 2026-12-07 (tarde) — mesa rotativa, guía de tipos y auditoría
- Publicada /producto/granalladora-mesa-rotativa-plato-giratorio/ (26989): 6 modelos DIS desde cotizaciones tipo, fotos reales con logo viejo borrado, sin nombres de clientes. Enlazada desde gancho y tumblast.
- Categoría Granalladoras (term 66) reescrita como guía "tipos y cómo elegir": tabla de 9 tipos, criterios, turbina vs aire, FAQ. Backup: backups-roca/20261207/cat66-granalladoras.html. La descripción se inyecta por JS (snippet del sitio), por eso sin schema FAQ.
- Títulos/metas/kw Yoast de 29 páginas (metas.json); backup metas-pre.json.
- Auditoría: 53 URLs 200, 1 H1 c/u, 0 enlaces internos rotos. Pendiente: 16 productos con <300 palabras; tubos 26990 en borrador (faltan fotos sin logo).
- Regla: nunca nombrar clientes en la web.

## 2026-12-07 (noche) — revisión completa SEO/GEO
- mu-plugin roca-seo-geo.php: descripción de categorías impresa en el HTML (antes por JS, invisible para crawlers de IA); WPCode 26865 pasado a borrador. FAQPage desde "Preguntas frecuentes" (19 URLs). Product en las 41 fichas (sin precio). alt automático en el carrusel global. Revertir: borrar el archivo y reactivar 26865.
- llms.txt reescrito con guías, todos los productos y datos clave (backup llms.txt.pre).
- "Productos relacionados" en 21 fichas con pocos enlaces entrantes (backups *-pre-relacionados.html).
- Títulos/metas de 5 categorías; enlace roto /contacto/ → /presupuesto/ en categorías 68 y 72; enlace "filtro-multibolsa/." corregido.
- Resultado: Product 2→41, FAQPage 0→19, imágenes sin alt 362→32, productos con <5 enlaces entrantes 15→6, 0 errores.

## 2026-12-07 (ronda 2: cabinas, filtros de mangas, tolvas, granalla)
- Datos de las cotizaciones tipo (SMB `00 COTIZACIONES TIPO DE MAQ`: CAB AIRE COMPRIMIDO, ASPIRADORES 36M/49M/64M/147M, TOLVAS) y de una cotización de filtro pulse jet de oct-2026. Sin clientes.
- 2569 `cabinas-por-succion`: ahora "Cabinas de granallado y arenado (blastinadoras)", succión y presión en una sola página (comparación, modelos 500S–1500S y 600P–1500P, conversión succión→presión, opcionales, 7 FAQ). URL sin cambios.
- 26471 filtros de mangas: reescrito. Fuera Nomex/PPS/PTFE y sectores sin respaldo. Dos líneas: pulse jet a medida (ejemplo real 54 m²/50 m³/min) y línea M de sacudido (tabla).
- 25750 mangas filtrantes: de 29 a ~700 palabras (materiales, bocas, medidas de ejemplo, cuándo cambiar).
- 2570 tolva-250: ahora "Tolvas de granallado y arenado", tabla TG 35–TG 350.
- Categoría 65 (manga): descripción reescrita (decía que el sacudido mecánico es "anticuado"), título/meta nuevos sin chocar con la ficha.
- Granalla: la guía /granalla-de-acero/ queda como página principal; las fichas pasan a "granalla esférica"/"granalla angular" (título y kw). Se sacó el Product duplicado de las dos fichas de granalla (roca-seo-geo.php).
- llms.txt actualizado. Backups: backups-roca/20261207/*-pre-ronda2.*

## 2026-12-08 (auditoría completa + arreglos seguros)
- Auditoría en `auditoria-20261208/` (AUDITORIA.md, urls.csv, productos.csv, imagenes.csv). 66 URLs con 200; 0 links rotos.
- **/presupuesto/ (25794) estaba roto**: mostraba el shortcode `[yith_ywraq_request_quote]` (plugin YITH inactivo). Ahora tiene un botón de WhatsApp, mail, link al formulario `/#contacto` y la lista de qué datos mandar. Backup en `backups-roca/20261208/25794-pre-ronda.json`.
- mu-plugin `roca-cta.php`: botones "Cotizar por WhatsApp" (+54 11 3901-6625, número de Joinchat, con texto prearmado con el producto y la URL) y mail, en todas las fichas (debajo de la descripción corta) y categorías (debajo de la grilla). Scripts con `data-nowprocket` y arranque aunque DOMContentLoaded ya haya pasado. Revertir: borrar el archivo.
- WP Rocket: vida del caché 10 h → 7 días; Delay JS excluye `joinchat`, `roca-prod-cta`, `roca-cat-cta` y `roca-cat-desc`. La descripción de categoría (roca-seo-geo) también quedaba al pie hasta que el usuario interactuara. Backup en `wp_rocket_settings.pre-ronda.json`.
- Pendiente de Agustín: número +54 11 2539-2003 en el `_joinchat` de 26563/26615/26619 (¿de quién es?), segunda dirección Mendoza 4053 en la home, tambor 2573 "sin stock", fotos con el logo viejo (40 productos), archivo `prolec-para-fimaqh` (posible cliente).

## 2026-12-08 — Search Console: error crítico en "Fragmentos de productos"
- Aviso de GSC (04:52): "Debe especificarse offers, review o aggregateRating". Causa: `roca-seo-geo.php` (7/12), sección 3, agregaba un `Product` sin `offers` a las fichas sin precio.
- Arreglo: sección 3 desactivada (se reactiva con `define('ROCA_PRODUCT_SIN_PRECIO', true)` solo si hay precios). La granalla sigue con su Product con precio (roca-seo-schema.php). Caché de WP Rocket purgada.
- Backup: `backups-roca/20261208/roca-seo-geo.php.antes-product`. Verificado: granalla 1 Product con offers; oring, tambor, carcasa sin Product.
- Falta: en GSC → Fragmentos de productos → "Validar corrección" (lo hace Agustín o la sesión con acceso a GSC).
- 21:58: GSC no dejó validar (2 fichas seguían con Product sin offers): la purga `wp rocket clean` lanzada en segundo plano no corrió y quedaba caché de las 09:xx. Se borró a mano `wp-content/cache/wp-rocket/rocaingenieria.com.ar/producto/` (90 archivos). Verificadas las 41 fichas publicadas: 0 con Product sin offers. **Para purgar, borrar la carpeta de caché; no confiar en `wp rocket clean` con nohup.**

## 2026-12-10 — Fichas de tipos de transportadores (borradores)
Agustín confirmó que Roca fabrica: cinta plana, en artesa, con tacos/chevron, transportador de rodillos, sinfín, noria y monorriel aéreo. GSC 90 d: todo cae en /cintas-transportadoras/ (2.369 impr "cinta transportadora"); demanda propia en "cinta de rodillos" (70, pos 50), "cinta/s elevadora/s" (~60), "con tacos", "motorizada". Creados en borrador, cat. 73: 27017 plana, 27018 artesa, 27019 chevron, 27020 rodillos, 27021 noria, 27022 monorriel (textos y Yoast en `tools/ronda-20261210-cintas/`). Sinfín = borrador existente 26871. Sin datos numéricos inventados. Falta: OK de Agustín, imágenes, publicar y sumar enlaces desde el hub 26546.

## 2026-12-11 — Publicadas las 7 fichas de transportadores + hub
Crítica de ROCA SOFT (buzon/para-frankia.md 2026-12-11 01:00) aplicada: sin noria de cadena, curvas de rodillos, desvíos de monorriel ni pesaje en fichas nuevas; cangilones plásticos "proveemos"; rodillos orientado a perfiles/vigas/caños; plana orientada a piezas y cajas; FAQ de entrega variada; wa.me con 9 (5491139016625). Renders 3D procedurales (`tools/ronda-20261210-cintas/modelos_transportadores.py`, render en ~/renders/out-transp, GPU #45/#46): sinfín y noria en corte, artesa en corte con estación trío, rodillos pesados + por gravedad.
Publicadas: 27017 plana, 27018 artesa, 27019 chevron, 27020 rodillos, 27021 noria, 27022 monorriel, 26871 sinfín (slug sinfin-transportador). Hub 26546: lista de tipos con enlaces a las 7 + sección "Otros transportadores"; respaldo `backups-roca/transp-20261210/hub_26546_antes*.html`. Revertir: fichas a draft y restaurar el html del hub.
Pendiente de Agustín: ¿pesaje continuo en el hub? ¿corregir el 9 en el CTA global (mu-plugin roca-cta.php) y en los ~30 botones viejos?

## 2026-12-11 — WhatsApp con el 9 en todo el sitio
- Agustín aprobó corregir el número. `wa.me/541139016625` → `wa.me/5491139016625` en: mu-plugin `roca-cta.php` (CTA global de fichas y categorías), 51 posts/páginas/productos (sin tocar revisiones), 2 descripciones de categoría y el teléfono de Joinchat (`+5491139016625`).
- Respaldo y script: `/www/rocaingenieria.com.ar/backups-roca/wa9-20261211/` (`backup.json` con el contenido anterior, `roca-cta.php.antes`, `wa9.php`). Caché de WP Rocket vaciada. Verificado en vivo: solo aparece el número con 9.
- "Cinta con pesaje continuo" queda en el hub 26546: Agustín confirmó que Roca la hace.

## 2026-12-11 — Ficha nueva: balanza para cinta (pesaje continuo), en borrador
- Agustín confirmó que Roca hizo pesaje continuo y pidió ponerlo "como un módulo aparte". Producto 27062 (borrador), slug `balanza-para-cinta-transportadora-pesaje-continuo`, cat. 73. Texto basado en el manual del sistema de pesaje de 2023 y en la propuesta de calibración; sin nombre de cliente y sin cifras de precisión.
- Render nuevo `balanza_cinta` (modelos_transportadores.py): imagen principal 27063, galería 27064, og/twitter 27065. Script y JSON en `tools/ronda-20261211-pesaje/`, en el server `backups-roca/pesaje-20261211/`.
- Pendiente: publicar y enlazar desde el hub 26546 y desde la ficha de artesa 27018.

## 2026-12-12 — Léxico argentino en fichas de transportadores
- Aprobado por Agustín. 16 posts: hub 26546, 27017 plana, 27018 trío, 27019 chevronada, 27020 rodillos, 27021 noria, 27022 monorriel, 26871 rosca, 27062 balanza y repuestos 26970, 26936, 26934, 26932, 26930, 26928, 26926. 152 reemplazos hechos a mano, uno por uno (contenido, extracto, Yoast title/metadesc/focuskw y alt de 19 imágenes).
- Títulos nuevos: 27018 "Cinta transportadora para granel con rodillos en trío" (antes "…en artesa para materiales a granel"); 27019 "Cinta transportadora con banda chevronada o con tacos"; 27021 "Noria – elevador a cangilones"; 27022 "Transportador aéreo de ganchos (monorriel)"; 26871 "Rosca transportadora (sinfín)".
- Léxico: artesa → rodillos en trío / estaciones de tres rodillos (trío); "rodillos (rolos)" una vez en hub y fichas de cinta; rolo motriz/de cola → tambor motriz/de cola (tensado por tornillo o por contrapeso); nervios chevron → banda chevronada; faldones → guarderas (faldones); camino de rodillos → mesa de rodillos; canaleta → batea; tornillo transportador → rosca transportadora; noria: pie de noria, tramos, cabezal, correa; en cangilones "banda" → "correa"; sin "balde"; "balanza dinámica" en 27062; chimango mencionado una vez (agro) en 26871. Textos de WhatsApp prearmados ajustados.
- Slugs/URLs sin cambios (los nombres de archivo de imágenes siguen con "artesa"/"sinfin-transportador"). Otros posts: el único enlace con ancla vieja estaba en el hub (corregido). 26966 (rodillo de acero) dice "estaciones planas o en artesa" en texto común; no se tocó.
- Caché WP Rocket: carpetas borradas de las 16 fichas + categoria-producto, productos, repuestos, etiqueta-producto. Verificado: 16 URLs con 200 y sin términos viejos en el texto visible ni en alt/meta.
- Backup: `/www/rocaingenieria.com.ar/backups-roca/lexico-20261212/backup.json` (copia en `tools/ronda-20261212-lexico/`). Revertir: `wp eval-file /www/rocaingenieria.com.ar/backups-roca/lexico-20261212/revertir.php` y borrar la caché de esas URLs.

## 2026-12-21 — Enlace cruzado con Caser (Chile)
- mu-plugin `roca-chile.php`: aviso «¿Está en Chile?» con enlace a caserltda.cl en productos y categorías de granalladoras, repuestos y aspiradores (no en granalla, filtración de líquidos ni movimiento de materiales). Revertir: borrar el archivo.

## 2026-12-21 — Correcciones de la crítica (ROCA SOFT + Gemini)
- 66 reemplazos exactos en fichas, categoría granalladoras y páginas (tools/ronda-20261221-critica/cambios.json). Respaldo previo de todo el contenido: servidor backups-roca/20261221/contenido.json.
- mu-plugin roca-shortcode-filtro.php: oculta el shortcode [searchandfilter] (plugin inactivo).
- Caché WP Rocket purgada.

## 2026-12-22 — Revisión del 21/12: primera tanda (aprobada por Agustín)
- WhatsApp +54 11 2539-2003: Agustín no lo reconoció. Se borró la clave `telephone` de `_joinchat` en 26563, 26615 y 26619; ahora usan el número general.
- Botón "Llamar" en fichas y categorías, visible solo en celular y tablet (`roca-cta-2.php`, reemplaza a `roca-cta.php`), y teléfono tocable en home y Nosotros (`roca-llamar.php`).
- OJO: el hosting no toma mu-plugins editados con el mismo nombre; hay que renombrar el archivo.
- Respaldo: `backups-roca/20261222/` (contenido.json y mu-plugins). Revertir: volver a poner `roca-cta.php` de ahí, borrar los dos nuevos y vaciar la caché.
- Verificado: las páginas revisadas dan 200, sin el 2003 y con tel:.
- Pendiente: textos de los puntos 1, 2, 4, 5, 6 y 7, a la espera del OK de Agustín.

## 2026-12-22 — Segunda tanda (textos aprobados por Agustín)
- Aviso a la guía de granalla en 25760 y 26714; enlace genérico de 26552 a la guía; título Yoast de 25760. H1 e intro de la home (1599), fondo del hero al 100 % y título a 50/30 px. H1 y botón Llamar en /presupuesto/ (25794). Sección de precio en cintas (26546). Enlace a la categoría en 26782. Título y descripción de 26471. `roca-h1-2.php` reemplaza a `roca-h1.php` (H1 «Granalladoras industriales»).
- Tambor 2573: de sin stock a onbackorder. Mendoza 4053 queda en la portada.
- Logo viejo: revisadas a la vista las 160 fotos de productos publicados; estaba en 5 (26088, 26093, 26094, 26784, 26785), reemplazadas por 27069 a 27073. Las originales siguen en la biblioteca.
- Reversión: `backups-roca/20261222/` (contenido.json, new2/c.json, h.json, ph/revertir.json, mu-plugins).
- Precio de granalla: USD 1,35/kg + IVA aclarado como «para pedidos minoristas» en 26873, 25760, 26714 (texto y meta description) y llms.txt; la guía ya no dice «Desde». Antes en `backups-roca/20261222/minorista-antes.json` y `llms.txt.antes`.
- ISO 9001: certificado vencido el 12/02/2026 (confirmado por Agustín). La web ya no dice «certificación» ni «certificada»; por pedido suyo dice «procesos según ISO 9001» (1610, 26051, meta de 25797, adjunto 26827). Antes en `backups-roca/20261222/iso-antes.json`. No volver a escribir que está certificada sin un certificado vigente.

## 2026-12-22 — Precio de la goma de 6 mm
- Producto 26895: «USD 50/m² + IVA. Otros espesores, consultanos por WhatsApp» en resumen, texto y metadesc (OK de Agustín; igual que en la ficha de Google). Respaldo: `backups-roca/20261222/goma-antes.json`. Verificado en vivo.

## 2026-12-22 — Imagen rota en /repuestos/
- Página 1620: se quitó `2023/01/Trazado-1089.png` (no existe en el servidor) de los dos bloques «Repuestos fundidos/mecanizados» y «Abrasivos» (OK de Agustín). Respaldo: `backups-roca/20261222/repuestos-1620-antes.txt`. Verificado: 200 y sin referencias a la imagen.

## 2026-12-22 (noche) — H1 de cintas transportadoras
- Producto 26546: título (H1) «Cintas transportadoras» → «Cintas transportadoras industriales», aprobado por Agustín. URL y título de Yoast sin cambios. Respaldo: `backups-roca/20261222/cintas-h1-antes.json`. Revertir: `wp post update 26546 --post_title="Cintas transportadoras"`.
- Motivo: desde el 7/12 «cinta transportadora industrial» pasó de posición 5,2 a 7,2 y «cintas transportadoras industriales» de 6,2 a 8,6. **No tocar la página hasta el 20/01/2027** y comparar.

## 2026-12-22 (noche) — Cinco granalladoras nuevas y tabla de tipos reparada (OK de Agustín)
- Publicadas: 26990 tubos y caños, 27079 GNC y garrafas, 27085 chapas en vertical SM V, 27090 canasto TRI SPI/CG, 27095 cinta continua BELT. Datos de las cotizaciones tipo; fotos sin clientes. Generador, textos y fotos: `tools/ronda-20261222-granalladoras/` (`armar.py`, `desplegar.py`).
- **Matafuegos (CIL 07-20): publicada el 23/12 (27101)** con el render de Gemini aprobado por Agustín; sumada a la tabla de la categoría y a llms.txt, y enlazada desde GNC y garrafas.
- **Reparación:** la descripción de la categoría Granalladoras (term 66) había perdido tabla, títulos y listas el 21/12, porque `ronda-20261221-critica/aplicar.php` usó `wp_update_term`, que filtra el HTML. Restaurada desde `hub.json` con la corrección del 21/12 y las filas nuevas. **Las descripciones de categoría se escriben siempre con `$wpdb`, nunca con `wp_update_term`.**
- Respaldos en `backups-roca/20261222/`: `cat66-antes-granalladoras.html`, `26990-antes.json`, `llms-antes-granalladoras.txt`. Revertir: pasar las fichas a borrador y restaurar esos archivos.

## 23/12/2026 — Logo viejo e Instagram
- Cinco fotos de granalladoras (TRI, cilindros 1, 2 y 4, tubos 2) sin estrella GR ni chapa GRANALLADORAS ROCA; mismas URL. Originales en `tools/ronda-20261222-granalladoras/fotos-originales/` y en el server `backups-roca/20261223-logo/`.
- Instagram del pie y sameAs: @rocaa_ingenieria (roto) → @rocaingenieriaoficial.

## 2026-12-24 — Precio y WhatsApp arriba, medición de contactos, snippet de la esférica (OK de Agustín)
- mu-plugin `roca-cta-top.php`: precio (granalla) y botón arriba en fichas de granalla y equipos; flotante en celular (ahí oculta Joinchat). Excluye cintas (26546) y repuestos.
- mu-plugin `roca-track-2.php` reemplaza a `roca-track.php`: whatsapp_click (AR), whatsapp_chile_click, phone_click, email_click, generate_lead.
- Yoast título y meta de 25760; guía 26873 sin «transportes incluidos».
- Respaldo y reversión: server `backups-roca/20261224-mejoras/` (REVERTIR.txt).

## 2026-12-25 — Desborde de portada en celular y meta de granalla angular (OK de Agustín)
- mu-plugin `roca-movil-fix2.php`: las flechas del carrusel de la portada sobresalían 15 px a 390 px.
- Meta de 26714: «Entrega en AMBA o con tu transporte».
- Respaldo y reversión: server `backups-roca/20261224-mejoras/` (REVERTIR.txt).

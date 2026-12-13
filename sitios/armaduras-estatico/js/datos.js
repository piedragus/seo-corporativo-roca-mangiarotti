/* =====================================================================
   DATOS DEL SITIO — Armaduras Roca
   Archivo para editar contacto, MercadoLibre, Analytics y los datos de la calculadora.
   No hay precios en el sitio (decisión comercial): no agregar.
   Guardar en UTF-8. Respetar comas y comillas.
   Si se cambia contacto/horario, correr también _build/generar.py para que se actualice
   el HTML base y los datos para Google (schema).
   ===================================================================== */
window.DATOS = {
  contacto: {
    whatsapp: "5491139016625",          // formato internacional, sin +, espacios ni guiones
    whatsapp_visible: "11 3901-6625",
    telefono: "+5491139016625",
    email: "aroca@rocaingenieria.com.ar",
    direccion: "Mendoza 4053, San Justo, La Matanza, Buenos Aires",
    codigo_postal: "B1754",
    horario: "Lunes a viernes de 8 a 17",
    zona: "AMBA (CABA y GBA)"
  },

  // Coordenadas del taller para Google (latitud, longitud). null = no se publican.
  geo: null,

  // Google Analytics 4 (mismo ID que usa el sitio actual). null para sacarlo.
  ga4: "G-V4DZ8546G9",

  // URL de la tienda en MercadoLibre. Mientras sea null, el botón queda oculto.
  mercadolibre_url: null,

  // Hierro: peso nominal en kg por metro (ADN 420 y liso pesan lo mismo por diámetro).
  hierros: [
    { diametro: 6,  kg_m: 0.222 },
    { diametro: 8,  kg_m: 0.395 },
    { diametro: 10, kg_m: 0.617 },
    { diametro: 12, kg_m: 0.888 },
    { diametro: 16, kg_m: 1.578 }
  ],

  // Calculadora
  recubrimiento_cm: 2,       // por defecto, editable por el cliente
  mandril_d: 4,              // diámetro del mandril de doblado = 4 x d (mínimo CIRSOC 201-25 para estribos)
  espiral_anclaje_vueltas: 1.5,   // vueltas extra por extremo si se tilda "anclaje"

  // Ganchos: tramo recto de cada gancho = max(factor x d, minimo_mm). "para" = formas donde se ofrece.
  ganchos: [
    { id: "135",     corto: "ganchos a 135° (6d, mín. 7,5 cm)", nombre: "135° · 6 diámetros (mín. 7,5 cm)", angulos: [135, 135], factor: 6, minimo_mm: 75, para: ["rect", "cuad", "aro"] },
    { id: "90",      corto: "ganchos a 90° (6d, mín. 7,5 cm)",  nombre: "90° · 6 diámetros (mín. 7,5 cm)",  angulos: [90, 90],   factor: 6, minimo_mm: 75, para: ["rect", "cuad", "aro"] },
    { id: "soldado", corto: "soldado, sin ganchos",             nombre: "Soldado (sin ganchos)",            angulos: [],         factor: 0, minimo_mm: 0,  para: ["rect", "cuad", "aro"] },
    { id: "135-90",  corto: "ganchos 135° + 90° (6d)",          nombre: "135° de un lado y 90° del otro",   angulos: [135, 90],  factor: 6, minimo_mm: 75, para: ["traba"] },
    { id: "135-135", corto: "ganchos 135° + 135° (6d)",         nombre: "135° de los dos lados",            angulos: [135, 135], factor: 6, minimo_mm: 75, para: ["traba"] },
    { id: "recta",   corto: "barra recta, sin ganchos",         nombre: "Barra recta (sin ganchos)",        angulos: [],         factor: 0, minimo_mm: 0,  para: ["traba"] }
  ]
};

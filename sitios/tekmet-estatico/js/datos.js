/* =====================================================================
   DATOS DEL SITIO — Tek-Met
   Archivo para editar contacto, Analytics y coordenadas.
   No hay precios en el sitio: no agregar.
   Guardar en UTF-8. Respetar comas y comillas.
   Si se cambia algo de acá, correr también  python3 -I _build/generar.py
   para que se actualice el HTML base y los datos para Google (schema).
   ===================================================================== */
window.DATOS = {
  contacto: {
    whatsapp: "5491139016625",          // formato internacional, sin +, espacios ni guiones
    whatsapp_visible: "11 3901-6625",
    telefono: "+5491139016625",
    email: "aroca@rocaingenieria.com.ar",
    direccion: "Mendoza 4053, San Justo, La Matanza, Buenos Aires",
    codigo_postal: "B1754",              // A CONFIRMAR: CPA exacto
    horario: "",                         // A CONFIRMAR. Vacío = no se muestra ni va al schema. Ej.: "Lunes a viernes de 8 a 17"
    zona: "AMBA (CABA y GBA)"
  },

  // Coordenadas del taller para Google (latitud, longitud). null = no se publican.
  geo: null,

  // Google Analytics 4 de Tek-Met. null = sin Analytics (todavía no hay propiedad creada).
  ga4: null
};

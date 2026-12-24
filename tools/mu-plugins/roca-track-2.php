<?php
/**
 * Plugin Name: Roca - medición de contactos (GA4)
 * Description: Eventos GA4 whatsapp_click (Argentina), whatsapp_chile_click (+56), phone_click, email_click y generate_lead (formulario de Divi enviado con éxito). Reemplaza a roca-track.php (2026-12-24). Para revertir: borrar este archivo y restaurar roca-track.php desde backups-roca/20261224-mejoras/.
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }

add_action( 'wp_footer', function () { ?>
<script data-nowprocket>
(function () {
	/* Espera a que gtag.js esté cargado (WP Rocket lo demora hasta la primera interacción). */
	function enviar(nombre, datos, n) {
		n = n || 0;
		if (typeof window.gtag === 'function' && window.google_tag_manager) {
			datos.page_path = location.pathname;
			datos.page_title = document.title;
			window.gtag('event', nombre, datos);
		} else if (n < 40) {
			setTimeout(function () { enviar(nombre, datos, n + 1); }, 250);
		}
	}
	/* WP Rocket puede repetir el clic al cargar los scripts demorados: no contar dos veces. */
	var ultimo = {};
	function una(nombre, datos) {
		var k = nombre + '|' + (datos.link_url || datos.form_id || ''), t = Date.now();
		if (ultimo[k] && t - ultimo[k] < 1500) return;
		ultimo[k] = t;
		enviar(nombre, datos);
	}
	document.addEventListener('click', function (e) {
		var a = e.target.closest ? e.target.closest('a[href], .joinchat__open') : null;
		if (!a) return;
		var h = a.getAttribute('href') || '';
		if (/^tel:/i.test(h)) una('phone_click', { link_url: h });
		else if (/^mailto:/i.test(h)) una('email_click', { link_url: h.split('?')[0] });
		else if (/(wa\.me\/|whatsapp\.com\/send\/?\?phone=)\+?56/i.test(h)) una('whatsapp_chile_click', { link_url: h });
		else if (/wa\.me|api\.whatsapp\.com|web\.whatsapp\.com\/send/i.test(h) || a.classList.contains('joinchat__open')) una('whatsapp_click', { link_url: h });
	}, true);
	/* Formulario de Divi: éxito = el contenedor muestra el mensaje y ya no tiene <form>. */
	function formularios() {
		document.querySelectorAll('.et_pb_contact_form_container').forEach(function (c) {
			if (!c.querySelector('form')) return;
			var obs = new MutationObserver(function () {
				var m = c.querySelector('.et-pb-contact-message');
				if (!c.querySelector('form') && m && m.textContent.trim()) {
					obs.disconnect();
					enviar('generate_lead', { form_id: c.id || 'contacto' });
				}
			});
			obs.observe(c, { childList: true, subtree: true });
		});
	}
	if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', formularios);
	else formularios();
})();
</script>
<?php }, 99 );

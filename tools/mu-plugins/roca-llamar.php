<?php
/**
 * Plugin Name: Roca - teléfono tocable
 * Description: (1) El teléfono escrito en la home y en Nosotros pasa a ser un enlace tel:. (2) El botón "Llamar" de roca-cta.php se ve solo en pantallas de celular y tablet. Solo cambia el HTML de salida. Agregado 2026-12-22. Para revertir: borrar este archivo y purgar WP Rocket.
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }
add_action( 'wp_head', function () {
	echo '<style>@media(min-width:981px){.roca-cta .roca-llamar{display:none}}</style>';
}, 99 );
add_action( 'template_redirect', function () {
	if ( is_admin() || wp_doing_ajax() || is_feed() || isset( $_GET['et_fb'] ) || ! is_page() ) { return; }
	ob_start( function ( $html ) {
		return str_replace( '<span>+54 9 11 3901-6625</span>', '<a href="tel:+5491139016625" style="color:inherit"><span>+54 9 11 3901-6625</span></a>', $html );
	} );
}, 2 );

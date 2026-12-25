<?php
/**
 * Plugin Name: Roca - portada sin desborde en celular
 * Description: La flecha "siguiente" del carrusel de la portada sobresalía 15 px antes de cargar los scripts. Agregado 2026-12-25. Para revertir: borrar este archivo y vaciar WP Rocket.
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }
add_action( 'wp_head', function () {
	if ( is_front_page() ) {
		echo '<style id="roca-movil-fix">@media(max-width:980px){.dica_divi_carousel .dica-container .swiper-button-next{transform:translateX(100%)!important}.dica_divi_carousel .dica-container .swiper-button-prev{transform:translateX(-100%)!important}}</style>';
	}
}, 99 );

<?php
/**
 * Plugin Name: Roca - precio y WhatsApp arriba en fichas
 * Description: En fichas de granalla y de equipos: precio (solo granalla) y botón de WhatsApp arriba, y botón flotante en celular (reemplaza ahí a Joinchat). No toca cintas transportadoras (26546) ni repuestos. Agregado 2026-12-24. Para revertir: borrar este archivo y vaciar WP Rocket.
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }

/* Devuelve 'granalla', 'equipo' o '' para la ficha actual. */
function roca_top_tipo() {
	static $tipo = null;
	if ( null !== $tipo ) { return $tipo; }
	if ( ! function_exists( 'is_product' ) || ! is_product() || isset( $_GET['et_fb'] ) ) { return ''; }
	$id = (int) get_queried_object_id();
	if ( 26546 === $id ) { return $tipo = ''; } // no tocar hasta 2027-01-20
	if ( in_array( $id, array( 25760, 26714 ), true ) ) { return $tipo = 'granalla'; }
	$slugs = wp_get_post_terms( $id, 'product_cat', array( 'fields' => 'slugs' ) );
	if ( is_wp_error( $slugs ) || preg_grep( '~^repuestos~', $slugs ) ) { return $tipo = ''; }
	$equipos = array( 'granalladoras', 'aspiradores-industriales', 'sistema-de-movimiento-de-materiales', 'filtracion-liquidos-industriales-filtros-bolsa-canasto' );
	return $tipo = array_intersect( $equipos, $slugs ) ? 'equipo' : '';
}

function roca_top_wa_url() {
	$id  = (int) get_queried_object_id();
	$txt = 'Hola, Roca Ingeniería. Quiero cotizar: ' . wp_specialchars_decode( get_the_title( $id ), ENT_QUOTES ) . ' (' . get_permalink( $id ) . ')';
	return 'https://wa.me/5491139016625?text=' . rawurlencode( $txt );
}

function roca_top_html( $clase ) {
	$h = '<div class="roca-top ' . $clase . '">';
	if ( 'granalla' === roca_top_tipo() ) {
		$p = wc_get_product( get_queried_object_id() );
		$h .= '<div class="roca-top-precio"><strong>USD 1,35 por kg + IVA</strong>'
			. '<span>USD 1,63 con IVA · pedidos minoristas' . ( $p && $p->is_in_stock() ? ' · En stock' : '' ) . '</span></div>';
	}
	return $h . '<a class="roca-top-wa" href="' . esc_url( roca_top_wa_url() ) . '" target="_blank" rel="noopener">Cotizar por WhatsApp</a></div>';
}

/* Escritorio: debajo del título. Celular/tablet (las columnas se apilan): debajo de las migas, antes de las fotos. */
add_filter( 'et_module_shortcode_output', function ( $out, $slug ) {
	if ( ! is_string( $out ) || ! roca_top_tipo() ) { return $out; }
	if ( 'et_pb_wc_title' === $slug ) { return $out . roca_top_html( 'roca-top-pc' ); }
	if ( 'et_pb_wc_breadcrumb' === $slug ) { return $out . roca_top_html( 'roca-top-movil' ); }
	return $out;
}, 20, 2 );

add_filter( 'body_class', function ( $c ) {
	if ( roca_top_tipo() ) { $c[] = 'roca-con-top'; }
	return $c;
} );

add_action( 'wp_head', function () {
	if ( ! roca_top_tipo() ) { return; }
	echo '<style id="roca-top-css">.roca-top{margin:12px 0 22px;clear:both}.roca-top-precio{margin-bottom:10px;line-height:1.35}'
		. '.roca-top-precio strong{display:block;font-size:24px;color:#222E48}.roca-top-precio span{display:block;font-size:14px;color:#555}'
		. '.roca-top-wa{display:inline-block;background:#25D366;color:#fff!important;padding:12px 22px;border-radius:6px;font-weight:700;line-height:1.3}'
		. '.roca-top-movil,.roca-flotante{display:none}'
		. '@media(max-width:980px){.roca-top-pc{display:none}.roca-top-movil{display:block}.roca-top-movil .roca-top-wa{display:block;text-align:center}'
		. 'body.roca-con-top .joinchat{display:none!important}'
		. '.roca-flotante{display:flex;align-items:center;position:fixed;right:14px;bottom:calc(14px + env(safe-area-inset-bottom));z-index:99990;background:#25D366;color:#fff!important;font-weight:700;font-size:16px;line-height:1;padding:16px 22px;border-radius:40px;box-shadow:0 4px 14px rgba(0,0,0,.3)}'
		. 'body.roca-con-top{padding-bottom:76px}}</style>';
}, 99 );

add_action( 'wp_footer', function () {
	if ( ! roca_top_tipo() ) { return; }
	echo '<a class="roca-flotante" href="' . esc_url( roca_top_wa_url() ) . '" target="_blank" rel="noopener" aria-label="Cotizar por WhatsApp">WhatsApp</a>';
}, 30 );

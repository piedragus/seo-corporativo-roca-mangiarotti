<?php
/**
 * Plugin Name: Roca Chile (distribuidor Caser)
 * Description: Aviso "¿Está en Chile?" con enlace a Caser Ltda. en productos y categorías que Caser vende (pedido de Agustín 2026-12-21). Borrar este archivo para revertir.
 */
if ( ! defined( 'ABSPATH' ) ) exit;

/* slug de categoría de Roca => página de caserltda.cl */
function roca_chile_mapa() {
	return array(
		'granalladoras' => 'granalladoras', 'turbina' => 'granalladoras', 'aire-comprimido' => 'granalladoras',
		'repuestos-turbinas-granallado' => 'repuestos-granalladoras', 'repuestos-tolvas-granallado' => 'repuestos-granalladoras',
		'repuestos-cabinas-aire-comprimido' => 'repuestos-granalladoras', 'fundidos' => 'repuestos-granalladoras',
		'mecanizados' => 'repuestos-granalladoras', 'recubrimientos-antiabrasivos' => 'repuestos-granalladoras',
		'accesorios-neumatica' => 'repuestos-granalladoras', 'repuestos' => 'repuestos-granalladoras',
		'aspiradores-industriales' => 'aspiradores-de-polvo', 'cartucho' => 'aspiradores-de-polvo', 'manga' => 'aspiradores-de-polvo',
		'repuestos-aspiradores-colectores-polvo' => 'aspiradores-de-polvo',
	);
}
function roca_chile_destino( $slugs ) {
	$m = roca_chile_mapa();
	foreach ( $slugs as $s ) { if ( isset( $m[ $s ] ) && $s !== 'repuestos' ) return $m[ $s ]; }
	foreach ( $slugs as $s ) { if ( isset( $m[ $s ] ) ) return $m[ $s ]; }
	return '';
}
function roca_chile_html( $dest ) {
	$url = 'https://caserltda.cl/' . $dest . '/';
	return '<div class="roca-chile" style="border-left:4px solid #d52b1e;background:#f5f6f8;padding:14px 18px;margin:14px 0;border-radius:4px;font-size:15px;line-height:1.5">'
		. '<strong>¿Está en Chile?</strong> Lo vende y atiende en Chile nuestro distribuidor <strong>Caser Ltda.</strong> (Santiago): cotización, despacho y servicio técnico en Chile.<br>'
		. '<a href="' . esc_url( $url ) . '" style="font-weight:700;color:#222E48">Ver en caserltda.cl →</a> · '
		. '<a href="https://wa.me/56962198609" target="_blank" rel="noopener" style="font-weight:700;color:#222E48">WhatsApp +56 9 6219 8609</a>'
		. '</div>';
}
add_action( 'wp_footer', function () {
	if ( ! function_exists( 'is_product' ) ) return;
	if ( is_product() ) {
		$t = wp_get_post_terms( get_the_ID(), 'product_cat', array( 'fields' => 'slugs' ) );
		$ancla = 'roca-prod-cta';
	} elseif ( is_product_category() ) {
		$o = get_queried_object(); $t = array( $o->slug ); $ancla = 'roca-cat-cta';
	} else return;
	$d = roca_chile_destino( is_array( $t ) ? $t : array() );
	if ( ! $d ) return;
	echo '<div id="roca-chile-box">' . roca_chile_html( $d ) . '</div>';
	echo "<script data-nowprocket>(function(){function f(){var a=document.getElementById('$ancla'),d=document.getElementById('roca-chile-box');if(a&&d){a.parentNode.insertBefore(d,a.nextSibling);}}if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',f);}else{f();}})();</script>";
}, 20 );

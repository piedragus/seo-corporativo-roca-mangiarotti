<?php
/**
 * Plugin Name: Roca CTA (botón WhatsApp / cotizar)
 * Description: Botón "Cotizar por WhatsApp" + mail en fichas de producto y categorías (auditoría 2026-12-08). Borrar este archivo para revertir.
 */
if ( ! defined( 'ABSPATH' ) ) exit;

function roca_cta_html( $que, $url ) {
	$tel  = '5491139016625';
	$txt  = rawurlencode( "Hola, Roca Ingeniería. Quiero cotizar: $que ($url)" );
	return '<div class="roca-cta" style="display:flex;flex-wrap:wrap;gap:10px;margin:18px 0">'
		. '<a href="https://wa.me/' . $tel . '?text=' . $txt . '" target="_blank" rel="noopener" style="background:#25D366;color:#fff;padding:12px 20px;border-radius:6px;font-weight:700;text-decoration:none">Cotizar por WhatsApp</a>'
		. '<a href="tel:+' . $tel . '" class="roca-llamar" style="background:#D46421;color:#fff;padding:12px 20px;border-radius:6px;font-weight:700;text-decoration:none">Llamar</a>'
		. '<a href="mailto:contacto@rocaingenieria.com.ar?subject=' . rawurlencode( "Consulta: $que" ) . '" style="background:#222E48;color:#fff;padding:12px 20px;border-radius:6px;font-weight:700;text-decoration:none">contacto@rocaingenieria.com.ar</a>'
		. '</div>';
}

/* Ficha de producto: se imprime en el footer y se mueve debajo de la descripción corta del layout de Divi. */
add_action( 'wp_footer', function () {
	if ( ! function_exists( 'is_product' ) || ! is_product() ) return;
	echo '<div id="roca-prod-cta">' . roca_cta_html( get_the_title(), get_permalink() ) . '</div>';
	echo "<script data-nowprocket>(function(){function f(){var s=document.querySelector('.et_pb_wc_description_0_tb_body')||document.querySelector('.et_pb_wc_description'),d=document.getElementById('roca-prod-cta');if(s&&d){s.parentNode.insertBefore(d,s.nextSibling);}}if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',f);}else{f();}})();</script>";
}, 19 );

/* Categorías de producto: Divi no dispara woocommerce_archive_description; se imprime en el footer y se mueve debajo de la grilla. */
add_action( 'wp_footer', function () {
	if ( ! function_exists( 'is_product_category' ) || ! is_product_category() ) return;
	$t = get_queried_object();
	echo '<div id="roca-cat-cta">' . roca_cta_html( $t->name, get_term_link( $t ) ) . '</div>';
	echo "<script data-nowprocket>(function(){function f(){var s=document.querySelector('.et_pb_shop'),d=document.getElementById('roca-cat-cta');if(s&&d){s.parentNode.insertBefore(d,s.nextSibling);}}if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',f);}else{f();}})();</script>";
}, 19 );

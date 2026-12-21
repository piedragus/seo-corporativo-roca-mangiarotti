<?php
$S=json_decode(file_get_contents(__DIR__."/cambios.json"),true); $ok=0; $fail=[];
foreach($S as $s){
  if($s['type']=='product_cat'){ $t=get_term_by('slug',$s['slug'],'product_cat'); $v=$t->description;
    if(strpos($v,$s['old'])===false){$fail[]=$s['slug'].':'.substr($s['old'],0,40);continue;}
    wp_update_term($t->term_id,'product_cat',['description'=>str_replace($s['old'],$s['new'],$v)]); $ok++; continue; }
  $p=get_page_by_path($s['slug'],OBJECT,$s['type']); if(!$p){$fail[]="nopost ".$s['slug'];continue;}
  $f=$s['field'];
  if($f=='yoast_desc'){ $v=get_post_meta($p->ID,'_yoast_wpseo_metadesc',true);
    if(strpos($v,$s['old'])===false){$fail[]=$s['slug'].':'.substr($s['old'],0,40);continue;}
    update_post_meta($p->ID,'_yoast_wpseo_metadesc',str_replace($s['old'],$s['new'],$v)); $ok++; continue; }
  $map=['content'=>'post_content','excerpt'=>'post_excerpt','title'=>'post_title']; $k=$map[$f];
  $p=get_post($p->ID); $v=$p->$k;
  if(strpos($v,$s['old'])===false){$fail[]=$s['slug'].':'.substr($s['old'],0,40);continue;}
  global $wpdb; $wpdb->update($wpdb->posts,[$k=>str_replace($s['old'],$s['new'],$v)],['ID'=>$p->ID]); clean_post_cache($p->ID); $ok++;
}
echo "ok=$ok fail=".count($fail)."\n".implode("\n",$fail)."\n";

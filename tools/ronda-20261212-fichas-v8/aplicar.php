<?php
// uso: wp eval-file aplicar.php <id> <dir>
$id=(int)$args[0]; $dir=$args[1];
$c=file_get_contents("$dir/$id.new.html"); $e=file_get_contents("$dir/$id.new.excerpt");
$r=wp_update_post(['ID'=>$id,'post_content'=>$c,'post_excerpt'=>$e],true);
if(is_wp_error($r)){echo "ERROR ".$r->get_error_message()."\n";exit(1);}
if(function_exists('rocket_clean_post')) rocket_clean_post($id);
echo "ok $id ".strlen($c)."\n";

<?php
// uso: wp eval-file revertir.php <id>  (restaura desde backups-roca/fichas-v8-20261212/<id>.json)
$id=(int)$args[0]; $d=json_decode(file_get_contents(__DIR__."/$id.json"),true);
wp_update_post(['ID'=>$id,'post_content'=>$d['post_content'],'post_excerpt'=>$d['post_excerpt']]);
if(function_exists('rocket_clean_post')) rocket_clean_post($id);
echo "revertido $id\n";

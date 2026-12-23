# Reemplaza en Roca las fotos sin logo viejo y corrige el Instagram. Uso: LM_SSH_PASS=… python desplegar-fotos-logo.py
import io,tarfile,glob,os
from PIL import Image,ImageOps
t=io.BytesIO();T=tarfile.open(fileobj=t,mode='w:gz')
def add(n,b): i=tarfile.TarInfo(n);i.size=len(b);T.addfile(i,io.BytesIO(b))
for f in glob.glob('fotos-originales/*.webp'): n=os.path.basename(f);add(n,open('fotos/'+n,'rb').read())
for s in ('granalladora-de-canasto-tri','granalladora-cilindros-gnc-garrafas'):
    b=io.BytesIO();ImageOps.fit(Image.open(f'fotos/{s}-1.webp').convert('RGB'),(1200,630)).save(b,'JPEG',quality=84);add(s+'-og.jpg',b.getvalue())
add('p.php',rb'''<?php
require_once ABSPATH.'wp-admin/includes/image.php'; global $wpdb; $D='/www/rocaingenieria.com.ar/tmp-logo'; $BK='/www/rocaingenieria.com.ar/backups-roca/20261223-logo/'; if(!is_dir($BK)) mkdir($BK,0700,true);
foreach(array_merge(glob("$D/*.webp"),glob("$D/*.jpg")) as $f){ $n=basename($f); $id=$wpdb->get_var($wpdb->prepare("select post_id from {$wpdb->postmeta} where meta_key='_wp_attached_file' and meta_value like %s",'%/'.$n)); if(!$id){echo "SIN ADJUNTO $n\n";continue;}
 $q=get_attached_file($id); if(!file_exists($BK.$n)) copy($q,$BK.$n); copy($f,$q); $m=wp_generate_attachment_metadata($id,$q); wp_update_attachment_metadata($id,$m); echo "$n id $id tam ".count($m['sizes']).' '.(md5_file($f)===md5_file($q)?'ok':'MAL')."\n"; }
$viejo='~https?://(www\.)?instagram\.com/rocaa_ingenieria/?(\?igshid=[A-Za-z0-9=%]+)?~'; $nuevo='https://www.instagram.com/rocaingenieriaoficial/';
if(!file_exists($BK.'instagram.json')) file_put_contents($BK.'instagram.json',json_encode(['o'=>get_option('wpseo_social'),'p'=>$wpdb->get_results("select ID,post_content from {$wpdb->posts} where post_content like '%rocaa_ingenieria%'")]));
$o=get_option('wpseo_social'); array_walk_recursive($o,function(&$v) use($viejo,$nuevo){ if(is_string($v)) $v=preg_replace($viejo,$nuevo,$v); }); update_option('wpseo_social',$o);
foreach($wpdb->get_results("select ID,post_content from {$wpdb->posts} where post_content like '%rocaa_ingenieria%'") as $r){ $c=preg_replace($viejo,$nuevo,$r->post_content,-1,$k); $wpdb->update($wpdb->posts,['post_content'=>$c],['ID'=>$r->ID]); clean_post_cache($r->ID); echo "post $r->ID cambios $k\n"; }
echo json_encode(get_option('wpseo_social')),"\n"; wp_cache_flush(); if(function_exists('rocket_clean_domain')){rocket_clean_domain();echo "cache limpia\n";}
''')
T.close()
import paramiko
c=paramiko.SSHClient();c.set_missing_host_key_policy(paramiko.AutoAddPolicy());c.connect('ssh.latincloud.app',22,'lineamagnacomar',os.environ['LM_SSH_PASS'],timeout=20)
i,o,e=c.exec_command('D=/www/rocaingenieria.com.ar/tmp-logo; mkdir -p $D && tar xzf - -C $D && cd /www/rocaingenieria.com.ar/htdocs && wp eval-file $D/p.php; rm -r $D',timeout=280)
i.write(t.getvalue());i.channel.shutdown_write();print(o.read().decode());print(e.read().decode()[-1500:])

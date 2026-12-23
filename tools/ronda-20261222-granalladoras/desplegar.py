# Publica las fichas listas (todas menos matafuegos) y repara/actualiza la categoría 66. Uso: LM_SSH_PASS=… python desplegar.py
import json,os,io,tarfile,re,sys,paramiko
from PIL import Image,ImageOps
B='https://rocaingenieria.com.ar/producto/'
P=[p for p in json.load(open('paginas.json')) if p['slug']!='granalladora-de-matafuegos']
KW={'granalladora-de-tubos':'granalladora de tubos','granalladora-cilindros-gnc-garrafas':'granalladora de garrafas','granalladora-de-chapas-vertical':'granalladora de chapas','granalladora-de-canasto-tri':'granalladora de llantas','granalladora-de-cinta-continua-belt':'granalladora de cinta continua'}
t=io.BytesIO();T=tarfile.open(fileobj=t,mode='w:gz')
def add(n,b): i=tarfile.TarInfo(n);i.size=len(b);T.addfile(i,io.BytesIO(b))
for p in P:
    p['kw']=KW[p['slug']];p['html']=re.sub(r'<a href="[^"]*granalladora-de-matafuegos/">(.*?)</a>',r'\1',p['html']).replace(': mirá la granalladora de matafuegos.','. Escribinos con las medidas.')
    p['html']=p['html'].replace('<table>','<div style="overflow-x:auto"><table>').replace('</table>','</table></div>')
    assert 'matafuegos/' not in p['html']
    for f,_ in p['archivos']: add(os.path.basename(f),open(f,'rb').read())
    m=ImageOps.fit(Image.open(p['archivos'][0][0]).convert('RGB'),(1200,630));b=io.BytesIO();m.save(b,'JPEG',quality=84);add(p['slug']+'-og.jpg',b.getvalue())
h=json.load(open('../ronda-20261207/hub.json'))['html']
def r(a,b):
    global h
    assert h.count(a)==1,(h.count(a),a);h=h.replace(a,b)
L=lambda s,x:f'<a href="{B}{s}/">{x}</a>'
fila=lambda s,x,q,p,i:f'<tr><td>{L(s,x)}</td><td>{q}</td><td>{p}</td><td>{i}</td></tr>\n'
r('asistencia técnica directa de fábrica, sin intermediarios.','asistencia técnica directa de fábrica en Argentina y, en Chile y México, por nuestros distribuidores.')
r('<tr><td>Tubos y caños</td>',fila('granalladora-de-chapas-vertical','Chapas en vertical, línea SM V','Chapas de acero que pasan paradas, las dos caras en una pasada','Continua','Turbina')+f'<tr><td>{L("granalladora-de-tubos","Tubos y caños, línea PIPE")}</td>')
i=h.index('<tr><td><a href="'+B+'cuartos-de-granallado-y-arenado/">')
h=h[:i]+fila('granalladora-cilindros-gnc-garrafas','Cilindros de GNC y garrafas, línea CIL','Cilindros y garrafas de 200 a 400 mm de diámetro','Por lotes o continua','Turbina')+fila('granalladora-de-cinta-continua-belt','Cinta continua, línea BELT','Piezas planas apoyadas: pastillas de freno, placas, losetas','Continua','Turbina')+fila('granalladora-de-canasto-tri','Canasto rotativo, líneas TRI SPI y TRI CG','Llantas y piezas sueltas de hasta 600 mm, con menor inversión','Por lotes','Turbina')+h[i:]
r('Los caños, en una máquina para tubos.',f'Los caños, en una {L("granalladora-de-tubos","máquina para tubos")}.')
r('Nuestros equipos llevan elevador de cangilones','Salvo la línea TRI, nuestros equipos llevan elevador de cangilones')
add('pub.json',json.dumps(dict(P=P,cat=h),ensure_ascii=False).encode())
add('pub.php',r'''<?php
require_once ABSPATH.'wp-admin/includes/image.php'; kses_remove_filters(); global $wpdb; $GLOBALS['D']=$D='/www/rocaingenieria.com.ar/tmp-gran'; $j=json_decode(file_get_contents("$D/pub.json"),true); $BK='/www/rocaingenieria.com.ar/backups-roca/20261222/';
$tt=$wpdb->get_row("select term_taxonomy_id,description from {$wpdb->term_taxonomy} where term_id=66 and taxonomy='product_cat'");
if(!file_exists($BK.'cat66-antes-granalladoras.html')){ file_put_contents($BK.'cat66-antes-granalladoras.html',$tt->description); file_put_contents($BK.'26990-antes.json',json_encode([get_post(26990,ARRAY_A),get_post_meta(26990)])); copy(ABSPATH.'llms.txt',$BK.'llms-antes-granalladoras.txt'); }
function sube($f,$alt,$pid){ global $D; $u=wp_upload_dir(); $e=get_posts(['post_type'=>'attachment','name'=>pathinfo($f,PATHINFO_FILENAME),'fields'=>'ids','post_status'=>'inherit']); if($e){ $q=get_attached_file($e[0]); if(!file_exists($q)){ copy("$D/$f",$q); wp_update_attachment_metadata($e[0],wp_generate_attachment_metadata($e[0],$q)); } return $e[0]; }
 $to=$u['path'].'/'.$f; copy("$D/$f",$to); $id=wp_insert_attachment(['post_title'=>$alt,'post_name'=>pathinfo($f,PATHINFO_FILENAME),'post_mime_type'=>wp_check_filetype($f)['type'],'post_status'=>'inherit'],$to,$pid); wp_update_attachment_metadata($id,wp_generate_attachment_metadata($id,$to)); update_post_meta($id,'_wp_attachment_image_alt',$alt); return $id; }
$urls=[get_term_link(66,'product_cat'),get_term_link(68,'product_cat'),home_url('/productos/')];
foreach($j['P'] as $c){ $e=get_page_by_path($c['slug'],OBJECT,'product'); $p=$e?wc_get_product($e->ID):new WC_Product_Simple();
 $p->set_name($c['t']); $p->set_slug($c['slug']); $p->set_description($c['html']); $p->set_short_description($c['corta']); $p->set_category_ids([66,68]); $p->set_catalog_visibility('visible'); if(!$e) $p->set_status('draft'); $id=$p->save();
 $im=[]; foreach($c['archivos'] as $a) $im[]=sube(basename($a[0]),$a[1],$id); $p->set_image_id($im[0]); $p->set_gallery_image_ids(array_slice($im,1));
 $og=sube($c['slug'].'-og.jpg',$c['archivos'][0][1],$id); $ou=wp_get_attachment_url($og);
 foreach(['title'=>$c['yt'],'metadesc'=>$c['ym'],'focuskw'=>$c['kw'],'primary_product_cat'=>66,'opengraph-image'=>$ou,'opengraph-image-id'=>$og,'twitter-image'=>$ou,'twitter-image-id'=>$og] as $k=>$v) update_post_meta($id,'_yoast_wpseo_'.$k,$v);
 $p->set_status('publish'); $p->save(); $urls[]=get_permalink($id); echo $id,' ',get_post_status($id),' ',get_permalink($id),' fotos ',count($im),' tablas ',substr_count(get_post_field('post_content',$id),'<table'),"\n"; }
$wpdb->update($wpdb->term_taxonomy,['description'=>$j['cat']],['term_taxonomy_id'=>$tt->term_taxonomy_id]); clean_term_cache(66,'product_cat'); echo 'cat66 tablas ',substr_count(term_description(66),'<table'),"\n";
$l=file_get_contents(ABSPATH.'llms.txt'); if(strpos($l,'granalladora-de-canasto-tri')===false){ $x=''; foreach($j['P'] as $c) $x.='- ['.$c['t'].'](https://rocaingenieria.com.ar/producto/'.$c['slug'].'/): '.$c['corta']."\n"; $m='- [Granalladora de tambor rotativo]'; if(strpos($l,$m)!==false) file_put_contents(ABSPATH.'llms.txt',str_replace($m,$x.$m,$l)); echo "llms ok\n"; }
if(function_exists('rocket_clean_files')) rocket_clean_files($urls); echo "fin\n";
'''.encode())
T.close()
c=paramiko.SSHClient();c.set_missing_host_key_policy(paramiko.AutoAddPolicy());c.connect('ssh.latincloud.app',22,'lineamagnacomar',os.environ['LM_SSH_PASS'],timeout=20)
i,o,e=c.exec_command('D=/www/rocaingenieria.com.ar/tmp-gran; mkdir -p $D && tar xzf - -C $D && cd /www/rocaingenieria.com.ar/htdocs && wp eval-file $D/pub.php; rm -r $D',timeout=280)
i.write(t.getvalue());i.flush();i.channel.shutdown_write();print(o.read().decode()[-4000:],e.read().decode()[-2500:]);c.close()

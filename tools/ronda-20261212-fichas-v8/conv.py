import json,re,sys,html
R="/home/aroca/memoria-compartida/adjuntos/gem-revisor-fichas/corrida-sitio/"
def inline(t):
    t=html.escape(t,quote=False)
    t=re.sub(r"\*\*(.+?)\*\*",r"<strong>\1</strong>",t)
    t=re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",lambda m:f'<a href="{m.group(2)}">{m.group(1)}</a>',t)
    return t
def conv(slug,pid):
    d=json.load(open(f"{pid}.json")); orig=d["post_content"]
    s=open(R+slug+".md").read()
    prop=re.search(r"## Versión propuesta\n(.*?)\n## Nota",s,re.S).group(1).strip()
    lines=prop.splitlines()
    assert lines[0].startswith("# "); lines=lines[1:]
    blocks=[];cur=[]
    for l in lines:
        if not l.strip():
            if cur: blocks.append(cur);cur=[]
        else: cur.append(l)
    if cur: blocks.append(cur)
    excerpt=inline(" ".join(blocks[0])); body=blocks[1:]
    btn=re.search(r'<p><a class="et_pb_button"[^>]*>Cotizar por WhatsApp</a></p>',orig)
    wrap='<div style="overflow-x:auto">' in orig
    out=[]
    for b in body:
        t=b[0]
        if len(b)==1 and t.strip()=="Cotizar por WhatsApp":
            if btn: out.append(btn.group(0))
            else: print("  !! sin botón original",slug)
            continue
        if t.startswith("### "): out.append(f"<h3>{inline(t[4:])}</h3>"); b=b[1:]
        elif t.startswith("## "): out.append(f"\n<h2>{inline(t[3:])}</h2>"); b=b[1:]
        if not b: continue
        if b[0].startswith("|"):
            rows=[[c.strip() for c in r.strip().strip("|").split("|")] for r in b if not re.match(r"^\|\s*:?-{3}",r)]
            if "<thead" in orig and len(rows[0])>2 or "<thead" in orig and not re.search(r'<th style="text-align:left">',orig):
                h="<thead><tr>"+"".join(f"<th>{inline(c)}</th>" for c in rows[0])+"</tr></thead><tbody>"+"".join("<tr>"+"".join(f"<td>{inline(c)}</td>" for c in r)+"</tr>" for r in rows[1:])+"</tbody>"
            else:
                h="<tbody>"+"".join(f'<tr><th style="text-align:left">{inline(r[0])}</th>'+"".join(f"<td>{inline(c)}</td>" for c in r[1:])+"</tr>" for r in rows)+"</tbody>"
            tb=f"<table>{h}</table>"; out.append(f'<div style="overflow-x:auto">{tb}</div>' if wrap else tb)
        elif all(x.startswith("- ") for x in b):
            out.append("<ul>\n"+"\n".join(f"<li>{inline(x[2:])}</li>" for x in b)+"\n</ul>")
        else:
            out.append(f"<p>{inline(' '.join(b))}</p>")
    content="\n".join(out).strip()+"\n"
    open(f"{pid}.new.html","w").write(content); open(f"{pid}.new.excerpt","w").write(excerpt)
    hr=lambda c:set(re.findall(r'href="([^"]+)"',c))
    o=hr(orig)|hr(d["post_excerpt"]); n=hr(content)|hr(excerpt)
    print(f"{slug} ({pid}): excerpt {len(d['post_excerpt'])}->{len(excerpt)}  content {len(orig)}->{len(content)}")
    for x in sorted(o-n): print("   - perdido:",x[:110])
    for x in sorted(n-o): print("   + nuevo:",x[:110])
for a in sys.argv[1:]:
    slug,pid=a.split(":"); conv(slug,pid)

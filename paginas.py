# Maakt een pagina per project, provincie, gemeente en weg, een overzicht en de sitemap. Draaien na rss.py: python3 paginas.py
# Een projectpagina stuurt bezoekers door naar de kaart. LinkedIn, WhatsApp en Google lezen er de titel en het deelplaatje.
import hashlib,json,math,os,re,shutil,time
from html import escape as E
from rss import HIER,KAART,NAAM,SITE,SRT,lees,slug,verdeel,wanneer
UIT=os.path.join(HIER,'site');MAX=150     # zoveel wegwerkmeldingen op een pagina
KL={'nu':('Al bezig','#23935a','#fff'),'geel':('Start t/m 2030','#f2c314','#231c00'),'oranje':('Start 2031 t/m 2034','#ec7a13','#231000'),'rood':('Start in 2035 of later','#c4232b','#fff'),'?':('Start onbekend','#6b7b85','#fff'),'x':('Gepauzeerd','#6b7b85','#fff')}
CSS=''':root{--bg:#f3f6f8;--p:#fff;--f:#13232e;--m:#526672;--l:#d5dee4;--a:#1c5488;--af:#fff;--k:#173a5e;--w:#7a2a90;color-scheme:light}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#0f181e;--p:#16222a;--f:#e8eff3;--m:#9fb1bc;--l:#2b3b46;--a:#6db8ec;--af:#08202f;--k:#173a5e;--w:#d99bea;color-scheme:dark}}
:root[data-theme=dark]{--bg:#0f181e;--p:#16222a;--f:#e8eff3;--m:#9fb1bc;--l:#2b3b46;--a:#6db8ec;--af:#08202f;--k:#173a5e;--w:#d99bea;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--f);font:16px/1.5 Overpass,system-ui,sans-serif}header{background:var(--k)}header a{display:flex;align-items:center;gap:12px;max-width:820px;margin:auto;padding:14px 16px;color:#fff;font-size:21px;font-weight:800;text-decoration:none}header img{width:42px;height:42px}header b{color:#ff9a3d}header::after{content:"";display:block;height:5px;background:repeating-linear-gradient(-55deg,#f07d14 0 12px,#fff 12px 24px)}
main{max-width:820px;margin:auto;padding:22px 16px 48px}h1{font-size:30px;line-height:1.15;margin:0 0 8px}h2{font-size:20px;margin:30px 0 10px}p{margin:0 0 12px}.m{color:var(--m);font-size:14.5px}a{color:var(--a)}
.kn{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0}.kn a{padding:11px 18px 9px;border-radius:8px;border:1px solid var(--l);background:var(--p);font-weight:700;text-decoration:none}.kn a:first-child{background:var(--a);border-color:var(--a);color:var(--af)}
ul{list-style:none;margin:0;padding:0}.r li{background:var(--p);border:1px solid var(--l);border-radius:9px;padding:12px 14px;margin-bottom:8px}.r b{display:block;overflow-wrap:anywhere}.r span{color:var(--m);font-size:14.5px}.r i{display:inline-block;font-style:normal;font-size:12.5px;font-weight:700;padding:3px 8px 1px;border-radius:4px;margin-bottom:4px}.r .d{color:var(--w);font-weight:700}
.kr{display:flex;flex-wrap:wrap;margin:-6px 0 14px;font-size:15px}.kr li{display:flex;align-items:center}.kr li+li::before{content:'›';color:var(--m);padding:0 9px}.kr a,.kr span{padding:6px 0}.kr span{color:var(--m)}h2 a{color:inherit}.o small{color:var(--m)}.o{columns:3 190px}.o li{padding:3px 0;break-inside:avoid}:focus-visible{outline:3px solid var(--a);outline-offset:2px}'''
def pagina(pad,titel,over,plaatje,lijf,kop='',versie=''):
    # pad telt twee mappen diep of een: op is de weg terug naar de hoofdmap
    op='../'*pad.count('/');adres=SITE+pad;beeld=f'{SITE}deel/{plaatje}.png'+(f'?v={versie}' if versie else '')
    t=f'''<!doctype html><html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(titel)} | {NAAM}</title><meta name="description" content="{E(over)}"><link rel="canonical" href="{adres}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{NAAM}"><meta property="og:locale" content="nl_NL"><meta property="og:title" content="{E(titel)}"><meta property="og:description" content="{E(over)}"><meta property="og:url" content="{adres}"><meta property="og:image" content="{beeld}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{E(titel)}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{op}favicon.svg" type="image/svg+xml"><link rel="alternate icon" href="{op}icoon-192.png"><link rel="apple-touch-icon" href="{op}icoon-180.png">{kop}<script>try{{var t=localStorage.getItem("thema");if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Overpass:wght@400;700;800&display=swap"><link rel="stylesheet" href="{op}pagina.css"></head>
<body><header><a href="{op}"><img src="{op}logo-rand.svg" alt=""><span>{NAAM[:7]}<b>{NAAM[7:]}</b></span></a></header><main>{lijf.replace('@OP@',op)}</main></body></html>'''
    m=os.path.join(UIT,'.nieuw',pad);os.makedirs(m,exist_ok=True)
    with open(os.path.join(m,'index.html'),'w',encoding='utf-8') as f:f.write(t)
plabel=lambda v:v+' (provincie)' if v in('Utrecht','Groningen') else v     # ook de naam van een gemeente
def kruimel(L):
    # Kruimelpad: (naam, pad) van boven naar beneden, het laatste is de pagina zelf. Geeft de html en de versie voor zoekmachines.
    h='<nav aria-label="Kruimelpad"><ol class="kr" style="list-style:none;padding:0">'+''.join(f'<li><a href="@OP@{u}">{E(n)}</a></li>' for n,u in L[:-1])+f'<li><span aria-current="page">{E(L[-1][0])}</span></li></ol></nav>'
    j={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':n,'item':SITE+u} for i,(n,u) in enumerate(L,1)]}
    return h,'<script type="application/ld+json">'+json.dumps(j,ensure_ascii=False).replace('<','\\u003c')+'</script>'
naam=lambda p:(p['r']+' ' if p['r'] else '')+p['n']
pslug=lambda p:slug(f"{p['r']} {p['n']} {p['a']}")
def chip(b):n,k,i=KL[b];return f'<i style="background:{k};color:{i}">{n}</i>'
def project(p):
    s=pslug(p);t=naam(p)+(f" ({p['a']})" if p['a'] and p['a'] not in p['n'] else '');plan=f"Start: {p['s']}."+(f" Klaar: {p['e']}." if p['e'] else '')
    v=hashlib.sha1(json.dumps([p['s'],p['e'],p['b'],t]).encode()).hexdigest()[:6]
    pagina(f'project/{s}/',t,f"{plan} {p['x']}",'project/'+s,f'''<h1>{E(t)}</h1><ul class="r"><li>{chip(p['b'])}<b>{E(plan)}</b><span>{SRT.get(p['k'],p['k'])}. {E(p['a'] or p['p'])}</span></li></ul><p>{E(p['x'])}</p><p class="m">Bron: <a href="{E(p['src'][1])}">{E(p['src'][0])}</a></p><p class="kn"><a href="@OP@#project={s}">Bekijk op de kaart</a></p>''',
     f'<script>location.replace("../../#project={s}")</script>',v)
def wli(w,o):
    n,soort,g,c,b,per,np,z=w[:8];a,e=per[0];dicht='dicht' in o['gevolg'][g].lower()
    return f'''<li><b><a href="@OP@#wegwerk={c[0]},{c[1]}">{E(n)}</a></b><span{' class="d"' if dicht else ''}>{E(o['gevolg'][g])}</span><span> · {'nu bezig, ' if a<=o['t'] else wanneer(a)+' '}{'tot '+wanneer(e) if e else 'einde onbekend'} · {E(o['beheer'][b])}</span></li>'''
def buren(grens):
    # Gemeenten met een gedeeld stuk grens: de grenzen zijn vereenvoudigd, dus een punt binnen 300 meter telt ook.
    V={n:[p for q in v for p in q[0]] for n,v in grens.items()};C={}
    for n,L in V.items():
        for x,y in L:C.setdefault((int(x/.0044),int(y/.0027)),set()).add(n)
    B={n:set() for n in V}
    for n,L in V.items():
        for x,y in L:
            i,j=int(x/.0044),int(y/.0027)
            for a in(-1,0,1):
                for b in(-1,0,1):B[n]|=C.get((i+a,j+b),set())
    return {n:sorted(b-{n},key=lambda m:slug(m.replace("'s-",''))) for n,b in B.items()}
def plijst(pr):return '<ul class="r">'+''.join(f'''<li>{chip(p['b'])}<b><a href="@OP@project/{pslug(p)}/">{E(naam(p))}</a></b><span>Start: {E(p['s'])}{f". Klaar: {E(p['e'])}" if p['e'] else ''}. {E(p['x'])}</span></li>''' for p in pr)+'</ul>'
def provincie(v,L,gem,P,box,o):
    # L = de gemeenten van deze provincie
    s=slug(v);ww={id(w):w for n in L for w in gem[n][0]}.values();nu=sum(w[5][0][0]<=o['t'] for w in ww)
    pr=sorted((p for p in P if v in p['p'].split(', ')),key=lambda p:('nu geel oranje rood ? x'.split().index(p['b']),p['s']));g=[p for p in pr if not p['a']]
    waar='in '+('de provincie ' if plabel(v)!=v else '')+v;mv=lambda k,a,b:f'{k} {a if k==1 else b}'
    kr,kop=kruimel([('Nederland','overzicht/'),(plabel(v),f'provincie/{s}/')])
    l=kr+f'''<h1>Wegwerkzaamheden {E(waar)}</h1><p>Nu bezig: {nu} keer wegwerk. Gepland in de komende {o['dagen']} dagen: {len(ww)-nu}. Grote projecten: {len(pr)}, waarvan {len(pr)-len(g)} van gemeenten.</p><p class="m">Bijgewerkt op {wanneer(o['t'])}. Bron van het wegwerk: NDW.</p>
<p class="kn"><a href="@OP@#kaart={','.join(f'{x:.3f}' for x in box)}">Bekijk op de kaart</a><a href="@OP@overzicht/">Andere provincies</a></p><h2>Gemeenten {E(waar)}</h2><p class="m">Achter elke gemeente staat het aantal meldingen van wegwerk.</p>{glijst(L,gem)}'''
    if g:l+=f'<h2>Grote projecten {E(waar)}</h2><p class="m">Projecten van gemeenten staan op de pagina van de gemeente.</p>'+plijst(g)
    pagina(f'provincie/{s}/','Wegwerkzaamheden '+waar,f"Wegwerk {waar} per gemeente: {mv(len(ww),'melding','meldingen')}, nu en in de komende {o['dagen']} dagen, en {mv(len(pr),'groot project','grote projecten')}. Met planning en kaart.",f'provincie/{s}',l,kop)
glijst=lambda L,gem:'<ul class="o">'+''.join(f'<li><a href="@OP@gemeente/{slug(n)}/">{E(n)}</a> <small>{len(gem[n][0])}</small></li>' for n in L)+'</ul>'
def plek(soort,n,ww,pr,box,o,buur=(),prov=''):
    s=slug(n);waar=('in ' if soort=='gemeente' else 'op de ')+n;pr=sorted(pr,key=lambda p:('nu geel oranje rood ? x'.split().index(p['b']),p['s']));nu=sum(w[5][0][0]<=o['t'] for w in ww)
    ww=sorted(ww,key=lambda w:('dicht' not in o['gevolg'][w[2]].lower(),w[5][0][0]>o['t'],w[5][0][0]));mv=lambda k,a,b:f'{k} {a if k==1 else b}'
    over=f"{mv(len(ww),'melding','meldingen')} van lokaal wegwerk {waar}, nu en in de komende {o['dagen']} dagen"+(f", en {mv(len(pr),'groot project','grote projecten')}" if pr else '')+'. Met planning, hinder en kaart.'
    kr,kop=kruimel([('Nederland','overzicht/')]+([(plabel(prov),f'provincie/{slug(prov)}/')] if prov else [])+[(n,f'{soort}/{s}/')])
    l=kr+f'''<h1>Wegwerkzaamheden {E(waar)}</h1><p>Nu bezig: {mv(nu,'keer wegwerk','keer wegwerk')}. Gepland in de komende {o['dagen']} dagen: {len(ww)-nu}.{f" Grote projecten: {len(pr)}." if pr else ''}</p><p class="m">Bijgewerkt op {wanneer(o['t'])}. Bron van het wegwerk: NDW.</p>
<p class="kn"><a href="@OP@#{f'gemeente={s}' if soort=='gemeente' else 'kaart='+','.join(f'{v:.3f}' for v in box)}">Bekijk op de kaart</a><a href="@OP@rss/{soort}/{s}.xml">Volg via RSS</a><a href="@OP@{f'provincie/{slug(prov)}/' if prov else 'overzicht/'}">{'Andere gemeenten in '+E(prov) if prov else 'Andere plaatsen en wegen'}</a></p>'''
    if pr:l+='<h2>Grote projecten</h2>'+plijst(pr)
    l+='<h2>Lokaal wegwerk</h2>'+('<ul class="r">'+''.join(wli(w,o) for w in ww[:MAX])+'</ul>' if ww else f"<p>Er zijn geen meldingen voor de komende {o['dagen']} dagen.</p>")+(f'<p class="m">Dit zijn de eerste {MAX} van {len(ww)} meldingen. Op de kaart staan ze allemaal.</p>' if len(ww)>MAX else '')
    if buur:l+='<h2>Wegwerkzaamheden in de buurt</h2><ul class="o">'+''.join(f'<li><a href="@OP@gemeente/{slug(m)}/">{E(m)}</a></li>' for m in buur)+'</ul>'
    pagina(f'{soort}/{s}/','Wegwerkzaamheden '+waar,over,f'{soort}/{s}',l,kop)
def maak(v=None,stil=False):
    o,gem,weg=v or verdeel();P=lees(KAART,'projecten.json');grens=lees(HIER,'geo','gemeenten.json');prov=lees(HIER,'geo','provincies.json');refs=lees(HIER,'geo','refs.json');N=os.path.join(UIT,'.nieuw')
    shutil.rmtree(N,ignore_errors=True);S=[pslug(p) for p in P];assert len(set(S))==len(S),'twee projecten met hetzelfde adres'
    doos=lambda q:(min(p[0] for p in q),min(p[1] for p in q),max(p[0] for p in q),max(p[1] for p in q))
    for p in P:project(p)
    B=buren(grens)
    for n,(w,pr) in gem.items():plek('gemeente',n,w,pr,doos([p for q in grens[n] for p in q[0]]),o,[m for m in B[n] if m in gem],prov[n])
    PV={v:sorted((n for n in gem if prov[n]==v),key=lambda n:slug(n.replace("'s-",''))) for v in sorted(set(prov.values()))}
    for v,L in PV.items():provincie(v,L,gem,P,doos([p for n in L for q in grens[n] for p in q[0]]),o)
    for n,(w,pr) in weg.items():plek('weg',n,w,pr,doos([p for l in refs[n] for p in l]),o)
    li=lambda s,L:'<ul class="o">'+''.join(f'<li><a href="@OP@{s}/{slug(n)}/">{E(n)}</a></li>' for n in L)+'</ul>'
    pagina('overzicht/','Wegwerkzaamheden per gemeente en per weg','Kies een provincie, gemeente of weg en zie het wegwerk van nu, de planning en de grote projecten.','site',
     '<h1>Wegwerkzaamheden per gemeente en per weg</h1><p class="kn"><a href="@OP@">Open de kaart</a></p>'+''.join(f'<h2><a href="@OP@provincie/{slug(v)}/">{E(plabel(v))}</a></h2>'+glijst(L,gem) for v,L in PV.items())+'<h2>Snelwegen</h2>'+li('weg',[n for n in weg if n[0]=='A'])+'<h2>N-wegen</h2>'+li('weg',[n for n in weg if n[0]=='N']))
    for m in('project','provincie','gemeente','weg','overzicht'):
        shutil.rmtree(os.path.join(UIT,m),ignore_errors=True);os.rename(os.path.join(N,m),os.path.join(UIT,m))
    os.rmdir(N)
    with open(os.path.join(UIT,'pagina.css'),'w') as f:f.write(CSS)
    dag=time.strftime('%Y-%m-%d')
    U=['','overzicht/']+[f'provincie/{slug(v)}/' for v in PV]+[f'gemeente/{slug(n)}/' for n in gem]+[f'weg/{slug(n)}/' for n in weg]
    with open(os.path.join(UIT,'sitemap.xml'),'w') as f:f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{dag}</lastmod></url>' for u in U)+'</urlset>')
    if not stil:print(len(P),'projectpagina\'s,',len(PV),'provincies,',len(gem),'gemeenten,',len(weg),'wegen')
if __name__=='__main__':maak()

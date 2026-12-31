# Maakt de deelplaatjes (open graph, 1200x630) per project, provincie, gemeente en weg, en de iconen van de site.
# Draaien na bouw.py: python3 plaatjes.py            (nodig: Pillow en shapely, zie requirements.txt)
import json,os,re,shutil,sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageColor,ImageDraw,ImageFont
from rss import HIER,KAART,NAAM,SITE,lees,slug
UIT=os.path.join(HIER,'site','deel');Z=2;W,H=1200,630     # Z = eerst twee keer zo groot tekenen, voor gladde randen
KOP,GEEL,INKT,GRIJS,LUCHT='#173a5e','#f2c314','#13232e','#526672','#eef3f6'
KL={'nu':('#23935a','#fff','Al bezig'),'geel':('#f2c314','#231c00','Start t/m 2030'),'oranje':('#ec7a13','#231000','Start 2031 t/m 2034'),'rood':('#c4232b','#fff','Start in 2035 of later'),'?':('#6b7b85','#fff','Start onbekend'),'x':('#6b7b85','#fff','Gepauzeerd')}
_f={}
def F(d,n):
    if(d,n) not in _f:_f[d,n]=ImageFont.truetype(os.path.join(HIER,'geo','font',f'overpass-latin-{d}-normal.woff2'),n*Z)
    return _f[d,n]
def icoon(d,soort,x,y,g,kleur,dik=2.7):
    # Zelfde vorm als i-weg en i-trein in page.html (raster van 24)
    k=g/24;P=lambda *p:[(x+a*k,y+b*k) for a,b in p];w=round(dik*k)
    def lijn(*p):
        q=P(*p);d.line(q,fill=kleur,width=w,joint='curve')
        for a,b in q:d.ellipse([a-w/2,b-w/2,a+w/2,b+w/2],fill=kleur)
    if soort=='weg':
        for l in(((8.5,3),(4,21)),((15.5,3),(20,21)),((12,4),(12,7)),((12,11),(12,14)),((12,18),(12,21))):lijn(*l)
    elif soort=='fiets':
        for m in(6,18):
            (a,b),(c,e)=P((m-3.7-dik/2,12.3-dik/2),(m+3.7+dik/2,19.7+dik/2));d.ellipse([a,b,c,e],outline=kleur,width=w)
        for l in(((6,16),(9.2,9.5),(15.3,9.5),(12,16),(6,16)),((9.2,9.5),(12,16)),((18,16),(14.5,5.5),(17,5.5)),((7.5,6.5),(10.5,6.5))):lijn(*l)
    else:
        (a,b),(c,e)=P((5-dik/2,3-dik/2),(19+dik/2,17+dik/2));d.rounded_rectangle([a,b,c,e],radius=4*k,outline=kleur,width=w)
        for l in(((5,10.5),(19,10.5)),((8.5,17),(6,21)),((15.5,17),(18,21))):lijn(*l)
ORANJE='#f07d14'
def logo(im,x,y,h):
    # geo/logo-rand.png komt uit kaartdata/logo.py
    g=Image.open(os.path.join(HIER,'geo','logo-rand.png')).convert('RGBA').resize((h,h),Image.LANCZOS);im.paste(g,(x,y),g)
def tekst(d,x,y,t,f,kleur,anker='ls'):d.text((x*Z,y*Z),t,font=f,fill=kleur,anchor=anker)
def regels(t,f,b):
    r=['']
    for w in re.findall(r'\S+',t):
        n=(r[-1]+' '+w).strip()
        if f.getlength(n)<=b*Z or not r[-1]:r[-1]=n
        else:r.append(w)
    return r
def omtrek():
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    g=unary_union([Polygon(q[0]).buffer(.004) for v in lees(HIER,'geo','gemeenten.json').values() for q in v if len(q[0])>3]).simplify(.006)
    return [list(p.exterior.coords) for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.area>.0008]
MX,MY,MS=3.33,53.60,139     # linkerbovenhoek van de kaart en schaal
def op(p):return((792+(p[0]-MX)*.61*MS)*Z,(152+(MY-p[1])*MS)*Z)
_basis=None
def basis(om):
    # Kop met logo en naam, en rechts een kaartje van Nederland
    global _basis
    if _basis is None:
        im=Image.new('RGB',(W*Z,H*Z),LUCHT);d=ImageDraw.Draw(im)
        for r in om:d.polygon([op(p) for p in r],fill='#fff')
        for f in lees(HIER,'geo','water_lo.json')['features']:
            g=f['geometry']
            for q in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']):
                d.polygon([op(p) for p in q[0]],fill=LUCHT)
                for e in q[1:]:
                    if 4.6<e[0][0]<6 and 52.2<e[0][1]<53.2:d.polygon([op(p) for p in e],fill='#fff')     # eilanden in het IJsselmeer
        for r in om:d.line([op(p) for p in r],fill='#b9c8d1',width=2*Z)
        d.rectangle([0,0,W*Z,116*Z],fill=KOP);logo(im,56*Z,13*Z,82*Z);f=F(800,50);tekst(d,156,73,NAAM[:7],f,'#fff');tekst(d,156+f.getlength(NAAM[:7])/Z,73,NAAM[7:],f,'#ff9a3d')
        d.rectangle([0,107*Z,W*Z,116*Z],fill='#fff')
        for x in range(-12,W,40):d.polygon([(a*Z,b*Z) for a,b in((x,116),(x+20,116),(x+27,107),(x+7,107))],fill=ORANJE)
        _basis=im
    return _basis.copy()
def bewaar(im,pad):
    # 96 kleuren houdt het bestand klein; de vaste kleuren zetten we daarna precies goed
    q=im.resize((W,H),Image.LANCZOS).quantize(96,method=Image.Quantize.MAXCOVERAGE,dither=Image.Dither.NONE);p=q.getpalette()
    for k in(LUCHT,KOP,'#ffffff',INKT,GEEL,ORANJE,'#ff9a3d'):
        k=ImageColor.getrgb(k);n=min(range(0,len(p),3),key=lambda i:sum((p[i+c]-k[c])**2 for c in range(3)))
        if sum((p[n+c]-k[c])**2 for c in range(3))<1200:p[n:n+3]=k     # alleen als de kleur echt voorkomt
    q.putpalette(p);q.save(os.path.join(UIT+'.nieuw',pad+'.png'),optimize=True)
def schild(d,x,y,nr,h):
    f=F(800,round(h*.62));b=f.getlength(nr)/Z+h*.5;k='#c4232b' if nr[0]=='A' else GEEL
    d.rounded_rectangle([x*Z,y*Z,(x+b)*Z,(y+h)*Z],radius=9*Z,fill=k);d.text(((x+b/2)*Z,(y+h*.56)*Z),nr,font=f,fill='#fff' if nr[0]=='A' else INKT,anchor='mm');return b
def punt(d,p,k,r=13):
    x,y=op(p);d.ellipse([x-(r+5)*Z,y-(r+5)*Z,x+(r+5)*Z,y+(r+5)*Z],fill='#fff',outline=INKT,width=2*Z);d.ellipse([x-r*Z,y-r*Z,x+r*Z,y+r*Z],fill=k)
def titel(d,t,y,ruimte,b=690):
    for n in(72,64,56,50,44,38,33):
        r=regels(t,F(800,n),b)
        if len(r)*n*1.12<=ruimte and all(F(800,n).getlength(q)<=b*Z for q in r):break
    for i,q in enumerate(r):tekst(d,56,y+n*.86+i*n*1.12,q,F(800,n),INKT)
def project(a):
    p,om=a;im=basis(om);d=ImageDraw.Draw(im);k,i,naam=KL[p['b']];s={'weg':'weg','ov':'trein'}.get(p['t'],p['t'])
    d.rounded_rectangle([56*Z,152*Z,(56+84)*Z,(152+84)*Z],radius=(42 if s!='weg' else 14)*Z,corners=None if s!='fiets' else (True,False,True,False),fill=k);icoon(d,s,72*Z,168*Z,52*Z,i)
    tekst(d,160,186,{'weg':'Wegproject','trein':'Ov-project','fiets':'Fietsproject'}[s],F(700,27),GRIJS);tekst(d,160,224,naam,F(800,30),INKT);x=170+F(800,30).getlength(naam)/Z+14
    for nr in re.findall(r'\b[AN]\d+\b',p['r'])[:2]:x+=schild(d,x,193,nr,42)+10
    titel(d,p['n']+(f" ({p['a']})" if p['a'] and p['a'] not in p['n'] else ''),268,222);x=56
    for kop,w in(('Start',p['s']),('Klaar',p['e'])):
        if not w:continue
        r=regels(w,F(700,30),330)
        if len(r)>1:r=[r[0]+' …']
        tekst(d,x,540,kop,F(700,24),GRIJS);tekst(d,x,580,r[0],F(700,30),INKT);x+=max(210,F(700,30).getlength(r[0])/Z+44)
    punt(d,p['c'],k);bewaar(im,'project/'+slug(f"{p['r']} {p['n']} {p['a']}"))
def plek(a):
    soort,n,vorm,om=a;im=basis(om);d=ImageDraw.Draw(im)
    if soort!='weg':
        for q in vorm:d.polygon([op(p) for p in q[0]],fill=KL['nu'][0],outline=KL['nu'][0],width=3*Z)
        x=[p[0] for q in vorm for p in q[0]];y=[p[1] for q in vorm for p in q[0]]
        if max(x)-min(x)<.2:punt(d,((min(x)+max(x))/2,(min(y)+max(y))/2),KL['nu'][0],9)
    else:
        for l in vorm:d.line([op(p) for p in l],fill='#c4232b' if n[0]=='A' else '#e0a900',width=7*Z,joint='curve')
    tekst(d,56,206,'Wegwerk en projecten '+{'weg':'op de','gemeente':'in','provincie':'in de provincie'}[soort],F(700,34),GRIJS)
    titel(d,n,236,230);tekst(d,56,540,'Nu bezig en gepland',F(700,30),INKT);tekst(d,56,582,'Bekijk het op de kaart',F(700,26),GRIJS);bewaar(im,f'{soort}/{slug(n)}')
def algemeen(P,om):
    im=basis(om);d=ImageDraw.Draw(im)
    for p in P:
        if not p['a']:x,y=op(p['c']);r=6*Z;d.ellipse([x-r,y-r,x+r,y+r],fill=KL[p['b']][0],outline='#fff',width=Z)
    titel(d,'Wegwerk en ov-projecten in Nederland',190,260);tekst(d,56,540,'Wat is nu bezig en wat komt eraan?',F(700,30),INKT);tekst(d,56,582,'Voor heel Nederland, tot na 2030',F(700,26),GRIJS);bewaar(im,'site')
def iconen():
    for n,g in(('icoon-192',192),('icoon-512',512),('icoon-180',180)):
        im=Image.open(os.path.join(HIER,'geo','logo-vol.png')).convert('RGB');im.resize((g,g),Image.LANCZOS).save(os.path.join(HIER,'site',n+'.png'),optimize=True)
    json.dump({'name':NAAM,'short_name':NAAM,'description':'Wegwerk en ov-projecten in Nederland op de kaart','lang':'nl','start_url':'./','scope':'./','display':'standalone','background_color':'#f3f6f8','theme_color':KOP,'icons':[{'src':f'icoon-{g}.png','sizes':f'{g}x{g}','type':'image/png','purpose':d} for g in(192,512) for d in('any','maskable')]},open(os.path.join(HIER,'site','app.webmanifest'),'w'),ensure_ascii=False)
def maak():
    P=lees(KAART,'projecten.json');om=omtrek();shutil.rmtree(UIT+'.nieuw',ignore_errors=True)
    for s in('project','provincie','gemeente','weg'):os.makedirs(os.path.join(UIT+'.nieuw',s))
    refs=lees(HIER,'geo','refs.json');G=lees(HIER,'geo','gemeenten.json');pv=lees(HIER,'geo','provincies.json');L=[('gemeente',n,v,om) for n,v in G.items()]+[('provincie',v,[q for n in G if pv[n]==v for q in G[n]],om) for v in sorted(set(pv.values()))]+[('weg',q,l,om) for q,l in refs.items() if re.fullmatch(r'[AN]\d+',q)]
    with ProcessPoolExecutor(min(4,os.cpu_count() or 1)) as ex:list(ex.map(project,[(p,om) for p in P],chunksize=20));list(ex.map(plek,L,chunksize=20))
    algemeen(P,om);iconen();shutil.rmtree(UIT,ignore_errors=True);os.rename(UIT+'.nieuw',UIT);print(len(P)+len(L)+1,'deelplaatjes')
if __name__=='__main__':maak()

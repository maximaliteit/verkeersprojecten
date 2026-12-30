# Maakt RSS-feeds per gemeente en per weg uit site/kaart/wegwerk.json en site/kaart/projecten.json.
# Draaien na wegwerk.py en bouw.py: python3 rss.py            (heeft alleen Python zelf nodig)
# Elke gemeente en weg houdt altijd een feed, ook zonder werk: het adres mag nooit verdwijnen voor wie hem volgt.
import hashlib,json,math,os,re,shutil,sys,time,unicodedata
from datetime import datetime,timezone
from email.utils import format_datetime
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo
HIER=os.path.dirname(os.path.abspath(__file__));KAART=os.path.join(HIER,'site','kaart');UIT=os.path.join(HIER,'site','rss')
SITE=os.environ.get('SITE_ADRES','https://maximaliteit.github.io/verkeersprojecten/')     # aanpassen bij een eigen domein
NAAM='Wegwerkradar'
MND='jan feb mrt apr mei jun jul aug sep okt nov dec'.split();SRT={'Aanleg':'Aanleg en uitbreiding','Onderhoud':'Onderhoud en vervanging','Afsluiting':'Tijdelijke afsluiting'}
def slug(t):
    # Zelfde regels als slug() in app.js, want hier komen de links naar projecten vandaan
    t=''.join(c for c in unicodedata.normalize('NFD',t.lower()) if not '\u0300'<=c<='\u036f')
    return re.sub('^-|-$','',re.sub('[^a-z0-9]+','-',t))
def lees(*p):
    with open(os.path.join(*p)) as f:return json.load(f)
def wanneer(m):
    d=datetime.fromtimestamp(m*60,ZoneInfo('Europe/Amsterdam'));return f'{d.day} {MND[d.month-1]} {d.year} {d:%H:%M}'
class Gemeenten:
    def __init__(s,g):
        s.g=[(n,min(p[0] for q in v for p in q[0]),min(p[1] for q in v for p in q[0]),max(p[0] for q in v for p in q[0]),max(p[1] for q in v for p in q[0]),v) for n,v in g.items()]
    def bij(s,x,y):
        for n,a,b,c,d,v in s.g:
            if a<=x<=c and b<=y<=d and any(sum(s.ring(r,x,y) for r in q)%2 for q in v):return n
    @staticmethod
    def ring(r,x,y):
        o=False
        for (a,b),(c,d) in zip(r,r[1:]+r[:1]):
            if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:o=not o
        return o
class Wegen:
    # Wegnummers uit geo/refs.json. Een lijn hoort bij een weg als het grootste deel er vlak langs loopt.
    def __init__(s,refs):
        s.v={};s.n=sorted((q for q in refs if re.fullmatch(r'[AN]\d+',q)),key=lambda q:(q[0],int(q[1:])))
        for q in s.n:
            for l in refs[q]:
                for a,b in zip(l,l[1:]):
                    k=int(math.dist(a,b)/.0002)+1
                    for i in range(k+1):
                        p=(a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k);s.v.setdefault((int(p[0]*1000),int(p[1]*1500)),set()).add((round(p[0],5),round(p[1],5),q))
    def bij(s,lijnen):
        P=[]
        for l in lijnen:
            for a,b in zip(l,l[1:]):
                k=int(math.dist(a,b)/.0003)+1;P+=[(a[0]+(b[0]-a[0])*(i+.5)/k,a[1]+(b[1]-a[1])*(i+.5)/k) for i in range(k)]
        if len(P)<4:return set()
        t={}
        for x,y in P:
            for q in{q for i in(-1,0,1) for j in(-1,0,1) for a,b,q in s.v.get((int(x*1000)+i,int(y*1500)+j),()) if math.hypot((a-x)*.61,b-y)<.00016}:t[q]=t.get(q,0)+1
        return{q for q,n in t.items() if n>=.7*len(P)}
def item(titel,link,tekst,kenmerk,datum=None):
    d=f'<pubDate>{format_datetime(datetime.fromtimestamp(datum*60,timezone.utc))}</pubDate>' if datum else ''
    return f'<item><title>{escape(titel)}</title><link>{escape(link)}</link><guid isPermaLink="false">{kenmerk}</guid>{d}<description>{escape(tekst)}</description></item>'
def werk(w,o):
    n,soort,g,c,b,per,np,z,l,kid,sinds=(w+[0]*11)[:11];a,e=per[0];nu=o['t']
    if not kid:kid=hashlib.sha1(json.dumps([n,c]).encode()).hexdigest()[:10]
    t=wanneer(a)+(' tot '+wanneer(e) if e else ', einde onbekend')+(f'. Daarna vaker, tot {wanneer(z)}' if np>1 and z>e else '')
    # Datum van de melding: ingevoerd, of het moment waarop hij 30 dagen voor de start in beeld kwam
    d=min(nu,max(sinds or 0,a-o['dagen']*1440))
    return d,item(f"{n}: {o['gevolg'][g].lower()}",f'{SITE}#wegwerk={c[0]},{c[1]}',f"Wanneer: {t}. Gevolg: {o['gevolg'][g].lower()}. Werk: {soort.lower()}. Beheerder: {o['beheer'][b]}. Bron: NDW.",'ndw-'+kid,d)
def project(d):
    s=slug(f"{d['r']} {d['n']} {d['a']}");k=hashlib.sha1(json.dumps([d['s'],d['e']]).encode()).hexdigest()[:6]     # andere planning = nieuw bericht
    return item(f"{(d['r']+' ') if d['r'] else ''}{d['n']}: start {d['s']}",f'{SITE}#project={s}',f"Start: {d['s']}."+(f" Klaar: {d['e']}." if d['e'] else '')+f" Werk: {SRT[d['k']].lower()}. {d['x']} Bron: {d['src'][0]}.",f'project-{s}-{k}')
def feed(pad,titel,over,items,nu):
    adres=f'{SITE}rss/{pad}'
    x=f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>{escape(titel)}</title><link>{SITE}</link><atom:link href="{adres}" rel="self" type="application/rss+xml"/><description>{escape(over)}</description><language>nl</language><lastBuildDate>{format_datetime(datetime.fromtimestamp(nu*60,timezone.utc))}</lastBuildDate><ttl>60</ttl>\n'+'\n'.join(items)+'\n</channel></rss>\n'
    with open(os.path.join(UIT+'.nieuw',pad),'w',encoding='utf-8') as f:f.write(x)
def verdeel():
    # Verdeelt wegwerk en projecten over gemeenten en wegen: {naam:(wegwerk,projecten)}. Ook gebruikt door paginas.py.
    o=lees(KAART,'wegwerk.json');P=lees(KAART,'projecten.json');grens=lees(HIER,'geo','gemeenten.json');G=Gemeenten(grens);W=Wegen(lees(HIER,'geo','refs.json'))
    gem={n:([],[]) for n in grens};weg={q:([],[]) for q in W.n}
    for d in P:
        if d['a']:gem[d['a']][1].append(d)
        for q in set(re.findall(r'\b[AN]\d+\b',d['r'])):
            if q in weg:weg[q][1].append(d)
    for w in o['w']:
        g=G.bij(*w[3])
        if g:gem[g][0].append(w)
        for q in{x.replace(' ','') for x in re.findall(r'\b[AN] ?\d{1,3}\b',w[0])}|W.bij((w[8] if len(w)>8 else 0) or []):
            if q in weg:weg[q][0].append(w)
    return o,gem,weg
def maak(stil=False):
    v=o,gem,weg=verdeel()
    shutil.rmtree(UIT+'.nieuw',ignore_errors=True);I=dict(gemeenten=[],wegen=[])
    for soort,B in(('gemeente',gem),('weg',weg)):
        os.makedirs(os.path.join(UIT+'.nieuw',soort))
        for n,(ww,pr) in B.items():
            f=f'{soort}/{slug(n)}.xml';ww=sorted((werk(w,o) for w in ww),key=lambda i:-i[0]);pr=[project(d) for d in pr]
            feed(f,f'{NAAM}: {n}',f"Wegwerk en projecten {'in' if soort=='gemeente' else 'op de'} {n}, nu en in de komende {o['dagen']} dagen.",[i for _,i in ww]+pr,o['t'])
            I['gemeenten' if soort=='gemeente' else 'wegen'].append([n,f,len(ww),len(pr)])
    with open(os.path.join(UIT+'.nieuw','lijst.json'),'w') as f:json.dump(I,f,ensure_ascii=False,separators=(',',':'))
    shutil.rmtree(UIT,ignore_errors=True);os.rename(UIT+'.nieuw',UIT)
    if not stil:print(len(gem),'gemeenten,',len(weg),'wegen; meldingen met gemeente',sum(len(v[0]) for v in gem.values()),'van',len(o['w']),'; met weg',sum(len(v[0]) for v in weg.values()))
    return v
if __name__=='__main__':maak()

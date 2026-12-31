# Haalt actueel en gepland werk aan het spoor op en schrijft site/kaart/spoorwerk.json.
# Draaien: python3 spoorwerk.py            (heeft alleen Python zelf nodig, geen extra pakketten)
# Bron: de open reisinformatie van NS en andere vervoerders (NDOV), verspreid door OVapi/OpenOV als GTFS-realtime.
# Dat zijn dezelfde berichten als op ns.nl onder Actueel en Gepland. Er is geen sleutel of account voor nodig.
import collections,hashlib,heapq,json,math,os,re,sys,time,urllib.request
HIER=os.path.dirname(os.path.abspath(__file__));UIT=os.path.join(HIER,'site','kaart','spoorwerk.json')
URLS=['https://gtfs.openov.nl/gtfs-rt/alerts.pb','https://gtfs.ovapi.nl/nl/alerts.pb']
MINSTENS=5          # minder meldingen dan dit? Dan klopt er iets niet en blijft het oude bestand staan.
# De eerste drie tellen als 'geen treinen', net als 'weg dicht' bij wegwerk
GEVOLG=['Bussen in plaats van treinen','Geen treinen','Vervangend vervoer','Geen Sprinters','Geen Intercity\'s','Minder treinen','Aangepaste dienstregeling','Alleen internationale treinen anders']
# Waar het spoor de grens over gaat, voor trajecten naar een station in het buitenland
GRENS={'aken':(6.0826,50.8716),'aachen hbf':(6.0826,50.8716),'luik guillemins':(5.6930,50.7560),'emmerich (d)':(6.1130,51.8880)}
with open(os.path.join(HIER,'geo','stations.json')) as f:STATION={k.lower():(k,v) for k,v in json.load(f).items()}
def station(n):
    n=n.strip(' .,').lower().replace('a/d','aan den');return STATION.get(n) or STATION.get(n+' centraal')
# ---------- GTFS-realtime is protobuf: hier een kleine lezer, zodat er geen extra pakket nodig is ----------
def getal(b,i):
    r=s=0
    while True:
        c=b[i];i+=1;r|=(c&127)<<s;s+=7
        if c<128:return r,i
def velden(b):
    i=0;o=collections.defaultdict(list)
    while i<len(b):
        k,i=getal(b,i);t=k&7
        if t==0:x,i=getal(b,i)
        elif t in(1,2,5):
            l={1:8,5:4}.get(t)
            if t==2:l,i=getal(b,i)
            x=b[i:i+l];i+=l
        else:raise ValueError('onbekend veld')
        o[k>>3].append(x)
    return o
def tekst(b):
    # Vertaalde tekst: neem Nederlands, en anders de eerste
    T=[(v[2][0].decode() if v[2] else 'nl',v[1][0].decode()) for v in map(velden,velden(b)[1]) if v[1]]
    return ' '.join(next((t for l,t in T if l=='nl'),T[0][1] if T else '').split())
# ---------- spoornet ----------
class Spoor:
    def __init__(s,stap=.002,sprong=.005):
        with open(os.path.join(HIER,'geo','lijnen.json')) as f:L=json.load(f)['spoor']+[[[6.50116,52.79934],[6.50665,52.81454]]]       # dit stuk bij Hoogeveen ontbreekt in de tegels
        s.p=[];s.b=collections.defaultdict(list);s.v=collections.defaultdict(list);s.c=sprong
        for l in L:
            for n,(a,b) in enumerate(zip(l,l[1:])):
                k=int(math.dist(a,b)/stap)+1
                if not n:s.punt(a)
                for i in range(1,k+1):
                    s.punt((a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k));j=len(s.p)-1;d=s.af(s.p[j],s.p[j-1]);s.b[j].append((j-1,d));s.b[j-1].append((j,d))
        for i,p in enumerate(s.p):
            for j,d in s.rond(p,sprong):
                if j>i:s.b[i].append((j,d*4));s.b[j].append((i,d*4))
    af=staticmethod(lambda a,b:math.hypot((a[0]-b[0])*.61,a[1]-b[1]))
    def punt(s,p):s.v[int(p[0]/s.c),int(p[1]/s.c)].append(len(s.p));s.p.append(tuple(p))
    def rond(s,p,r):
        n=int(r/s.c/.61)+1;x,y=int(p[0]/s.c),int(p[1]/s.c)
        return[(j,d) for a in range(x-n,x+n+1) for b in range(y-n,y+n+1) for j in s.v.get((a,b),()) for d in[s.af(p,s.p[j])] if d<r]
    def bij(s,p):return min(((d,j) for j,d in s.rond(p,.02)),default=(0,None))[1]
    def route(s,a,b):
        i,t=s.bij(a),s.bij(b)
        if i is None or t is None:return None
        D={i:0};V={};h=[(0,i)]
        while h:
            d,n=heapq.heappop(h)
            if n==t:break
            if d>D[n]:continue
            for m,w in s.b[n]:
                if d+w<D.get(m,9e9):D[m]=d+w;V[m]=n;heapq.heappush(h,(d+w,m))
        if t not in D or D[t]>2*s.af(a,b)+.05:return None       # een grote omweg betekent dat de lijn hier niet klopt
        r=[t]
        while r[-1]!=i:r.append(V[r[-1]])
        return[s.p[n] for n in reversed(r)]
def dun(l,tol=.0002):
    if len(l)<3:return l
    a,b=l[0],l[-1];dx,dy=b[0]-a[0],b[1]-a[1];n=dx*dx+dy*dy;m=k=0
    for i in range(1,len(l)-1):
        t=max(0,min(1,((l[i][0]-a[0])*dx+(l[i][1]-a[1])*dy)/n)) if n else 0;d=math.hypot(l[i][0]-a[0]-t*dx,l[i][1]-a[1]-t*dy)
        if d>m:m,k=d,i
    return dun(l[:k+1],tol)[:-1]+dun(l[k:],tol) if m>tol else[a,b]
def midden(l):
    w=[Spoor.af(a,b) for a,b in zip(l,l[1:])];h=sum(w)/2
    for (a,b),d in zip(zip(l,l[1:]),w):
        if h<=d:t=h/d if d else 0;return[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]
        h-=d
    return list(l[-1])
# ---------- berichten ----------
def gevolg(t):
    t=t.lower()
    if 'internationale dienstregeling' in t:return 7
    for w,g in(('geen treinen',1),('geen sprinters',3),('geen intercity',4),('minder treinen',5),('vervangend vervoer',2)):
        if w in t:return g
    if 'bussen' in t:return 2 if 'van, via en naar' in t else 0
    return 6
def lees(b,nu):
    d=velden(b);t=velden(d[1][0])[3][0];G={};tel=collections.Counter();geen=[]
    for e in map(velden,d[2]):
        if not e[5]:continue
        a=velden(e[5][0]);x=tekst(a[11][0]) if a[11] else '';kop=tekst(a[10][0]) if a[10] else ''
        m=re.match(r'Door ((?:herstel)?werkzaamheden)(?: elders)?: (.+)$',x)
        if not m or len(x)>600:continue
        # Alleen berichten over treinen: die komen uit het systeem van NS en ProRail
        if not e[1][0].startswith(b'I+:'):tel['geen trein']+=1;continue
        per=[(p[1][0]//60 if p[1] else 0,p[2][0]//60 if p[2] else 0) for p in map(velden,a[1])]
        per=[p for p in per if p[1]>nu or not p[1]]
        if not per:tel['voorbij']+=1;continue
        tel['bericht']+=1;z=m[2].rstrip('.')
        k=(kop.rstrip(' .'),z);g=G.setdefault(k,dict(kop=k[0],tekst=z,per=set(),id=e[1][0].decode()));g['per'].update(per)
    net=Spoor();uit=[]
    for g in G.values():
        z=g['tekst'];S=[(*m,gevolg(s)) for s in re.split(r' en (?=tussen )',z) for m in re.findall(r'\btussen (.+?) en (.+?)(?= rijd| is | worden | zijn |$)',s)];V=[q[2] for q in S] or [gevolg(z)];v=min(V);lijnen=[];namen=[];plek=None
        for a,b,gv in S:
            A,B=station(a),station(b);ga,gb=GRENS.get(a.lower()),GRENS.get(b.lower())
            namen.append(f'{a} - {b}')
            if gv!=7 and (A or B) and (A or ga) and (B or gb):
                l=net.route(A[1] if A else ga,B[1] if B else gb)
                if l:lijnen.append([gv,[[round(q,5) for q in p] for p in dun(l)]])
            if not plek and (A or B):plek=(B or A)[1] if v==7 else (A or B)[1]
        if not S:
            for n in re.findall(r'van, via en naar (.+?)(?= rijd| is |$)',z)[:1]:
                if station(n):plek=station(n)[1];namen=[station(n)[0]]
        if not plek:
            # Werk in het buitenland: zet het teken bij het laatste Nederlandse station van de treinroute
            K=[s for n in re.split(r' - |; ',g['kop']) for s in[station(n)] if s]
            if K:plek=K[-1][1]
        if not plek:geen.append(g['kop']+': '+z);continue
        # Het teken staat midden op het traject met de meeste hinder
        c=midden(max(lijnen,key=lambda q:(-q[0],sum(map(Spoor.af,q[1],q[1][1:]))))[1]) if lijnen else plek
        # Werk op dezelfde plek met dezelfde hinder, maar op andere dagen, is al samengevoegd: per is de lijst met tijdvakken
        per=sorted(g['per']);uit.append([' en '.join(dict.fromkeys(namen)) if 0<len(set(namen))<3 else g['kop'],v,[round(q,5) for q in c],per,z[0].upper()+z[1:]+'.',int(len(set(V))>1),lijnen or 0,hashlib.sha1(json.dumps([g['kop'],z]).encode()).hexdigest()[:10],g['kop']])
    uit.sort(key=lambda r:(r[3][0][0],r[0]));tel['op de kaart']=len(uit)
    return dict(t=t//60,gevolg=GEVOLG,w=uit),tel,geen
def ververs(stil=False):
    fout=None
    for u in URLS:
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'verkeerskaart/1.0'}),timeout=30) as r:b=r.read(20_000_000)
            o,tel,geen=lees(b,int(time.time()//60));break
        except Exception as e:fout=e
    else:raise RuntimeError(fout)
    if len(o['w'])<MINSTENS:raise RuntimeError(f"maar {len(o['w'])} meldingen, het oude bestand blijft staan")
    with open(UIT+'.nieuw','w') as f:json.dump(o,f,ensure_ascii=False,separators=(',',':'))
    os.replace(UIT+'.nieuw',UIT)
    for g in geen:print('Geen plek gevonden:',g)
    if not stil:print(len(o['w']),'keer spoorwerk,',round(os.path.getsize(UIT)/1e3),'kB',dict(tel))
    return len(o['w'])
if __name__=='__main__':
    try:ververs()
    except Exception as e:sys.exit(f'Spoorwerk ophalen is mislukt: {e}')

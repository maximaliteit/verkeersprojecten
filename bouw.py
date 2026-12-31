import json,math,heapq,re,collections
import numpy as np
from scipy.spatial import cKDTree
exec(open('projecten.py').read())
from shapely.geometry import LineString,MultiLineString,Point,box
from shapely.ops import unary_union,linemerge,nearest_points
from collections import defaultdict
def mk(lines,step,join):
    pts=[];adj=defaultdict(list)
    for l in lines:
        prev=None
        for a_,b_ in zip(l,l[1:]+[None]):
            seg=[a_]
            if b_:
                k=int(math.dist(a_,b_)/step);seg+=[[a_[0]+(b_[0]-a_[0])*i/(k+1),a_[1]+(b_[1]-a_[1])*i/(k+1)] for i in range(1,k+1)]
            for p in seg:
                i=len(pts);pts.append(p)
                if prev is not None:
                    d=math.dist(pts[prev],p);adj[prev].append((i,d));adj[i].append((prev,d))
                prev=i
    T=cKDTree(np.array(pts))
    for i,j in T.query_pairs(join):
        d=math.dist(pts[i],pts[j])*4;adj[i].append((j,d));adj[j].append((i,d))
    return pts,adj,T
def gl(fn):
    o=[]
    for f in json.load(open(fn))['features']:
        g=f['geometry'];o+=g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]
    return o
MW=mk(gl('site/kaart/snelwegen.json')+[l for l in json.load(open('geo/lijnen.json'))['weg']],.002,.0012)
_L=json.load(open('geo/lijnen.json'));NE=mk(_L['weg'],.002,.0025);RL=mk(_L['spoor'],.002,.005)
REF=json.load(open('geo/refs.json'));_G={}
for f in json.load(open('site/kaart/snelwegen.json'))['features']:
    for q in f['properties']['r'].split('/'):
        if q.startswith('A'):REF.setdefault('_'+q,[]).append(f['geometry']['coordinates'])
def refg(q):
    if q not in _G:
        l=REF.get('_'+q) or REF.get(q);_G[q]=mk(l,.002,.012) if l else None
    return _G[q]
def route(g,a_,b_,tol):
    pts,adj,T=g;da,s=T.query(a_);db,t=T.query(b_)
    if da>tol or db>tol:return None
    D_={s:0};pr={};h=[(0,s)]
    while h:
        d,i=heapq.heappop(h)
        if i==t:break
        if d>D_[i]:continue
        for j,w in adj[i]:
            if d+w<D_.get(j,9e9):D_[j]=d+w;pr[j]=i;heapq.heappush(h,(d+w,j))
    if t not in D_ or D_[t]>1.7*math.dist(a_,b_)+.03:return None
    r=[t]
    while r[-1]!=s:r.append(pr[r[-1]])
    return [pts[i] for i in r[::-1]]
def mid(line):
    l=LineString(line);p=l.interpolate(.5,normalized=True);return [round(p.x,5),round(p.y,5)]
def kleur(d):
    # Kleurgroep op basis van het startjaar
    b=d['b']
    if b not in('nu','?','x'):
        y=int(re.search(r'20\d\d',d['s']).group());later=d['s'].startswith(('na 2030','na 2031','niet vóór eind 2030'))
        d['y']=('>' if later else '')+str(y)
        if later:y+=1
        d['b']='geel' if y<=2030 else 'oranje' if y<2035 else 'rood'
FR=json.load(open('geo/fietsroutes.json'))
for d in D:
    if d['t']=='fiets':
        # Fietsproject: een route uit geo/fietsroutes.json, een lijst met punten, of een punt
        q=d.pop('pts')[0];ls=FR[q] if isinstance(q,str) else [q] if isinstance(q,list) else []
        if ls:d['l']=[[[round(x,5),round(y,5)] for x,y in LineString(l).simplify(.00004).coords] for l in ls]
        d['c']=mid(max(d['l'],key=len)) if ls else list(q)
        kleur(d);continue
    p=[list(x) if x!='straight' else x for x in d.pop('pts')];st=p[0]=='straight'
    if st:p=p[1:]
    mw=d['r'].startswith('A')
    if d['t']=='weg' and d['r'] and len(p)>2 and not st:p=[p[0],p[-1]]
    if len(p)>1:
        line=[];sch=st
        for a_,b_ in zip(p,p[1:]):
            r=None
            if not st:
                r=(route(refg(d['r']),a_,b_,.06) if d['r'] and refg(d['r']) else None) or (route(MW,a_,b_,.04) if mw else None) or route(NE if d['t']=='weg' else RL,a_,b_,.03)
                if not r:sch=True;print('schets:',d['n'])
                elif 0:print('grof:',d['n'])
            line+=r or [a_,b_]
        line=[list(c) for c in LineString(line).simplify(.00004).coords]
        d['c']=mid(line);d['l']=[[round(x,5),round(y,5)] for x,y in line]
        if sch:d['g']=1
    else:
        d['c']=p[0]
        if mw:
            q,i=MW[2].query(p[0])
            if q<.03:d['c']=[round(v,5) for v in MW[0][i]]
        elif d['t']=='ov':
            q=RL[2].query(p[0])[0]
            if q>.004:print('ver van spoor:',d['n'],round(q*85000),'m')
    kleur(d)
# ---------------- Amsterdam
b=json.load(open('geo/dl/Bike-Amsterdam/docs/data/base.json'))
ABC="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";IX={c:i for i,c in enumerate(ABC)}
def dec(s):
    v=[];n=sh=0
    for c in s:
        k=IX[c];n|=(k&31)<<sh;sh+=5
        if not k&32:v.append(-(n+1>>1) if n&1 else n>>1);n=sh=0
    x=y=0;o=[]
    for i in range(0,len(v),2):x+=v[i];y+=v[i+1];o.append((b['o'][0]+x/b['s'],b['o'][1]+y/b['s']))
    return o
ST=defaultdict(list)
for c,lay,n,s in b['roads']:
    if c<=6 and n:ST[b['names'][n]].append(LineString(dec(s)))
def S_(n):
    if n not in ST:raise SystemExit('straat ontbreekt: '+n+str([k for k in ST if n[:8] in k][:6]))
    return unary_union(ST[n])
def kr(a_,c_):
    p,q=nearest_points(S_(a_),S_(c_));
    if p.distance(q)>.0012:print('  ver kruispunt',a_,c_,round(p.distance(q)*80000),'m')
    return p
def stuk(n,p=None,q=None,pad=.0002):
    g=S_(n)
    if p is not None:
        # projecteer op as p-q en houd wat ertussen ligt
        ax=(q.x-p.x)*.61,q.y-p.y;L=ax[0]**2+ax[1]**2;out=[]
        for l in getattr(g,'geoms',[g]):
            cur=[]
            cs=[l.interpolate(t*.0001) for t in range(int(l.length/.0001)+1)]+[Point(l.coords[-1])]
            for c in cs:
                t=((c.x-p.x)*.61*ax[0]+(c.y-p.y)*ax[1])/L
                if -.02<=t<=1.02:cur.append((c.x,c.y))
                else:
                    if len(cur)>1:out.append(LineString(cur))
                    cur=[]
            if len(cur)>1:out.append(LineString(cur))
        g=unary_union(out)
    return g
U='https://www.amsterdam.nl/'
A=[]
def leg(d,g):
    # Zet de plek van een lokaal project om naar lijnen ('l') en een punt voor het teken ('c')
    g=g if isinstance(g,list) else [g];pt=[z for z in g if z.geom_type=='Point'];ls=[l for z in g if z.geom_type!='Point' for l in getattr(z,'geoms',[z])]
    if len(ls)>1:
        U_=unary_union([l.buffer(.002) for l in ls]);G_=list(getattr(U_,'geoms',[U_]));m_=max(G_,key=lambda q:sum(l.length for l in ls if q.intersects(l)));ls=[l for l in ls if m_.intersects(l)]
    if ls:
        d['l']=[[[round(a_,5),round(c_,5)] for a_,c_ in l.simplify(.00001).coords] for l in ls];m=unary_union(ls);c=m.centroid
        q=pt[0] if pt else nearest_points(m,c)[0]
    else:q=pt[0]
    d['c']=[round(q.x,5),round(q.y,5)];return d
def am(n,url,s,e,b_,k,x,g,t='weg',y=''):
    d=dict(n=n,r='',t=t,b=b_,s=s,e=e,k=k,p='Noord-Holland',x=x,src=['Gemeente Amsterdam',U+url],a='Amsterdam')
    if y:d['y']=y
    A.append(leg(d,g))
J='2027';V='Onderhoud';N='Aanleg';H='Afsluiting'
# Fietsprojecten
am('De Oostbrug','de-oostbrug-fietsend-het-ij-over','2031','op zijn vroegst 2034','oranje',N,'Fiets- en voetgangersbrug over het IJ tussen het Hamerkwartier in Noord en het Azartplein in Oost, op de plek waar nu de Oostpont vaart. De gemeente verwacht 20.000 mensen per dag. De precieze plek staat nog niet vast: de lijn is een schets.',LineString([(4.9368,52.3777),(4.9364,52.3850)]),t='fiets',y='2031')
am('Wandel- en fietsroute Noorder IJplas','noorder-ijplas-wandel-en-fietsroute','augustus 2025','eind 2027','nu',N,'Nieuwe route langs de Noorder IJplas tussen de Toetsenbordweg in Amsterdam en de Sluispolderweg in Zaandam, met een brug over Zijkanaal H voor fietsers en wandelaars. De brug is vertraagd: de aanleg begint in het voorjaar van 2027.',LineString([(4.85695,52.4212),(4.85712,52.42035),(4.8574,52.42022),(4.85772,52.42036),(4.8602,52.42005),(4.86012,52.41975),(4.85919,52.41889),(4.85843,52.41817),(4.85789,52.41764),(4.85781,52.4174),(4.85808,52.41711),(4.85854,52.41702),(4.85902,52.41688),(4.85965,52.41677),(4.86018,52.41661),(4.8617,52.41661),(4.86196,52.41641),(4.86191,52.4161),(4.86264,52.41623),(4.8631,52.41616),(4.86403,52.41612),(4.86435,52.41625),(4.86497,52.41658),(4.86611,52.41615),(4.8667,52.41594),(4.86745,52.41567),(4.8672,52.4153),(4.86752,52.41506),(4.86888,52.4144)]),t='fiets')
am('Adelaarsweg','adelaarsweg-midden-en-zuid-werkzaamheden','al begonnen','eind november 2027','nu',V,'Nieuwe bestrating, voetpaden, verlichting, riool en waterleiding tussen de IJ-tunnel en de Eendenstraat. Er wordt per deel gewerkt. Auto’s kunnen niet door het deel waar gewerkt wordt, het fietspad blijft open.',S_('Adelaarsweg'))
_t=[LineString(dec(s)) for c,l,n,s in b['roads'] if b['names'][n]=='Burgemeester Stramanweg' and l==1]
print('stramanweg tunnel',[tuple(round(v,4) for v in t.centroid.coords[0]) for t in _t])
am('ArenAtunnel','arenatunnel-sluitingsdata','15 februari 2027 (nacht), renovatie 1 juni 2027','1 april 2028','geel',V,'Eerst twee nachtafsluitingen, op 15 februari en 12 april 2027. Van 1 juni 2027 tot 1 april 2028 is de tunnel in beide richtingen dicht voor een renovatie.',_t or Point(4.9418,52.3143),y=J)
am('Basisweg (S102)','basisweg-s102-omleiding','5 oktober 2026','juli 2027','nu',N,'Aanpassing van de aansluiting op de A10, ook voor de nieuwe snelle buslijn tussen Sloterdijk en Centraal Station. De rijstroken blijven open, maar de reistijd kan oplopen.',stuk('Basisweg',kr('Basisweg','Radarweg'),kr('Basisweg','Kabelweg')))
am('Bloemendalergouw','omleiding-bloemendalergouw','al begonnen','eind maart 2027','nu',V,'Vernieuwing van weg, fietspad en bermen bij Ransdorp. Het stuk tussen Kampeervereniging De Kikker en de Nieuwe Gouw is helemaal dicht, ook voor fietsers. De lijn toont de hele straat.',S_('Bloemendalergouw'))
o=S_('Overtoom');w=min((c for l in getattr(o,'geoms',[o]) for c in l.coords if c[0]>4.85 and 52.35<c[1]<52.37),key=lambda c:c[0]);_b=[LineString(dec(s)) for c,l,n,s in b['roads'] if b['names'][n]=='Overtoom' and l==2 and c<=6];w=[z.interpolate(.5,normalized=True).coords[0] for z in _b if 4.85<z.coords[0][0]<4.87 and z.coords[0][1]<52.37];print('brug',w);w=w and w[0]
am('Brug Overtoomsesluis','brug-overtoomsesluis-omleiding','16 september 2026','1 mei 2027','nu',V,'De brug is dicht voor auto’s. Omrijden kan via Surinameplein en Amstelveenseweg. Tram 1 rijdt een andere route. Vanaf maart 2027 kunnen fietsers en voetgangers de brug weer normaal gebruiken.',Point(4.8546,52.3574))
am('Brug Paulusbroedersluis','brug-paulusbroedersluis-over-oudezijds-achterburgwal-afsluiting','4 januari 2027','begin 2029','geel',V,'De brug over de Oudezijds Achterburgwal wordt vervangen en is dicht voor auto’s en fietsers. Er komt een tijdelijke voetgangersbrug.',kr('Oude Doelenstraat','Oudezijds Achterburgwal'),y=J)
am('De Boelelaan Midden','de-boelelaan-afsluiting','2 november 2026','eind mei 2027','nu',V,'De weg wordt vernieuwd en krijgt een maximumsnelheid van 30 kilometer per uur en drie nieuwe oversteekplaatsen. Auto’s rijden om via Buitenveldertselaan, Van Nijenrodeweg en Van Leijenberghlaan.',LineString([(4.869,52.33508),(4.8785,52.33512)]))
am('De Clercqstraat','de-clercqstraat-afsluiting','februari 2026','eind februari 2027','nu',V,'Herstel van de brug over de Da Costagracht. Auto’s kunnen de brug tot 1 maart 2027 niet gebruiken en tram 13 en 19 rijden hier niet. Fietsers en voetgangers gebruiken een hulpbrug.',stuk('De Clercqstraat',kr('De Clercqstraat','Nassaukade'),kr('De Clercqstraat','Bilderdijkstraat')))
am('De Nieuwe Kalfjeslaan','de-nieuwe-kalfjeslaan-omleiding','4 januari 2027','mei of juni 2027','geel',V,'Nieuwe bestrating, verlichting, parkeerplaatsen en bomen tussen het Jan Tooropplantsoen en de Amstelveenseweg. Auto’s en fietsers mogen om de beurt door de straat.',stuk('Nieuwe Kalfjeslaan',kr('Nieuwe Kalfjeslaan','Jan Tooropplantsoen'),kr('Nieuwe Kalfjeslaan','Amstelveenseweg')),y=J)
am('Grasweg','grasweg-omleiding','16 november 2026','28 februari 2027','nu',V,'Werk aan de kruising van Grasweg, Asterweg en Docklandsweg. Er gelden andere rijrichtingen. Woningen en parkeergarages blijven bereikbaar.',[S_('Grasweg'),kr('Grasweg','Asterweg')])
am('IJ-tunnel','ij-tunnel-sluitingsdata','3 januari 2027 (nachten), groot onderhoud 1 juli 2027','nog niet bekend','geel',V,'In de eerste helft van 2027 is de tunnel elf keer dicht van zondag 23.00 tot maandag 05.00 uur. Vanaf 1 juli 2027 gaat de tunnel voor groot onderhoud dicht voor al het verkeer, ook voor bussen.',S_('IJ-tunnel'),y=J)
am('Linnaeusstraat en Middenweg','linnaeusstraat-omleiding','4 januari 2027','eind december 2027','geel',V,'Veiligere kruispunten en meer ruimte voor fietsers, voetgangers, trams en groen. Tussen Polderweg en Ringdijk is de straat dicht voor auto’s. Vanaf 11 januari stopt tram 29 bij een tijdelijke eindhalte op de Middenweg.',[stuk('Linnaeusstraat',kr('Linnaeusstraat','Polderweg'),kr('Linnaeusstraat','Ringdijk')),stuk('Middenweg',kr('Middenweg','Ringdijk'),kr('Middenweg','Hogeweg'))],y=J)
am('Michiel de Ruijtertunnel','michiel-de-ruijtertunnel-sluitingsdata','5 januari 2027 (nachten)','oktober 2027','geel',V,'Dertien nachtafsluitingen voor onderhoud, telkens van 22.30 tot 05.00 uur. Omrijden kan via de S100.',S_('Michiel de Ruijtertunnel'),y=J)
am('De Mirandalaan','mirandalaan-omleiding','4 januari 2027','5 februari 2027','geel',V,'Het kruispunt met de Zuidelijke Wandelweg krijgt nieuwe bestrating. De weg is dicht tussen de ventweg en de ingang van het Mirandabad.',kr('De Mirandalaan','Zuidelijke Wandelweg'),y=J)
am('Muiderlaan','muiderlaan-omleiding','4 januari 2027','half april 2027','geel',V,'Nieuw asfalt op het fietspad en een nieuw voetpad op IJburg. Auto’s kunnen in beide richtingen blijven rijden, maar linksaf naar de Strandeilandlaan kan niet.',S_('Muiderlaan'),y=J)
am('Nicolaas Maesstraat','nicolaas-maesstraat-afsluiting','21 september 2026','mei 2027','nu',V,'Nieuwe kabels, leidingen en bestrating tussen Jacob Obrechtstraat en Hondecoeterstraat. Auto’s en fietsers rijden om via de Frans van Mierisstraat.',stuk('Nicolaas Maesstraat',kr('Nicolaas Maesstraat','Jacob Obrechtstraat'),kr('Nicolaas Maesstraat','Hondecoeterstraat')))
am('Piet Heintunnel','piet-heintunnel-sluitingsdata','9 februari 2027 (nachten)','9 december 2027','geel',V,'Vijftien nachtafsluitingen voor onderhoud, telkens van 22.30 tot 05.00 uur. Omrijden kan via de IJ-tunnel of de Gooiseweg.',S_('Piet Heintunnel'),y=J)
am('Rozengracht en Raadhuisstraat','rozengracht-raadhuisstraat-omleidingen','15 februari 2025','grotendeels 2027, Jordaanbrug 2029','nu',V,'Vernieuwing van de Jordaanbrug, renovatie van vier bruggen en verbetering van de straten. Auto’s kunnen alleen de stad uit rijden. Tot en met 28 februari 2027 rijden er geen trams.',[S_('Rozengracht'),S_('Raadhuisstraat')])
am('Spaarndammertunnel','spaarndammertunnel-sluitingsdata','4 januari 2027 (nachten)','december 2027','geel',V,'Ongeveer elke twee maanden een afsluiting voor onderhoud, meestal van 22.30 tot 05.00 uur.',S_('Spaarndammertunnel'),y=J)
v=[p for p in b['places'] if p[0]=='Venserpolder'];print(v)
am('Venserpolder','venserpolder-afsluiting-bij-voetbalwedstrijden-arena','eind juli 2026','mei 2027','nu',H,'De wijk is bij thuiswedstrijden in de Johan Cruijff ArenA dicht voor bezoekers, van vier uur voor de aftrap tot een half uur erna. Bewoners houden toegang.',Point(b['o'][0]+v[0][2]/b['s'],b['o'][1]+v[0][3]/b['s']) if v else Point(4.951,52.324))
am('Werengouw','werengouw-omleiding','al begonnen','30 juli 2027','nu',V,'Nieuw asfalt, een breder fietspad en nieuwe riolering tussen Schoorlstraat en Volendammerweg. De rijbaan is per deel dicht en de bus rijdt een andere route.',stuk('Werengouw',kr('Werengouw','Schoorlstraat'),kr('Werengouw','Volendammerweg')))
lz=[k for k in ST if 'Lohuizen' in k];print(lz)
am('Zeeburgerdijk','zeeburgerdijk-kruising','5 januari 2027','20 augustus 2027','geel',V,'Nieuw asfalt, een veiliger kruispunt en nieuwe bushaltes bij de Th.K. van Lohuizenlaan. De kruising is dicht. Auto’s rijden om via Molukkenstraat en Insulindeweg, en bus 42 rijdt een andere route.',kr('Zeeburgerdijk',lz[0]),y=J)
D+=A
for d in D:
    if 'l' in d and not d.get('a') and d['t']!='fiets':d['l']=[d['l']]
print(len(D),collections.Counter(d['b'] for d in D if not d.get('a')),collections.Counter(d['b'] for d in A))
for q in ('Parnassusweg','Beethovenstraat','Buitenveldertselaan','Van Leijenberghlaan'):print(q,kr('De Boelelaan',q),S_(q).bounds)
print(S_('De Boelelaan').bounds)
for d in A:print(d['n'],d['c'],round(sum(LineString(l).length for l in d.get('l',[]))*85000),'m')
# ---------------- Rotterdam, Den Haag, Utrecht en de andere gemeenten
exec(open('lokaal.py').read());exec(open('gemeenten.py').read())
_S=json.load(open('geo/straten.json'))
def plek(p):
    if not isinstance(p,str):return Point(p)
    if p[0]=='~':return Point(_H[p][0][0])
    if ' x ' in p:return kr(*p.split(' x '))
    n,*q=p.split('|')
    eind=lambda z:Point(*map(float,z.split(';'))) if ';' in z else kr(n,z)
    return stuk(n,eind(q[0]),eind(q[1])) if q else S_(n)
for d in LOKAAL:
    _H=_S.get(d['a'],{});ST={n:[LineString(l) for l in ls if len(l)>1] for n,ls in _H.items()}
    leg(d,[plek(p) for p in d.pop('plek')]);kleur(d)
    print(d['a'],'|',d['n'],d['c'],round(sum(LineString(l).length for l in d.get('l',[]))*85000),'m')
D+=LOKAAL
# De knoppen: eerst de tien grootste gemeenten, daarna de rest op alfabet
GROOT=['Amsterdam','Rotterdam','Den Haag','Utrecht','Eindhoven','Groningen','Tilburg','Almere','Breda','Nijmegen']
# Per gemeente: gebied waarin de lokale projecten verschijnen (box) en het beeld na een klik op de knop.
# Dit volgt uit de projecten zelf. Alleen de vier grote steden hebben vaste gebieden.
VAST={'Amsterdam':dict(box=[4.72,52.275,5.075,52.435],beeld=[4.80,52.305,5.02,52.415]),
 'Rotterdam':dict(box=[4.20,51.84,4.62,51.985],beeld=[4.42,51.885,4.56,51.955]),
 'Den Haag':dict(box=[4.18,52.01,4.42,52.14],beeld=[4.24,52.035,4.37,52.105]),
 'Utrecht':dict(box=[4.97,52.02,5.20,52.15],beeld=[5.03,52.06,5.18,52.13])}
def gebied(a):
    if a in VAST:return VAST[a]
    c=[d['c'] for d in D if d.get('a')==a];x,y=zip(*c);k=lambda m:[round(v,4) for v in(min(x)-m,min(y)-m*.62,max(x)+m,max(y)+m*.62)]
    if max(x)-min(x)>.45 or max(y)-min(y)>.3:raise SystemExit('plekken liggen te ver uit elkaar: '+a+str([(d['n'],d['c']) for d in D if d.get('a')==a]))
    return dict(box=k(.03),beeld=k(.012))
_n={d['a'] for d in D if d.get('a')};sort_=lambda a:a.replace("'s-",'').replace('ú','u')
assert _n>=set(GROOT),set(GROOT)-_n
STEDEN={a:gebied(a) for a in GROOT+sorted(_n-set(GROOT),key=sort_)}
# Begin- en eindjaar voor het afspelen per jaar: j=[begin,eind], eind 0 = niet bekend. Zonder startjaar of gepauzeerd: geen j.
for d in D:
    if d['b'] in('?','x'):continue
    s=int(d['y'].replace('>',''))+(d['y'][0]=='>') if d['b']!='nu' else 2026
    e=[int(v)-(re.search(r'\b1 januari '+v,d['e']) is not None) for v in re.findall(r'20\d\d',d['e'])]
    d['j']=[s,0 if not e or re.search('of later|onbekend',d['e']) or d['e'].startswith(('na ','niet vóór')) else max(max(e),s)]
for d in D:
    if d.get('a'):
        b_=STEDEN[d['a']]['box'];assert b_[0]<d['c'][0]<b_[2] and b_[1]<d['c'][1]<b_[3],('buiten het stadsgebied',d['n'],d['c'])
print(len(D),'projecten,',collections.Counter(d.get('a','landelijk') for d in D))
adm=json.load(open('geo/admin.json'));std=[c for c in json.load(open('geo/steden.json')) if c[0] not in('Velsen-Zuid','Zaanstad')]
for c in std:
    if c[0]=='Almere Stad':c[0]='Almere'
std.append(['Den Haag',4.300,52.078,550000]);std.sort(key=lambda c:-c[3])
G=dict(wbuiten=json.load(open('geo/wbuiten.json')),water=json.load(open('geo/water_lo.json')),grens=adm['grens'],buiten=adm['buiten'],nweg=json.load(open('geo/nroads.json')),spoor=json.load(open('geo/nlrail.json')),steden=std,stations=[[n,*c] for n,c in sorted(json.load(open('geo/stations.json')).items()) if '(' not in n])
# Foto's van de bronpagina's: 'plaats|wegnummer|naam' -> adres van de afbeelding
FOTO=json.load(open('geo/fotos.json'))
for d in D:
    f=FOTO.pop(f"{d.get('a') or ''}|{d.get('r') or ''}|{d['n']}",'')
    if f:d['f']=f
if FOTO:print('foto zonder project:',list(FOTO))
J_=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
# Projecten voor rss.py, plaatjes.py en paginas.py
json.dump([{k:d.get(k,'') for k in('r','n','a','s','e','k','x','t','src','b','c','p')} for d in D],open('site/kaart/projecten.json','w'),ensure_ascii=False,separators=(',',':'))
# Grens per gemeente, los zodat de kaart alleen de gekozen gemeente hoeft te laden
import os,shutil
from rss import slug
shutil.rmtree('site/kaart/grens',ignore_errors=True);os.makedirs('site/kaart/grens')
for n,g in json.load(open('geo/gemeenten.json')).items():json.dump({'n':n,'g':g},open(f'site/kaart/grens/{slug(n)}.json','w'),ensure_ascii=False,separators=(',',':'))
# Volledige HTML-pagina, zodat de map site/ op elke webserver werkt
from rss import SITE
KOP='<!doctype html><html lang="nl"><head><meta charset="utf-8"><script>try{var t=localStorage.getItem("thema");if(t)document.documentElement.dataset.theme=t}catch(e){}</script><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="description" content="Kaart met wegwerk en ov-projecten in Nederland: wat er nu bezig is en wat er tot na 2030 aankomt."><meta property="og:type" content="website"><meta property="og:title" content="Wegwerkradar"><meta property="og:description" content="Kaart met wegwerk en ov-projecten in Nederland: wat er nu bezig is en wat er tot na 2030 aankomt."><meta property="og:site_name" content="Wegwerkradar"><meta property="og:url" content="'+SITE+'"><meta property="og:image" content="'+SITE+'deel/site.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><link rel="canonical" href="'+SITE+'"><link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="alternate icon" href="icoon-192.png"><link rel="apple-touch-icon" href="icoon-180.png"><link rel="manifest" href="app.webmanifest"><meta name="theme-color" content="#173a5e"><style>:root{color-scheme:light}body{margin:0}[hidden]{display:none!important}</style></head><body>\n'
try:
    t=open('page.html').read().replace('/*APP*/',open('app.js').read());open('site/index.html','w').write(KOP+t.replace('/*DATA*/','window.DATA='+J_(D)+';window.STEDEN='+J_(STEDEN)+';window.GEO='+J_(G)+';')+'\n</body></html>')
except FileNotFoundError:pass

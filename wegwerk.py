# Haalt actueel en gepland wegwerk op bij NDW (open data) en schrijft site/kaart/wegwerk.json.
# Draaien: python3 wegwerk.py            (heeft alleen Python zelf nodig, geen extra pakketten)
# Vrije tekst uit de meldingen nemen we niet over: daar staan soms namen, telefoonnummers en huisadressen in.
import gzip,hashlib,json,math,os,re,sys,tempfile,time,urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime,timedelta,timezone
URL='https://opendata.ndw.nu/planningsfeed_wegwerkzaamheden_en_evenementen.xml.gz'
HIER=os.path.dirname(os.path.abspath(__file__));UIT=os.path.join(HIER,'site','kaart','wegwerk.json')
VOORUIT=30          # dagen vooruit
MINSTENS=500        # minder meldingen dan dit? Dan klopt er iets niet en blijft het oude bestand staan.
SOORT={'Kabels / Leidingen':'Kabels en leidingen','Leggen van kabels en leidingen':'Kabels en leidingen','Kabels en leidingen, herstel na werkzaamheden':'Kabels en leidingen','Boringen':'Kabels en leidingen',
 'Herinrichting / onderhoud van':'Herinrichting of onderhoud','Herinrichting':'Herinrichting of onderhoud','Klein onderhoud wegen':'Herinrichting of onderhoud','Wegwerkzaamheden':'Herinrichting of onderhoud','Reparatiewerkzaamheden':'Herinrichting of onderhoud','Onderhoud fietspaden':'Herinrichting of onderhoud','Onderhoud voetpaden':'Herinrichting of onderhoud',
 'Bouw/Takel':'Bouw- of kraanwerk','Bouwactiviteiten':'Bouw- of kraanwerk','Sloopwerkzaamheden':'Sloopwerk','Rioleringswerkzaamheden':'Riolering','Vervanging riool':'Riolering','Riolering':'Riolering','Riolering, reiniging/inspectie':'Riolering',
 'Asfalteringswerkzaamheden':'Asfalt','Asfaltering / wegverharding':'Asfalt','Aanleg van':'Aanleg','Wegverbreding':'Aanleg','Kappen / Snoeien':'Groenonderhoud','Kappen van bomen':'Groenonderhoud','Berm onderhoud':'Groenonderhoud','Onderhoud bermen':'Groenonderhoud','Maaiwerkzaamheden':'Groenonderhoud',
 'Bruggen en Tunnels (kunstwerken)':'Bruggen en tunnels','Openbaar vervoerproject':'Openbaar vervoer'}
ONDERWERP={'bridge':'Bruggen en tunnels','tunnel':'Bruggen en tunnels','resurfacingWork':'Asfalt','treeAndVegetationCuttingWork':'Groenonderhoud','grassCuttingWork':'Groenonderhoud'}
ANDERS='Overig werk'
# Gevolg voor het verkeer. De eerste drie tellen als 'dicht'.
GEVOLG=['Weg dicht in beide richtingen','Weg dicht in één richting','Rijbaan dicht','Minder rijstroken','Fiets- of voetpad beperkt','Lagere snelheid','Beperkte hinder']
WAARSCHUWING={'Weg dicht in beide richtingen':0,'Weg dicht in een richting':1,'Verminderd aantal rijstroken beschikbaar':3,'Beperking voor langzaam verkeer':4,'Snelheidsbeperking':5}
RWS={'WNN':'West-Nederland Noord','WNZ':'West-Nederland Zuid','MN':'Midden-Nederland','ON':'Oost-Nederland','ZN':'Zuid-Nederland','NN':'Noord-Nederland','ZD':'Zee en Delta'}
naam=lambda t:t.rsplit('}',1)[-1]
def soortrec(r):return next((v for k,v in r.attrib.items() if naam(k)=='type'),'').split(':')[-1]
def alle(x,*n):return[(y.text or '').strip() for y in x.iter() if naam(y.tag) in n]
def kind(x,n):return[y for y in x if naam(y.tag)==n]
def tijd(s):
    # NDW levert UTC. Resultaat: minuten sinds 1970.
    return int(datetime.fromisoformat(s[:19]).replace(tzinfo=timezone.utc).timestamp()//60)
def dun(l,tol=.00004):
    # Douglas-Peucker: laat punten weg die nauwelijks iets toevoegen
    if len(l)<3:return l
    a,b=l[0],l[-1];dx,dy=b[0]-a[0],b[1]-a[1];n=dx*dx+dy*dy;m=0;k=0
    for i in range(1,len(l)-1):
        t=max(0,min(1,((l[i][0]-a[0])*dx+(l[i][1]-a[1])*dy)/n)) if n else 0
        d=math.hypot(l[i][0]-a[0]-t*dx,l[i][1]-a[1]-t*dy)
        if d>m:m,k=d,i
    return dun(l[:k+1],tol)[:-1]+dun(l[k:],tol) if m>tol else [a,b]
class Wegnummers:
    # Zoekt het nummer van de dichtstbijzijnde snelweg, want Rijkswaterstaat levert dat vaak niet mee
    def __init__(s):
        s.v={}
        with open(os.path.join(HIER,'site','kaart','snelwegen.json')) as f:
            for w in json.load(f)['features']:
                g=w['geometry'];r=w['properties']['r'].split('/')[0]
                for l in(g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]):
                    for a,b in zip(l,l[1:]):
                        n=int(math.dist(a,b)/.002)+1
                        for i in range(n+1):
                            p=(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n);s.v.setdefault((int(p[0]*50),int(p[1]*50)),[]).append((p,r))
    def bij(s,x,y):
        c=[(math.hypot((p[0]-x)*.61,p[1]-y),r) for i in(-1,0,1) for j in(-1,0,1) for p,r in s.v.get((int(x*50)+i,int(y*50)+j),[])]
        d,r=min(c,default=(9,''));return r if d<.004 else ''
def titel(bron,nota,oorzaak,beheer,x,y,wn,extra):
    if bron=='NDW03':
        t=nota.split(oorzaak)[0] if oorzaak and oorzaak in nota else ''
        t=re.sub(r'\s+-\s*verkeersmaatregelen.*$','',t)
    elif bron=='RWS01':
        m=re.search(r'\b[AN] ?\d{1,3}\b',extra);r=wn.bij(x,y) or (m[0].replace(' ','') if m else '');return 'Rijksweg '+r if r else 'Rijksweg'
    else:
        t=re.sub(r'\s+\d+\s?[\w/-]*\s*,?\s*\d{4}\s?[A-Z]{2}\b\s*',', ',nota)      # huisnummer en postcode eruit
        t=re.sub(r'\s*\b\d{4}\s?[A-Z]{2}\b\s*',' ',t);t=re.sub(r'(?<=[a-z])\s+\d+\s?[a-zA-Z]?(?=\s*(,|$|\.))','',t)
    t=re.sub(r'\((?![sS]\d)[^)]*\d[^)]*\)',' ',t);t=re.sub(r'^\s*\d{2,3}\s+','',t)
    t=re.sub(r'(?<=[a-z.])\s\d{1,3}(?:\s?[a-df-zA-DF-Z])?(?:\s*(?:t/m|tot en met|-)\s*\d{1,4}[a-z]?)?(?=[\s,)]|$)','',t)                # losse huisnummers
    t=' '.join(t.replace("'s-Gravenhage",'Den Haag').split()).strip(' .,-')
    if not t or len(t)>90 or '@' in t or re.search(r'\d{6,}|\b0\d[\d -]{7,}|contact|dhr|mevr|\btel\b',t,re.I):return 'Werk in '+re.sub('^Gemeente ','',beheer)
    return t[0].upper()+t[1:]
def lees(bestand,nu):
    wn=Wegnummers();uit=[];tel=dict(situaties=0,werk=0,geen_hinder=0,buiten_periode=0,zonder_plek=0,concept=0);beh=[]
    n0=int(nu.timestamp()//60);n1=n0+VOORUIT*1440
    ouder=None
    for ev,e in ET.iterparse(bestand,events=('start','end')):
        if ev=='start':
            if naam(e.tag)=='payload' or ouder is None:ouder=e
            continue
        if naam(e.tag)!='situation':continue
        tel['situaties']+=1;recs=kind(e,'situationRecord');w=next((r for r in recs if soortrec(r) in('MaintenanceWorks','ConstructionWorks')),None)
        if w is not None:
            tel['werk']+=1;r=regel(e,w,recs,n0,n1,wn,beh,tel)
            if r:uit.append(r)
        e.clear();ouder.clear()
    uit.sort(key=lambda r:(r[5][0][0],r[0]))
    return dict(t=n0,dagen=VOORUIT,gevolg=GEVOLG,beheer=beh,w=uit),tel
def regel(e,w,recs,n0,n1,wn,beh,tel):
    if 'initial' in alle(w,'roadworkStatus'):tel['concept']+=1;return
    per=[]
    for p in w.iter():
        if naam(p.tag)=='validPeriod':
            a=alle(p,'startOfPeriod');b=alle(p,'endOfPeriod')
            if a and b:per.append([tijd(a[0]),tijd(b[0])])
    if not per:
        a=alle(w,'overallStartTime');b=alle(w,'overallEndTime')
        if a:per=[[tijd(a[0]),tijd(b[0]) if b else 0]]
    per=sorted(p for p in per if p[1]>n0 or not p[1])
    if not per or per[0][0]>n1:tel['buiten_periode']+=1;return
    com={}
    for c in kind(w,'generalPublicComment'):com.setdefault((alle(c,'commentType') or [''])[0],[]).append(' '.join(alle(c,'value')).strip())
    waar=(com.get('warning') or [''])[0];dicht=smal=traag=fiets=False
    for r in recs:
        t=soortrec(r)
        if t=='SpeedManagement':traag=True
        if t!='RoadOrCarriagewayOrLaneManagement':continue
        m=alle(r,'roadOrCarriagewayOrLaneManagementType');v=set(alle(r,'vehicleType'));cw=set(alle(r,'carriageway'))-{''}
        lang=(v and v<={'bicycle','moped','pedestrian','motorscooter'}) or (cw and all(re.search('cycle|foot|pedestr',c,re.I) for c in cw))
        if 'roadClosed' in m or 'carriagewayClosures' in m:
            if lang:fiets=True
            else:dicht=True
        elif 'laneClosures' in m or 'narrowLanes' in m or 'lanesDeviated' in m:smal=True
    if waar in WAARSCHUWING:g=WAARSCHUWING[waar]
    elif dicht:g=2
    elif smal:g=3
    elif fiets:g=4
    elif traag:g=5
    elif waar=='Geen gevolgen voor verkeer' or re.search('parkeer',waar,re.I) or 'hindranceClass0' in alle(w,'roadworkHindranceClass'):tel['geen_hinder']+=1;return
    else:g=6
    lijnen=[]
    for r in recs:
        if soortrec(r)!='RoadOrCarriagewayOrLaneManagement':continue
        for loc in kind(r,'locationReference'):
            for s in alle(loc,'posList'):
                c=[float(v) for v in s.split()];l=[(c[i+1],c[i]) for i in range(0,len(c)-1,2)]
                if len(l)>1:
                    l=[[round(a,5),round(b,5)] for a,b in dun(l)]
                    if l not in lijnen and l[::-1] not in lijnen:lijnen.append(l)
    la=[];lo=[]
    for loc in kind(w,'locationReference'):la=alle(loc,'latitude');lo=alle(loc,'longitude')
    if la:x,y=float(lo[0]),float(la[0])
    else:
        l=[c for loc in kind(w,'locationReference') for s in alle(loc,'posList')[:1] for c in[[float(v) for v in s.split()]]]
        l=[(c[i+1],c[i]) for c in l for i in range(0,len(c)-1,2)] or [tuple(p) for p in(lijnen[0] if lijnen else [])]
        if not l:tel['zonder_plek']+=1;return
        x,y=l[len(l)//2]
    if not(3.1<x<7.4 and 50.6<y<53.8):tel['zonder_plek']+=1;return
    bron=(e.get('id') or '')[:5];beheer=' '.join(v for s in kind(w,'source') for v in alle(s,'value')).strip()
    m=re.match(r'([A-Z]+)-',beheer)
    if bron=='RWS01':beheer='Rijkswaterstaat'+(' '+RWS[m[1]] if m and m[1] in RWS else '')
    beheer=beheer.replace("'s-Gravenhage",'Den Haag') or 'NDW'
    if beheer not in beh:beh.append(beheer)
    oorz=' '.join(v for s in kind(w,'cause') for q in kind(s,'causeDescription') for v in alle(q,'value')).strip()
    kort=oorz if bron=='AND01' else oorz.split(',')[0]
    srt=SOORT.get(kort) or next((ONDERWERP[v] for v in alle(w,'subjectTypeOfWorks','roadMaintenanceType') if v in ONDERWERP),ANDERS)
    n=titel(bron,(com.get('internalNote') or [''])[0],kort,beheer,x,y,wn,' '.join(com.get('warning',[])+com.get('other',[])))
    r=[n,srt,g,[round(x,5),round(y,5)],beh.index(beheer),per[:4],len(per),max(p[1] for p in per) if all(p[1] for p in per) else 0]
    # Vast kenmerk (verkort nummer van NDW) en het moment van invoeren, voor de RSS-feeds
    m=[tijd(v) for v in alle(w,'situationRecordCreationTime') if v]
    return r+[lijnen[:12] or 0,hashlib.sha1((e.get('id') or n+str(r[3])).encode()).hexdigest()[:10],min(m) if m else n0]
def ververs(stil=False):
    nu=datetime.now(timezone.utc);begin=time.time()
    with tempfile.TemporaryDirectory() as d:
        p=os.path.join(d,'ndw.xml.gz')
        with urllib.request.urlopen(urllib.request.Request(URL,headers={'User-Agent':'verkeerskaart/1.0'}),timeout=30) as r,open(p,'wb') as f:
            while True:
                b=r.read1(1<<18)
                if not b:break
                if time.time()-begin>180:raise TimeoutError('het downloaden duurde langer dan 3 minuten')
                f.write(b)
        with gzip.open(p) as f:o,tel=lees(f,nu)
    if len(o['w'])<MINSTENS:raise RuntimeError(f"maar {len(o['w'])} meldingen, het oude bestand blijft staan")
    t=UIT+'.nieuw'
    with open(t,'w') as f:json.dump(o,f,ensure_ascii=False,separators=(',',':'))
    os.replace(t,UIT)
    if not stil:print(len(o['w']),'meldingen,',round(os.path.getsize(UIT)/1e6,2),'MB',tel)
    return len(o['w'])
if __name__=='__main__':
    try:ververs()
    except Exception as e:sys.exit(f'Wegwerk ophalen is mislukt: {e}')

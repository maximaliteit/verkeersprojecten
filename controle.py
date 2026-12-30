# Controleert of projecten nog actueel zijn: python3 controle.py [--links]
# Zonder --links: welke projecten hadden volgens hun planning al moeten starten of klaar moeten zijn.
# Met --links: ook of de bronpagina's nog bestaan (ongeveer een minuut). Past zelf niets aan. Draai eerst bouw.py.
import collections,datetime,re,sys,time,urllib.error,urllib.parse,urllib.request
from concurrent.futures import ThreadPoolExecutor
from rss import KAART,lees
M='januari februari maart april mei juni juli augustus september oktober november december'.split()
D=datetime.date
def eind(j,m):return D(j+(m==12),m%12+1,1)-datetime.timedelta(1)
def uiterlijk(t):
    # Laatste dag waarop deze tekst nog klopt; None als er geen jaar in staat of het open is ("2028 of later")
    t=t.lower();J=[int(x) for x in re.findall(r'20\d\d',t)]
    if not J or re.search('of later|onbekend|vroegst|niet vóór|^na ',t):return None
    j=max(J);r=t[:t.rindex(str(j))]
    d=re.findall(r'(\d{1,2}) ('+'|'.join(M)+')',r)
    if d:
        try:return D(j,M.index(d[-1][1])+1,int(d[-1][0]))
        except ValueError:pass
    m=[x for x in M if re.search(r'\b'+x+r'\b',r)]
    if m:return eind(j,max(M.index(x)+1 for x in m))
    for w,k in(('begin',4),('voorjaar',6),('half',8),('medio',8),('zomer',9)):
        if w in r:return eind(j,k)
    return D(j,12,31)
def link(x):
    for poging in(0,1):
        try:
            with urllib.request.urlopen(urllib.request.Request(x,headers={'User-Agent':'Mozilla/5.0 (linkcontrole)'}),timeout=12) as r:return r.status
        except urllib.error.HTTPError as e:return e.code
        except Exception as e:f=type(e).__name__;time.sleep(1)
    return f
def main():
    P=lees(KAART,'projecten.json');nu=D.today();naam=lambda p:' '.join(x for x in(p['r'],p['n'],f"({p['a']})" if p['a'] else '') if x)
    for kop,L in((f'Had al moeten starten, maar staat nog niet op bezig',[(p,p['s']) for p in P if p['b'] not in('nu','x') and (uiterlijk(p['s']) or nu)<nu]),
                 ('Had al klaar moeten zijn',[(p,p['e']) for p in P if p['e'] and (uiterlijk(p['e']) or nu)<nu]),
                 ('Start of eindigt binnen 60 dagen',[(p,f"start {p['s']}, klaar {p['e'] or 'onbekend'}") for p in P if any(u and nu<=u<=nu+datetime.timedelta(60) for u in((uiterlijk(p['s']) if p['b']!='nu' else None),uiterlijk(p['e'])))])):
        print(f'\n{kop}: {len(L)}');[print(' -',naam(p),'|',t,'|',p['src'][1]) for p,t in L]
    if '--links' in sys.argv:
        H=collections.defaultdict(list)
        for x in dict.fromkeys(p['src'][1] for p in P):H[urllib.parse.urlparse(x).netloc].append(x)
        def site(h):
            o=[]
            for x in H[h]:o.append((x,link(x)));time.sleep(.3)
            return o
        with ThreadPoolExecutor(24) as ex:R=dict(q for l in ex.map(site,H) for q in l)
        weg=[x for x in R if R[x] in(404,410)];anders=[x for x in R if R[x]!=200 and x not in weg]
        print(f'\nBronpagina bestaat niet meer: {len(weg)}');[print(' -',x,'|',', '.join(naam(p) for p in P if p['src'][1]==x)) for x in weg]
        print(f'\nNiet te controleren (site weigert of gaf een fout): {len(anders)}');[print(' -',R[x],x) for x in anders]
if __name__=='__main__':main()

# Maakt site/kaart/spoornet.json: het spoornet voor de routeplanner, uit geo/lijnen.json. Zelfde vorm als routenet.json.
# Haalt ook stations zonder gewone treinen uit geo/stations.json (die komt van ProRail via PDOK).
# Draaien vanuit de hoofdmap: python3 kaartdata/spoornet.py
import collections,heapq,json,math,os,sys
import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import LineString
sys.path.insert(0,os.getcwd())
AB='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';RK=2**25;O=(17170000,10700000);S2=2
# Museumlijnen, opgeheven stations, dubbele namen en stations die alleen bij wedstrijden open zijn
WEG={'Bareveld','Wildervank','Musselkanaal-Valthermond','Stadskanaal Hoofdstation','Simpelveld','Eys-Wittem','Wijlre','Spekholzerheide','Bocholtz','Utrecht Maliebaan','Amsterdam Arena','Rotterdam Stadion','Warffum'}
# Hier ontbreekt een stuk spoor in de tegels (tussen Hoogeveen en Beilen)
GAT=[[[6.50116,52.79934],[6.50665,52.81454]]]
X=lambda l:(l+180)/360*RK
Y=lambda b:(1-math.asinh(math.tan(math.radians(b)))/math.pi)/2*RK
def v(n):
    n=(-n<<1)-1 if n<0 else n<<1;s=''
    while n>31:s+=AB[n&31|32];n>>=5
    return s+AB[n]
def main():
    ST={n:c for n,c in json.load(open('geo/stations.json')).items() if n not in WEG};json.dump(ST,open('geo/stations.json','w'),ensure_ascii=False,separators=(',',':'))
    ids={};P=[];A=collections.defaultdict(dict)
    def kn(p):
        q=(round(p[0]*2),round(p[1]*2))
        if q not in ids:ids[q]=len(P);P.append(p)
        return ids[q]
    for l in json.load(open('geo/lijnen.json'))['spoor']+GAT:
        l=[(X(a),Y(b)) for a,b in l]
        for a,b in zip(l,l[1:]):
            k=int(math.dist(a,b)/120)+1;q=[kn((a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k)) for i in range(k+1)]
            for i,j in zip(q,q[1:]):
                if i!=j:A[i][j]=A[j][i]=0
    # Losse eindjes (tegelrand, afgeronde punten): koppel aan het dichtstbijzijnde spoor waar je anders niet snel komt
    T=cKDTree(np.array(P));n0=0
    def dichtbij(i,j,mx):
        D={i:0};h=[(0,i)]
        while h:
            d,n=heapq.heappop(h)
            if n==j:return True
            for m in A[n]:
                e=d+math.dist(P[n],P[m])
                if e<mx and e<D.get(m,9e9):D[m]=e;heapq.heappush(h,(e,m))
        return False
    # Dubbel spoor breekt vaak op dezelfde plek af: zoek daarom vooruit in de rijrichting, niet naar het spoor ernaast.
    los=[i for i in range(len(P)) if len(A[i])==1]
    richting={}
    for i in los:
        p,n=None,i
        for _ in range(4):
            q=[m for m in A[n] if m!=p]
            if len(q)!=1:break
            p,n=n,q[0]
        d=math.dist(P[i],P[n]) or 1;richting[i]=((P[i][0]-P[n][0])/d,(P[i][1]-P[n][1])/d)
    for r in(12,130,350,900,2600):
        rest=[]
        for i in los:
            K=[(math.dist(P[i],P[j]),j) for j in T.query_ball_point(P[i],r) if j!=i];K=sorted((d,j) for d,j in K if d<2 or ((P[j][0]-P[i][0])*richting[i][0]+(P[j][1]-P[i][1])*richting[i][1])/d>(.8 if r<2000 else .985))
            if not K:rest.append(i);continue
            d,j=K[0]
            if not dichtbij(i,j,3*d+300):A[i][j]=A[j][i]=1 if d>12 else 0;n0+=1
        los=rest
    # Wat dan nog los ligt: verbind elk deel op de kortste plek met een ander deel
    def delen():
        lb={}
        for s in range(len(P)):
            if s in lb:continue
            lb[s]=s;q=[s]
            while q:
                for m in A[q.pop()]:
                    if m not in lb:lb[m]=s;q.append(m)
        return lb
    for r in(40,300,1000):
        for _ in range(4):
            lb=delen();B={}
            for i,j in T.query_pairs(r):
                if lb[i]!=lb[j]:
                    d=math.dist(P[i],P[j])
                    for k in(lb[i],lb[j]):
                        if d<B.get(k,(9e9,))[0]:B[k]=(d,i,j)
            if not B:break
            for d,i,j in B.values():A[i][j]=A[j][i]=1;n0+=1
    # Op een station kun je overstappen: verbind sporen die daar naast elkaar liggen maar niet aan elkaar vastzitten
    n1=0
    for n,c in ST.items():
        K=sorted((math.dist(P[i],q),i) for q in[(X(c[0]),Y(c[1]))] for i in T.query_ball_point(q,330));vast=[i for _,i in K[:1]]
        for _,i in K:
            if len(vast)<8 and not any(dichtbij(i,j,1500) for j in vast):A[i][vast[0]]=A[vast[0]][i]=1;vast.append(i);n1+=1
    print('overstappen',n1)
    # Alleen het deel dat aan elkaar vast zit
    lb=delen()
    C=collections.Counter(lb.values());g=C.most_common(1)[0][0];print('koppelingen',n0,'delen',len(C),C.most_common(4))
    ok=[i for i in range(len(P)) if lb[i]==g];Tk=cKDTree(np.array([P[i] for i in ok]))
    for n,c in ST.items():
        d=Tk.query((X(c[0]),Y(c[1])))[0]*.73
        if d>150:print('station ver van het spoornet:',n,round(d),'m')
    echt=lambda n:len(A[n])!=2 or len(set(A[n].values()))>1
    E=[];af=set()
    for n in ok:
        if not echt(n):continue
        for m in A[n]:
            if (n,m) in af:continue
            k=A[n][m];l=[n,m];af.add((n,m))
            while not echt(l[-1]):l.append(next(x for x in A[l[-1]] if x!=l[-2]))
            af.add((l[-1],l[-2]));E.append((4 if k else 0,n,l[-1],[P[i] for i in l]))
    pos={}
    for _,a,b,l in E:pos[a]=l[0];pos[b]=l[-1]
    orde=sorted(pos,key=lambda n:(pos[n][1]//3000,pos[n][0]));nr={n:i for i,n in enumerate(orde)};R=lambda p:(round((p[0]-O[0])/S2),round((p[1]-O[1])/S2))
    s=[];x=y=0
    for n in orde:p=R(pos[n]);s.append(v(p[0]-x)+v(p[1]-y));x,y=p
    kd=''.join(s);E.sort(key=lambda e:(nr[e[1]],nr[e[2]]));s=[];pa=0
    for k,a,b,l in E:
        l=list(LineString(l).simplify(4).coords) if len(l)>2 else l
        q=R(pos[a]);z=v(nr[a]-pa)+v(nr[b]-nr[a])+AB[k]+v(len(l)-2);pa=nr[a]
        for p in l[1:-1]:p=R(p);z+=v(p[0]-q[0])+v(p[1]-q[1]);q=p
        s.append(z)
    o=json.dumps(dict(o=O,s=S2,n=len(orde),m=len(E),k=kd,e=''.join(s),p=[]),separators=(',',':'));open('site/kaart/spoornet.json','w').write(o);print(len(orde),'knopen',len(E),'stukken',round(len(o)/1e3),'kB',len(ST),'stations')
    # Proef: van elk station naar de stations in de buurt. Een rare omweg wijst op een gat in het spoornet.
    N=[n for n in ST if '(' not in n];W={n:[ok[i] for i in Tk.query_ball_point((X(ST[n][0]),Y(ST[n][1])),200)] for n in N};km=lambda a,b:math.hypot((ST[a][0]-ST[b][0])*68.3,(ST[a][1]-ST[b][1])*111.2);raar=[]
    for a in N:
        D={i:0 for i in W[a]};h=[(0,i) for i in D];heapq.heapify(h);doel={b for b in N if b!=a and km(a,b)<14}
        while h and h[0][0]<45000/.73:
            d,n=heapq.heappop(h)
            if d>D[n]:continue
            for m in A[n]:
                e=d+math.dist(P[n],P[m])
                if e<D.get(m,9e9):D[m]=e;heapq.heappush(h,(e,m))
        raar+=[(round(min((D.get(i,9e9) for i in W[b]),default=9e9)*.73/1000/km(a,b),1),a,b,round(km(a,b),1)) for b in doel if a<b]
    assert not any(r[0]>1e3 and r[3]<14 and {r[1],r[2]}=={'Beilen','Hoogeveen'} for r in raar);raar=sorted((r for r in raar if r[0]>2.2 and r[3]>2),reverse=True);print(len(raar),'paren met een omweg');print(*(r[:3] for r in raar[:45]),sep='\n')
if __name__=='__main__':main()

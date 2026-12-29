# Maakt site/kaart/routenet.json: het wegennet voor de routeplanner, uit de kaarttegels (OpenStreetMap) van pack.py.
# Snelwegen tot en met doorgaande lokale wegen, met rijrichting. Kleine straten zitten er niet in.
# Draaien vanuit de hoofdmap: python3 kaartdata/routenet.py       (extra nodig: mapbox-vector-tile)
import collections,glob,gzip,json,math,struct
import mapbox_vector_tile as mv
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from shapely.geometry import LineString,Point,shape
from shapely.strtree import STRtree
def pk(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[:4])[0];h=json.loads(b[4:4+n]);return {t:b[4+n+o:4+n+o+l] for t,(o,l) in h['t'].items()}
K={'motorway':0,'trunk':1,'primary':2,'secondary':3,'tertiary':4}
def clip(l,x0,y0,x1,y1):
    # knipt een lijn op de tegelrand (Liang-Barsky per stuk)
    uit=[];cur=[]
    for a,b in zip(l,l[1:]):
        dx,dy=b[0]-a[0],b[1]-a[1];t0,t1=0,1;ok=True
        for p,q in((-dx,a[0]-x0),(dx,x1-a[0]),(-dy,a[1]-y0),(dy,y1-a[1])):
            if p==0:
                if q<0:ok=False
            else:
                r=q/p
                if p<0:t0=max(t0,r)
                else:t1=min(t1,r)
        if not ok or t0>=t1:
            if cur:uit.append(cur);cur=[]
            continue
        A=(round(a[0]+t0*dx),round(a[1]+t0*dy));B=(round(a[0]+t1*dx),round(a[1]+t1*dy))
        if not cur:cur=[A]
        elif cur[-1]!=A:uit.append(cur);cur=[A]
        if B!=A:cur.append(B)
        if t1<1:uit.append(cur);cur=[]
    if cur:uit.append(cur)
    return [c for c in uit if len(c)>1]
def werk(f):
    o=[];pl=[]
    for t,d in pk(f).items():
        z,x,y=map(int,t.split('/'))
        if z!=13:continue
        L=mv.decode(gzip.decompress(d),default_options={'y_coord_down':True})
        for q in L.get('place',{'features':[]})['features']:
            p=q['properties']
            if p.get('class') in('city','town','village','hamlet','suburb'):
                c=q['geometry']['coordinates'];c=c if isinstance(c[0],(int,float)) else c[0]
                if 0<=c[0]<4096 and 0<=c[1]<4096:pl.append((p.get('name:nl') or p['name'],p['class'],p.get('rank'),x*4096+c[0],y*4096+c[1]))
        for q in L.get('transportation',{'features':[]})['features']:
            p=q['properties'];g=q['geometry'];k=K.get(p.get('class'))
            if k is None or 'Line' not in g['type']:continue
            for l in([g['coordinates']] if g['type']=='LineString' else g['coordinates']):
                l=[(x*4096+a,y*4096+b) for a,b in l]
                if p.get('oneway')==-1:l=l[::-1]
                for c in clip(l,x*4096,y*4096,x*4096+4096,y*4096+4096):o.append((k,1 if p.get('ramp') else 0,1 if p.get('oneway') in(1,-1) else 0,p.get('layer') or 0,c))
    return o,pl
def main():
    A=[];P=[]
    with ProcessPoolExecutor(6) as ex:
        for o,p in ex.map(werk,glob.glob('site/kaart/d-*.bin')):A+=o;P+=p
    # 1. dezelfde lijn kan in twee klassen of tegels staan
    S=set();W=[]
    for a in A:
        k=(a[3],a[4][0],a[4][-1],len(a[4]))
        if k in S:continue
        S.add(k);W.append(a)
    # 2. knopen: hoekpunten met zelfde plek en laag; eindpunten koppelen lagen
    par=[];ids={};xy=[]
    def nieuw(p):par.append(len(par));xy.append(p);return len(par)-1
    def vind(i):
        while par[i]!=i:par[i]=par[par[i]];i=par[i]
        return i
    def bind(a,b):
        a,b=vind(a),vind(b)
        if a!=b:par[a]=b
    L=[]
    for k,r,o,la,l in W:
        n=[]
        for p in l:
            q=(p[0],p[1],la)
            if q not in ids:ids[q]=nieuw(p)
            n.append(ids[q])
        L.append(n)
    bij=collections.defaultdict(list)
    for (x,y,la),i in ids.items():bij[x,y].append(i)
    ein={i for n in L for i in(n[0],n[-1])}
    for p,v in bij.items():
        if len(v)>1:
            for i in v:
                if i in ein:
                    for j in v:bind(i,j)
    # 3. losse eindjes (tegelrand, afronding): koppel aan het dichtstbijzijnde punt of lijnstuk
    gr=collections.Counter()
    for n in L:
        for a,b in zip(n,n[1:]):gr[vind(a)]+=1;gr[vind(b)]+=1
    los=[i for i in ein if gr[vind(i)]==1];X=np.array(xy,float);T=cKDTree(X);c=0
    for i,js in zip(los,T.query_ball_point(X[los],4.5)):
        b=[(math.dist(xy[i],xy[j]),j) for j in js if vind(j)!=vind(i)]
        if b:bind(i,min(b)[1]);c+=1
    print('los',len(los),'gekoppeld aan punt',c)
    # lijnstukken: zoek via middelpunten
    seg=[(w,s) for w,n in enumerate(L) for s in range(len(n)-1)]
    M=np.array([[(xy[L[w][s]][0]+xy[L[w][s+1]][0])/2,(xy[L[w][s]][1]+xy[L[w][s+1]][1])/2] for w,s in seg]);R=np.array([math.dist(xy[L[w][s]],xy[L[w][s+1]])/2 for w,s in seg])
    gr=collections.Counter(vind(i) for n in L for i in n);rest=[i for i in los if gr[vind(i)]==1];ins=collections.defaultdict(list);c=0
    for g0,g1 in((0,60),(60,400),(400,6000)):
        m=np.where((R>=g0)&(R<g1))[0];Tk=cKDTree(M[m])
        for i,js in zip(rest,Tk.query_ball_point(X[rest],g1+5)):
            if gr[vind(i)]!=1:continue
            for j in js:
                w,s=seg[m[j]];a,b=xy[L[w][s]],xy[L[w][s+1]]
                if vind(i) in(vind(L[w][s]),vind(L[w][s+1])):continue
                dx,dy=b[0]-a[0],b[1]-a[1];u=((xy[i][0]-a[0])*dx+(xy[i][1]-a[1])*dy)/(dx*dx+dy*dy or 1)
                if 0<u<1 and math.dist(xy[i],(a[0]+u*dx,a[1]+u*dy))<3:ins[w,s].append((u,i));gr[vind(i)]=9;c+=1;break
    print('aan lijnstuk',c,'los over',len(rest)-c)
    # 4. gerichte kanten
    E=[]
    _lat=lambda y:math.degrees(math.atan(math.sinh(math.pi*(1-2*y/2**25))));_lon=lambda x:x/2**25*360-180
    UN=40075016/2**25*math.cos(math.radians(52.2))
    for w,(n,(k,r,o,la,l)) in enumerate(zip(L,W)):
        m=[n[0]]
        for s in range(len(n)-1):
            m+=[i for u,i in sorted(ins.get((w,s),[]))]+[n[s+1]]
        E.append((k,r,o,[(vind(i),xy[i]) for i in m]))
    use=collections.defaultdict(list)   # knoop -> kanten
    seen=set();ED=[]
    for k,r,o,m in E:
        for (a,pa),(b,pb) in zip(m,m[1:]):
            if a==b:continue
            q=(a,b,o) if o else (min(a,b),max(a,b),0)
            if q in seen:continue
            seen.add(q);i=len(ED);ED.append((k,r,o,a,b,pa,pb));use[a].append(i);use[b].append(i)
    # keten: doorlopen zolang een knoop precies 2 kanten van dezelfde soort heeft
    def door(n):
        u=use[n]
        if len(u)!=2:return False
        p,q=ED[u[0]],ED[u[1]]
        if p[:3]!=q[:3]:return False
        if p[2]:return (p[4]==n)!=(q[4]==n)
        return True
    af=[0]*len(ED);C=[]
    def loop(i,n):
        # loop vanaf knoop n over kant i tot een echte knoop
        pts=[]
        while 1:
            af[i]=1;k,r,o,a,b,pa,pb=ED[i]
            if a==n:pts.append((pa,pb));n=b
            else:pts.append((pb,pa));n=a
            if not door(n):return n,pts
            j=[x for x in use[n] if x!=i]
            if not j or af[j[0]]:return n,pts
            i=j[0]
    for n in list(use):
        if door(n):continue
        for i in use[n]:
            if af[i]:continue
            k,r,o,a,b,*_=ED[i]
            if o and a!=n:continue
            e,pts=loop(i,n);C.append((k,r,o,n,e,[pts[0][0]]+[p[1] for p in pts]))
    print('kanten',len(ED),'na samenvoegen',len(C),'over',af.count(0))
    # alleen het deel waarin je overal heen en weer terug kunt
    i=[c[3] for c in C]+[c[4] for c in C if not c[2]];j=[c[4] for c in C]+[c[3] for c in C if not c[2]];N=max(max(i),max(j))+1
    _,lb=connected_components(coo_matrix((np.ones(len(i)),(i,j)),shape=(N,N)),directed=True,connection='strong')
    g=np.bincount(lb).argmax();B=[c for c in C if lb[c[3]]==g and lb[c[4]]==g];print('sterk verbonden',len(B),'weg',len(C)-len(B),collections.Counter(c[0] for c in B))
    ln=lambda l:sum(math.dist(a,b) for a,b in zip(l,l[1:]))*UN
    print('km weg',round(sum(ln(c[5]) for c in C if not(lb[c[3]]==g and lb[c[4]]==g))/1000),'km over',round(sum(ln(c[5]) for c in B)/1000))
    AB='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
    def v(n):
        n=(-n<<1)-1 if n<0 else n<<1;s=''
        while n>31:s+=AB[n&31|32];n>>=5
        return s+AB[n]
    TOL=5
    kn={};Kx=[]
    # knopen op volgorde van ligging voor kleine verschillen
    pos={}
    for c in B:pos.setdefault(c[3],c[5][0]);pos.setdefault(c[4],c[5][-1])
    orde=sorted(pos,key=lambda n:(pos[n][1]//3000,pos[n][0] if (pos[n][1]//3000)%2 else -pos[n][0]));kn={n:i for i,n in enumerate(orde)}
    O=(17170000,10700000);S2=2 # rooster van 2 eenheden = ca. 1,5 m
    R_=lambda p:(round((p[0]-O[0])/S2),round((p[1]-O[1])/S2))
    s=[];x=y=0
    for n in orde:
        p=R_(pos[n]);s.append(v(p[0]-x)+v(p[1]-y));x,y=p
    kd=''.join(s);B.sort(key=lambda c:(kn[c[3]],kn[c[4]]));s=[];pa=0
    for k,r,o,a,b,l in B:
        l=list(LineString(l).simplify(TOL).coords) if len(l)>2 else l
        q=R_(pos[a]);z=v(kn[a]-pa)+v(kn[b]-kn[a])+AB[k|r<<3|o<<4]+v(len(l)-2);pa=kn[a]
        for p in l[1:-1]:
            p=R_(p);z+=v(p[0]-q[0])+v(p[1]-q[1]);q=p
        s.append(z)

    # Plaatsen om uit te kiezen. Komt een naam vaker voor, dan staat de gemeente erbij.
    gem=[(n,shape(dict(type='MultiPolygon',coordinates=v))) for n,v in json.load(open('geo/gemeenten.json')).items()];T=STRtree([q for _,q in gem]);H={}
    for n,k,_,x,y in P:
        if k in('hamlet','suburb'):continue
        c=(round(_lon(x),4),round(_lat(y),4));q=[gem[i][0] for i in T.query(Point(c),predicate='within')]
        if q:H.setdefault(n,{}).setdefault(q[0],c)
    pl=[[n if len(v)==1 or n==q else f'{n} ({q})',*c] for n,v in H.items() for q,c in v.items()]
    pl.sort(key=lambda p:p[0]);o=json.dumps(dict(o=O,s=S2,n=len(orde),m=len(B),k=kd,e=''.join(s),p=pl),ensure_ascii=False,separators=(',',':'))
    open('site/kaart/routenet.json','w').write(o);print(len(orde),'knopen',len(B),'wegen',len(pl),'plaatsen',round(len(o)/1e6,2),'MB, ingepakt',round(len(gzip.compress(o.encode()))/1e6,2))
if __name__=='__main__':main()

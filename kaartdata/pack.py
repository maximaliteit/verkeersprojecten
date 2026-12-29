# Snijdt de landelijke kaart (OpenMapTiles, OSM) in kleine pakketten: z0-8 samen, z9-11 per z8-tegel, z12-13 per z10-tegel
from pmtiles.reader import Reader,MmapSource,all_tiles
import gzip,json,struct,collections,os,glob,zlib
def vi(b,i):
    n=s=0
    while 1:
        c=b[i];i+=1;n|=(c&127)<<s;s+=7
        if c<128:return n,i
def lname(b):
    i=0
    while i<len(b):
        t,i=vi(b,i);w=t&7
        if w==2:
            l,i=vi(b,i)
            if t>>3==1:return b[i:i+l].decode()
            i+=l
        elif w==0:_,i=vi(b,i)
        elif w==5:i+=4
        elif w==1:i+=8
st=collections.Counter()
def strip(d,z):
    b=gzip.decompress(d);o=[];i=0
    drop={'housenumber','building','aerodrome_label','poi','mountain_peak'}
    while i<len(b):
        s=i;t,i=vi(b,i);l,i=vi(b,i);e=i+l
        n=lname(b[i:e]);st[z,n]+=e-s
        if n not in drop:o.append(b[s:e])
        i=e
    return gzip.compress(b''.join(o),9,mtime=0)
for f in glob.glob('site/kaart/*.bin'):os.remove(f)
f=open('geo/dl/nl.pmtiles','rb');P=collections.defaultdict(dict)
for (z,x,y),d in all_tiles(MmapSource(f)):
    if z>13:continue
    d=strip(d,z)
    if len(d)<=20:continue
    k='n0' if z<9 else f'm-{x>>z-8}-{y>>z-8}' if z<12 else f'd-{x>>z-10}-{y>>z-10}'
    P[k][f'{z}/{x}/{y}']=d
def w(k,ts,**ex):
    h={};bl=[];off=0;seen={}
    for t,d in ts.items():
        if d not in seen:seen[d]=off;bl.append(d);off+=len(d)
        h[t]=[seen[d],len(d)]
    j=json.dumps(dict(t=h,**ex),separators=(',',':')).encode()
    open(f'site/kaart/{k}.bin','wb').write(struct.pack('<I',len(j))+j+b''.join(bl))
names=[k for k in P if k!='n0']
for k,ts in P.items():w(k,ts,**({'p':names} if k=='n0' else {}))
s={k:os.path.getsize(f'site/kaart/{k}.bin') for k in P};print(len(s),round(sum(s.values())/1e6,1),'MB; n0',round(s['n0']/1e6,2));print(sorted(((round(v/1e6,2),k) for k,v in s.items()),reverse=True)[:6])
print([(k,round(v/1e6)) for k,v in st.most_common(16)])

# Haalt de gemeentegrenzen op bij PDOK (CBS, gegeneraliseerd) en schrijft geo/gemeenten.json. Nodig na een herindeling.
# Draaien vanuit de hoofdmap: python3 kaartdata/gemeentegrenzen.py 2026
import json,sys,urllib.request
from shapely.geometry import shape
u='https://api.pdok.nl/cbs/gebiedsindelingen/ogc/v1/collections/gemeente_gegeneraliseerd/items?f=json&limit=1000';F=[];jaar=sys.argv[1]
while u:
    with urllib.request.urlopen(u,timeout=60) as r:d=json.load(r)
    F+=[f for f in d['features'] if str(f['properties']['jaarcode'])==jaar];u=next((l['href'] for l in d['links'] if l['rel']=='next'),None)
O={}
for f in F:
    g=shape(f['geometry']).simplify(.0003);g=getattr(g,'geoms',[g])
    n=f['properties']['statnaam'];O[{"'s-Gravenhage":'Den Haag','Bergen (L.)':n,'Bergen (NH.)':n}.get(n,n.split(' (')[0])]=[[[[round(x,4),round(y,4)] for x,y in r.coords] for r in[p.exterior,*p.interiors]] for p in g]
assert len(O)>300,len(O)
json.dump(dict(sorted(O.items())),open('geo/gemeenten.json','w'),ensure_ascii=False,separators=(',',':'));print(len(O),'gemeenten')

# Bouwt de kaartlagen: site/kaart/*.json
import json,os,collections
import shapely
from shapely.geometry import shape,Polygon,LineString,MultiLineString,box,mapping
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
os.makedirs('site/kaart',exist_ok=True)
D='geo/dl/'
def rnd(c,n): return [rnd(x,n) for x in c] if isinstance(c[0],(list,tuple)) else [round(c[0],n),round(c[1],n)]
def fc(fs): return {'type':'FeatureCollection','features':fs}
def ft(g,n=4,**p): m=mapping(g);return {'type':'Feature','properties':p,'geometry':{'type':m['type'],'coordinates':rnd(m['coordinates'],n)}}
def dump(n,o):
    with open('site/kaart/'+n,'w') as f:json.dump(o,f,ensure_ascii=False,separators=(',',':'))
    print(n,round(os.path.getsize('site/kaart/'+n)/1e6,2),'MB')
B=box(.3,49.6,10.2,54.8);NLB=box(2.6,50.55,7.4,53.9)
raw=json.load(open(D+'water_raw.json'))['coordinates'];W=[]
for p in raw:
    g=Polygon(p[0],p[1:])
    if not g.intersects(B):continue
    g=shapely.make_valid(g).intersection(B)
    W+= [x for x in getattr(g,'geoms',[g]) if x.geom_type=='Polygon']
print('water',len(W),sum(x.area for x in W))
ij=shapely.Point(5.35,52.8);print('IJsselmeer is water:',any(x.contains(ij) for x in W),'Markermeer',any(x.contains(shapely.Point(5.2,52.55)) for x in W),'Noordzee',any(x.contains(shapely.Point(3.6,52.5)) for x in W))
def simp(tol,amin):
    o=[]
    for g in W:
        if g.area<amin*(1 if g.intersects(NLB) else 60):continue
        s=g.simplify(tol)
        for x in getattr(s,'geoms',[s]):
            if x.geom_type=='Polygon' and x.area>=amin: o.append(Polygon(x.exterior,[r for r in x.interiors if Polygon(r).area>amin]))
    return o
hi=simp(.00005,4e-7);dump('water.json',fc([ft(g,a=round(g.area*1e6)) for g in hi]))
lo=simp(.0018,3e-4);json.dump(fc([ft(g,3,a=99999) for g in lo]),open('geo/water_lo.json','w'),separators=(',',':'));print('lo',os.path.getsize('geo/water_lo.json'))
# provincie- en landsgrenzen op land
P=[shapely.make_valid(shape(f['geometry'])) for f in json.load(open('geo/prov.json'))['features']]
wb=unary_union([g.buffer(.002) for g in simp(.001,2e-4)])
bl=unary_union([p.boundary for p in P]).difference(wb)
ab=unary_union([shapely.make_valid(shape(f['geometry'])) for f in json.load(open('geo/ne_10m_admin_0_countries.json'))['features'] if f['properties']['ADM0_A3'] in('BEL','DEU','FRA','GBR','LUX')]).intersection(B).difference(unary_union(P))
json.dump({'grens':fc([ft(bl,3)]),'buiten':fc([ft(ab.simplify(.001),3)])},open('geo/admin.json','w'),separators=(',',':'))
# snelwegen
g=collections.defaultdict(list)
for f in json.load(open(D+'snelwegplanner1/nederlandse_snelwegen.geojson'))['features']:
    if f['geometry']['type']=='LineString':g[f['properties'].get('ref') or ''].append(LineString([c[:2] for c in f['geometry']['coordinates']]))
R=[]
for r,l in g.items():
    m=linemerge(l) if len(l)>1 else l[0]
    for x in getattr(m,'geoms',[m]):R.append(ft(x.simplify(.00004),5,r=r.replace(';','/')))
dump('snelwegen.json',fc(R))
# overige rijkswegen en spoor (Natural Earth, grover)
ne=json.load(open('geo/nlroads.json'))['features']
json.dump(fc([dict(type='Feature',properties={'r':f['properties']['local'] or ''},geometry=f['geometry']) for f in ne if f['properties']['type']!='Ferry Route' and not(f['properties']['expressway']==1 and f['properties']['type']=='Major Highway')]),open('geo/nroads.json','w'),separators=(',',':'))
# Amsterdam
b=json.load(open(D+'Bike-Amsterdam/docs/data/base.json'))
dump('amsterdam.json',{k:(b[k] if k!='roads' else [r for r in b[k] if r[0]<=7]) for k in('o','s','bbox','names','roads','rail','canals','water','green','field','places','stations','parks')})
bd=json.load(open(D+'Bike-Amsterdam/docs/data/buildings.json'));print({k:str(v)[:60] for k,v in bd.items()} if len(bd)<12 else list(bd)[:4])
dump('gebouwen.json',bd)

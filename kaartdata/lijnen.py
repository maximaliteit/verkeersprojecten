import json,gzip,math
from pmtiles.reader import Reader,MmapSource
import mapbox_vector_tile as mv
r=Reader(MmapSource(open('geo/dl/nl.pmtiles','rb')));O={'spoor':[],'weg':[]};R={};Z=11;n=2**Z
for x in range(1039,1066):
    for y in range(660,691):
        d=r.get(Z,x,y)
        if not d:continue
        T_=mv.decode(gzip.decompress(d),default_options={'y_coord_down':True});N_=T_.get('transportation_name')
        for f in (N_ or {'features':[]})['features']:
            g=f['geometry']
            if 'Line' not in g['type']:continue
            for q in str(f['properties'].get('ref','')).split(';'):
                for l in ([g['coordinates']] if g['type']=='LineString' else g['coordinates']):
                    if q[:1] in('A','N'):R.setdefault(q,[]).append([[(x+a/N_['extent'])/n*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*(y+b/N_['extent'])/n))))] for a,b in l])
        t=T_.get('transportation')
        if not t:continue
        E=t['extent']
        for f in t['features']:
            c=f['properties'].get('class');k='spoor' if c=='rail' else 'weg' if c in('trunk','primary','secondary','motorway') else None
            g=f['geometry']
            if not k or 'Line' not in g['type']:continue
            for l in ([g['coordinates']] if g['type']=='LineString' else g['coordinates']):
                O[k].append([[ (x+a/E)/n*360-180, math.degrees(math.atan(math.sinh(math.pi*(1-2*(y+b/E)/n))))] for a,b in l])
print({k:len(v) for k,v in O.items()});json.dump(O,open('geo/lijnen.json','w'))

json.dump(R,open('geo/refs.json','w'));print(len(R),{k:len(R.get(k,[])) for k in('A2','A12','N33','N35','N36','N279','N65','N50','N11')})

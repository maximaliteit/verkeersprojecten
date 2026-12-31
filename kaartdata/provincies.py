# Zoekt bij elke gemeente de provincie op bij PDOK (Kadaster) en schrijft geo/provincies.json. Nodig na een herindeling.
# Draaien vanuit de hoofdmap, na gemeentegrenzen.py: python3 kaartdata/provincies.py
import json,subprocess
G=json.load(open('geo/gemeenten.json'));V={}
for s in range(0,500,100):
    r=subprocess.run(['curl','-sf','-m','30','-G','https://api.pdok.nl/bzk/locatieserver/search/v3_1/free','--data-urlencode','q=*:*','--data-urlencode','fq=type:gemeente','-d',f'rows=100&start={s}&fl=gemeentenaam,provincienaam&sort=gemeentecode asc'.replace(' ','%20')],check=True,capture_output=True).stdout
    for d in json.loads(r)['response']['docs']:V[d['gemeentenaam']]={'Fryslân':'Friesland'}.get(d['provincienaam'],d['provincienaam'])
V={{"'s-Gravenhage":'Den Haag','Hengelo (O)':'Hengelo','Bergen (NH)':'Bergen (NH.)','Bergen (L)':'Bergen (L.)'}.get(n,n):p for n,p in V.items()}
print(len(V),'opgehaald; niet gevonden:',[n for n in G if n not in V],'; over:',[n for n in V if n not in G])
O={n:V[n] for n in G if n in V}
assert len(O)==len(G) and len(set(O.values()))==12,(len(O),set(O.values()))
json.dump(O,open('geo/provincies.json','w'),ensure_ascii=False,indent=0);print(len(O),'gemeenten')

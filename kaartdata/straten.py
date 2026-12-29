# Haalt de ligging op van alle straten uit lokaal.py en gemeenten.py. Draai vanuit de hoofdmap, met internet.
# Bron: PDOK Locatieserver (Kadaster, open data). Resultaat: geo/straten.json.
import json,re,urllib.parse,urllib.request
from concurrent.futures import ThreadPoolExecutor
exec(open('lokaal.py').read());exec(open('gemeenten.py').read())
GEM={'Den Haag':"'s-Gravenhage"}
def pdok(q):
    for n in range(3):
        try:
            with urllib.request.urlopen('https://api.pdok.nl/bzk/locatieserver/search/v3_1/free?'+urllib.parse.urlencode(q),timeout=30) as r:return json.load(r)['response']['docs']
        except OSError:
            if n==2:raise
def vraag(sleutel):
    stad,straat=sleutel
    if straat[0]=='~':  # midden van een buurt, wijk of dorp
        docs=pdok([('q',straat[1:]),('fq','type:(buurt OR wijk OR woonplaats)'),('fq',f'gemeentenaam:"{GEM.get(stad,stad)}"'),('fl','weergavenaam,centroide_ll'),('rows',5)])
        k=[d for d in docs if d['weergavenaam'].lower().startswith(straat[1:].lower())]
        return (sleutel,[[[float(v) for v in re.findall(r'[\d.]+',k[0]['centroide_ll'])]]],None) if k else (sleutel,None,docs)
    naam,_,plaats=straat.partition('@');g=GEM.get(stad,stad)
    docs=pdok([('q',naam),('fq','type:weg'),('fq',f'gemeentenaam:"{g}"'),('fl','straatnaam,woonplaatsnaam,geometrie_ll'),('rows',25)])
    if not docs:  # het filter op gemeente werkt niet voor namen met 'aan den'
        docs=[d for d in pdok([('q',naam+' '+g),('fq','type:weg'),('fl','straatnaam,woonplaatsnaam,gemeentenaam,geometrie_ll'),('rows',25)]) if d['gemeentenaam']==g]
    goed=[d for d in docs if d['straatnaam'].lower()==naam.lower()]
    keus=[d for d in goed if d['woonplaatsnaam']==(plaats or g)] or ([] if plaats else goed)
    if len(keus)!=1:return sleutel,None,[(d['straatnaam'],d['woonplaatsnaam']) for d in (goed or docs)[:6]]
    lijnen=[[[float(v) for v in p.split()] for p in l.split(',')] for l in re.findall(r'\(([^()]+)\)',keus[0]['geometrie_ll'])]
    return sleutel,lijnen,None
if __name__=='__main__':
    nodig=sorted({(d['a'],s) for d in LOKAAL for p in d['plek'] if isinstance(p,str) for s in re.split(r'\||\sx\s',p) if ';' not in s})
    uit={}
    for (stad,s),l,fout in ThreadPoolExecutor(6).map(vraag,nodig):
        if l:uit.setdefault(stad,{})[s]=l
        else:print('NIET GEVONDEN:',stad,s,'| lijkt op:',fout)
    json.dump(uit,open('geo/straten.json','w'),ensure_ascii=False,separators=(',',':'))
    print({k:len(v) for k,v in uit.items()},'van',len(nodig))

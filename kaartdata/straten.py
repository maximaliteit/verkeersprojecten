# Haalt de ligging op van alle straten uit lokaal.py. Draai vanuit de hoofdmap, met internet.
# Bron: PDOK Locatieserver (Kadaster, open data). Resultaat: geo/straten.json.
import json,re,urllib.parse,urllib.request
from concurrent.futures import ThreadPoolExecutor
exec(open('lokaal.py').read())
GEM={'Den Haag':"'s-Gravenhage"}
def vraag(sleutel):
    stad,straat=sleutel;naam,_,plaats=straat.partition('@');g=GEM.get(stad,stad)
    q=urllib.parse.urlencode([('q',naam),('fq','type:weg'),('fq',f'gemeentenaam:"{g}"'),('fl','straatnaam,woonplaatsnaam,geometrie_ll'),('rows',25)])
    with urllib.request.urlopen('https://api.pdok.nl/bzk/locatieserver/search/v3_1/free?'+q,timeout=30) as r:docs=json.load(r)['response']['docs']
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

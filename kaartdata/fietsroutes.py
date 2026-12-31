# Maakt geo/fietsroutes.json: ligging van doorfietsroutes over bestaande fietspaden en straten. Draai vanuit de hoofdmap, met internet.
# De punten komen van de kaartjes op de projectpagina's. Daartussen volgt de lijn OpenStreetMap, via de openbare fietsroutedienst van FOSSGIS.
# Alleen gebruiken om deze kaartdata te maken, nooit in de site zelf.
# Met namen erachter (fietsroutes.py f1 f225) worden alleen die routes opnieuw gemaakt.
import json,math,subprocess,sys,time
S=json.load(open('geo/stations.json'))
kaart=lambda P,x,y,lon,lat,kx,ky:[(lon+(a-x)*kx,lat-(b-y)*ky) for a,b in P]
al=lambda *P:kaart(P,448,122,4.65731,52.12464,2.817e-4,1.744e-4)   # kaartje Alphen, Bodegraven, Gouda
f20=lambda *P:kaart(P,765,468,4.6577,51.9777,2.336e-4,1.439e-4)     # kaartje Gouda - Rotterdam
R={
'gouda-alphen':[al((448,122),(475,168),(485,205),(463,274),(436,322),(415,329),(405,405),(403,434),(421,468),(415,520),(420,575),(418,630),(455,690),(484,697))+[(4.6830,52.0208),(4.7058,52.0185)]],
'gouda-bodegraven':[al((770,365),(740,435),(680,505),(682,531),(657,625))+[(4.7191,52.0330),(4.7185,52.0262),(4.7063,52.0212),(4.7058,52.0185)]],
'gouda-rotterdam':[f20((985,188),(990,220),(973,253),(897,307),(858,365),(845,400),(790,424),(757,467),(715,481),(678,510),(653,542),(610,633),(556,677),(480,743),(440,777))+[(4.5576,51.9216),(4.5335,51.9217),(4.5100,51.9205),(4.46649,51.92434)]],
'krimpenerwaard':[[(4.5018,51.9190),(4.5185,51.9159),(4.5300,51.9075),(4.5440,51.9062),(4.5623,51.9094),(4.5795,51.9169),(4.5874,51.9109),(4.5966,51.9061),(4.6327,51.8980),(4.6428,51.9006),(4.6850,51.9005)],[(4.5778,51.9173),(4.5576,51.9216)]],
'velostrada':[[S['Leiden Centraal'],S['De Vink'],S['Voorschoten'],S['Den Haag Mariahoeve'],S['Den Haag Laan van NOI']]],
'rotterdam-dordrecht':[[S['Rotterdam Blaak'],(4.5000,51.9120),(4.5232,51.8939),(4.5520,51.8840),(4.6006,51.8715),(4.6370,51.8420),(4.6460,51.8171),(4.6590,51.8150),S['Dordrecht'],(4.6805,51.7966)],[(4.5260,51.9180),(4.5462,51.9100),(4.5425,51.9040),(4.5520,51.8840)]],
'n209':[[(4.5220,51.9936),(4.5263,52.0046),(4.5290,52.0081)]],
'bels-lijntje':[[(4.9336,51.4550),(4.9545,51.4769)],[(4.9678,51.4830),(5.0270,51.5286),(5.0737,51.5432)]],
'f629':[[(5.0584,51.5800),(5.0011,51.5935),(4.9293,51.6200),(4.9179,51.6284),(4.8500,51.6478)]],
'f348':[[(6.2146,52.2224),(6.1973,52.2015),(6.2121,52.1844),(6.2201,52.1766),(6.2063,52.1505)]],
'f1':[[S['Hilversum'],S['Baarn'],(5.2872,52.2054),(5.3029,52.1942),(5.3270,52.1766),S['Amersfoort Centraal']]],
'f225':[[(5.1750,52.0850),(5.1816,52.0761),(5.1896,52.0714),(5.1906,52.0680),(5.2566,52.0578),(5.2913,52.0490),(5.3450,52.0340),(5.4247,52.0130),(5.4798,51.9997),S['Veenendaal Centrum']]],
'groene-as':[[(6.6042,53.1136),(6.6034,53.1456)]],
'veere':[[(3.6695,51.5443),(3.6765,51.5398),(3.6880,51.5213)]],
'n784':[[(5.9296,52.0020),(5.9302,52.0135)]],
'n464':[[(4.2224,52.0220),(4.2404,52.0229),(4.2502,52.0261),(4.2590,52.0290)]],
}
km=lambda a,b:math.hypot((a[0]-b[0])*68.5,(a[1]-b[1])*111.2)
def recht(l):
    # Een punt van een kaartje ligt soms net naast de route. Komt de lijn binnen 1,5 km terug op dezelfde plek, sla dat stuk dan over.
    i=0;u=[]
    while i<len(l):
        u.append(l[i]);d=0;v=i
        for j in range(i+1,len(l)):
            d+=km(l[j-1],l[j])
            if d>1.5:break
            if km(l[i],l[j])<.012 and d>.03:v=j
        i=v+1
    return u
if __name__=='__main__':
    alleen=sys.argv[1:];uit=json.load(open('geo/fietsroutes.json')) if alleen else {}
    for n,delen in R.items():
        if alleen and n not in alleen:continue
        uit[n]=[]
        for P in delen:
            u='https://routing.openstreetmap.de/routed-bike/route/v1/driving/'+';'.join(f'{a:.5f},{b:.5f}' for a,b in P)+'?overview=full&geometries=geojson&continue_straight=false'
            r=json.loads(subprocess.run(['curl','-sf','-m','30','-A','verkeerskaart/1.0',u],check=True,capture_output=True).stdout)['routes'][0];time.sleep(1.1)
            l=recht(r['geometry']['coordinates']);uit[n].append([[round(a,5),round(b,5)] for a,b in l])
            print(n,round(r['distance']/1000,1),'km, opgeschoond',round(sum(map(km,l,l[1:])),1),'| omweg per stuk:',[round(l['distance']/1000/max(.05,km(p,q)),2) for l,p,q in zip(r['legs'],P,P[1:])])
    json.dump(uit,open('geo/fietsroutes.json','w'),separators=(',',':'))

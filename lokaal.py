# Lokale projecten van Rotterdam, Den Haag en Utrecht. Amsterdam staat in bouw.py.
# lk(stad, naam, pagina, start, klaar, bucket, soort, tekst, plek...)  bucket: 'nu', een jaartal, '?' of 'x'
# plek: 'Straat' = hele straat, 'Straat|A|B' = deel tussen de kruisingen met A en B,
#       (A of B mag ook een punt zijn, zoals 5.105;52.053)
#       'A x B' = kruispunt, (lengtegraad, breedtegraad) = punt.
# Nieuwe straat gebruikt? Draai eerst: python3 kaartdata/straten.py
LOKAAL=[]
SITE={'Rotterdam':'https://www.rotterdam.nl/','Den Haag':'https://bereikbarestad.denhaag.nl/werkzaamheden/','Utrecht':'https://www.utrecht.nl/'}
PROV={'Rotterdam':'Zuid-Holland','Den Haag':'Zuid-Holland','Utrecht':'Utrecht'}
AAN,OND,AFS='Aanleg','Onderhoud','Afsluiting'
def lk(stad,n,url,s,e,b,k,x,*plek,t='weg'):
    LOKAAL.append(dict(n=n,r='',t=t,b=b,s=s,e=e,k=k,p=PROV[stad],x=x,src=['Gemeente '+stad,SITE[stad]+url],a=stad,plek=plek))
def rd(*a,**k):lk('Rotterdam',*a,**k)
def dh(*a,**k):lk('Den Haag',*a,**k)
def ut(*a,**k):lk('Utrecht',*a,**k)
WV='wonen-en-leven/verkeer/verkeersprojecten/'

# ---------------- Rotterdam
rd('Hofplein','hofplein','april 2025','eind 2027','nu',AAN,'Het verkeersplein wordt een groen stadsplein met minder auto’s en meer ruimte voor voetgangers en fietsers.','Hofplein')
rd('Claes de Vrieselaan','herinrichting-claes-de-vrieselaan','30 maart 2026','2027','nu',OND,'Nieuw riool en een nieuwe inrichting. In 2027 is het deel tussen Mathenesserlaan en Middellandplein aan de beurt. Er is steeds één kant van de straat dicht voor auto’s en fietsers.','Claes de Vrieselaan')
rd('Kootsekade','kootsekade','eind augustus 2026','april 2027','nu',OND,'Nieuw riool in de Kootsekade en een deel van de Bergse Rechter Rottekade.','Kootsekade')
rd('Riolering Heemraadsplein','riolering-heemraadsplein','juni 2025','eind 2027','nu',OND,'Vervanging van het hoofdriool in Rotterdam-West en van de pompen in het gemaal. Dit kan ook hinder geven voor het openbaar vervoer.','Heemraadsplein')
rd('Bramanteplein en Prinsessenflats','bramanteplein-en-prinsessenflats','5 oktober 2026 (fase B)','halverwege 2027','nu',AAN,'Nieuwe inrichting van de straten rond de Prinsessenflats in Prinsenland. De eerste fase is klaar.','Bramanteplein')
rd('Westersingel','westersingel','4 januari 2027','januari 2028','2027',OND,'Nieuw riool en een nieuwe leiding voor stadswarmte tussen Kruisplein en Eendrachtsplein. Tussen Kruisplein en Nieuwe Binnenweg is de straat dicht voor auto’s en fietsers.','Westersingel')
rd('Stadhoudersweg','stadhoudersweg','februari 2027','nog niet bekend','2027',OND,'Nieuw riool aan de noordzijde tussen Stadhoudersplein en Schieweg. Het werk aan de weg begint in april en duurt ongeveer vier maanden.','Stadhoudersweg|Stadhoudersplein|Schieweg')
rd('Van Aerssenlaan','van-aerssenlaan','tussen april en juni 2027','nog niet bekend','2027',AAN,'Nieuwe inrichting van de straat langs Diergaarde Blijdorp, met meer groen en een veiligere weg.','Van Aerssenlaan')
rd('Mathenesserlaan','mathenesserlaan','waarschijnlijk voorjaar 2027','nog niet bekend','2027',AAN,'Verbetering van rijbaan, fietspaden, parkeervakken, verlichting en groen.','Mathenesserlaan')
rd('Larikslaan en omgeving','larikslaan','voorjaar 2027','zomer 2028','2027',OND,'Nieuw riool en nieuwe bestrating. De Lijsterbeslaan en een deel van de Meidoornsingel volgen eind 2027.','Larikslaan','Lijsterbeslaan')
rd('Teldersweg en omgeving','riool-teldersweg-en-omgeving','begin 2027','nog niet bekend','2027',OND,'Nieuw riool en nieuwe bestrating in de Teldersweg tussen Van Poeljeweg en Wilgenplaslaan, het Kemperpad en een deel van de Meidoornsingel.','Teldersweg|Van Poeljeweg|Wilgenplaslaan')
rd('Julianastraat Rozenburg','julianastraat-en-omgeving','begin 2027 (riool)','2030','2027',OND,'Nieuw riool en een nieuwe inrichting in de Julianastraat en omgeving. Het werk aan kabels en leidingen is al begonnen.','Julianastraat@Rozenburg')
rd('Prinses Julianalaan','prinses-julianalaan','tweede helft van 2027','nog niet bekend','2027',OND,'Vervanging van riool en bestrating. De indeling van de straat blijft grotendeels gelijk.','Prinses Julianalaan')
rd('Erasmusbuurt','erasmusbuurt','2027','nog niet bekend','2027',OND,'Onderhoud aan riool, straten en groen in onder meer de Erasmusstraat, Rembrandtstraat en Jacob Catsstraat.','Erasmusstraat','Rembrandtstraat','Jacob Catsstraat')
rd('Oude Dorp Heijplaat','het-oude-dorp','voorjaar 2027','ongeveer 2031','2027',OND,'Nieuw riool tegen wateroverlast. Daarna krijgen straten en pleinen een nieuwe inrichting. Het werk duurt ongeveer vier jaar.','Heijplaatstraat')
rd('Fietsroute Maastunneltraverse','fietsroute-maastunneltraverse','2027','2028','2027',AAN,'Veiligere fietsroute op de Henegouwerlaan en de ’s-Gravendijkwal, ook vanwege de komst van een snelle bus.','Henegouwerlaan',"'s-Gravendijkwal",t='fiets')
rd('Boreelstraat en omgeving','boreelstraat','2028','nog niet bekend','2028',OND,'Onderhoud aan riool, straten en groen. De Paetsstraat en omgeving volgen vanaf 2030.','Boreelstraat')

# ---------------- Den Haag
T6='Het spoor en de haltes van tram 6 worden geschikt voor nieuwe trams met een lage instap. '
dh('Conradkade','conradkade-vervanging-kademuur','1 november 2025','30 april 2028','nu',OND,'Vervanging van de kademuur tussen de Laan van Meerdervoort en de Groot Hertoginnelaan.','Conradkade|Laan van Meerdervoort|Groot Hertoginnelaan')
dh('Rosseelsstraat en omgeving','rosseelstraat','maart 2026','juni 2027','nu',OND,'Nieuw of sterker riool in Laakkwartier-West. Het werk gebeurt in vijf delen.','Rosseelsstraat')
dh('Vruchtenbuurt Noord','vruchtenbuurt-noord','15 april 2026','30 september 2028','nu',OND,'Vervanging van het riool en de aansluitingen van huizen. De lijn toont één straat in de buurt.','Vlierboomstraat')
dh('Smidswater','smidswater','eind september 2026','half 2027','nu',OND,'Het riool wordt voor een deel vervangen en voor een deel gerenoveerd.','Smidswater')
dh('Stuyvesantplein en Juliana van Stolberglaan','stuyvesantplein-en-juliana-van-stolberglaan-tramlijn-6','4 januari 2027','23 april 2027','2027',OND,T6+'Het werk gebeurt in delen.','Juliana van Stolberglaan','Stuyvesantplein',t='ov')
dh('Delftselaan','delftselaan','4 januari 2027','26 maart 2027','2027',OND,T6+'Ook de kruising met de Schalk Burgerstraat wordt veiliger.','Delftselaan',t='ov')
dh('Om en Bij','om-en-bij','4 januari 2027','10 december 2027','2027',OND,T6+'Ook het riool en de kademuur worden vernieuwd. De straat is dicht tot 12 november 2027.','Om-en-Bij',t='ov')
dh('Dierenselaan','dierenselaan-tram-6','1 maart 2027','26 maart 2027','2027',OND,'De tramhaltes Nunspeetlaan worden aangepast voor nieuwe trams met een lage instap.','Dierenselaan x Nunspeetlaan',t='ov')
dh('Loudonstraat','loudonstraat-tramlijn-6','30 maart 2027','7 mei 2027','2027',OND,T6+'Er komt een nieuwe halte in het midden van de weg.','Loudonstraat',t='ov')
dh('Paul Krugerlaan','paul-krugerlaan-tramlijn-6','begin 2027','augustus 2027','2027',OND,T6+'Het gaat om het deel tussen Delftselaan en Reitzstraat. De gemeente noemt twee startdata: 15 februari en 30 maart.','Paul Krugerlaan|Delftselaan|Reitzstraat',t='ov')
dh('Het Kleine Loo','het-kleine-loo-tramlijn-6','10 mei 2027','10 september 2027','2027',OND,T6+'Ook de bovenleiding wordt vervangen.','Het Kleine Loo',t='ov')
dh('Hobbemastraat','hobbemastraat-tram-6','28 juni 2027','29 oktober 2027','2027',OND,T6+'Er komt een nieuwe halte in het midden van de weg.','Hobbemastraat',t='ov')
dh('Hobbemaplein en Heemstraat','hobbemaplein-en-heemstraat-tramlijn-6','30 augustus 2027','12 november 2027','2027',OND,T6+'De halte wordt langer en de bovenleiding wordt vervangen.','Hobbemaplein','De Heemstraat',t='ov')
dh('Steijnlaan','steijnlaan-tram-6','30 augustus 2027','24 december 2027','2027',OND,T6+'De straat krijgt ook nieuw asfalt, nieuw riool, fietsstroken en meer groen.','Steijnlaan',t='ov')
dh('Hofzichtlaan','hofzichtlaan-tramlijn-6','13 september 2027','3 december 2027','2027',OND,T6+'Ook de halte Margarethaland wordt aangepast.','Hofzichtlaan',t='ov')
dh('Brouwersgracht','brouwersgracht-tram-6','1 november 2027','24 december 2027','2027',OND,T6.strip(),'Brouwersgracht',t='ov')
dh('Trekvlietbrug','trekvlietbrug-renovatie','maart 2027','oktober 2027','2027',OND,'Renovatie van een van de vier bruggen bij de Neherkade. Het verkeer krijgt hier last van.',(4.33274,52.06852))
dh('Laakbrug','laakbrug-renovatie','november 2027','juni 2028','2027',OND,'Renovatie. De brug is twaalf weken helemaal dicht.',(4.32836,52.06762))
dh('Uilebomen en Boomsluiterskade','uilebomen-en-boomsluiterskade-vervangen-kademuur','2027','zomer 2030','2027',OND,'Vervanging van de kademuur tussen Pletterijkade en Maasstraat. De gemeente noemt zowel januari als de zomer als begin.','Uilebomen','Boomsluiterskade')
dh('Paletplein','paletplein-tram-6','10 januari 2028','28 april 2028','2028',OND,T6+'Ook de verkeerslichten en de bovenleiding worden aangepakt.','Paletplein',t='ov')
dh('Leeghwaterbrug','leeghwaterbrug-renovatie','niet eerder dan 2028','nog niet bekend','2028',OND,'Renovatie van een van de vier bruggen bij de Neherkade.',(4.32275,52.06531))
dh('Calandbrug (Neherkade)','callandbrug-renovatie','niet eerder dan 2028','nog niet bekend','2028',OND,'Renovatie van een van de vier bruggen bij de Neherkade.',(4.31584,52.06149))
dh('Beresteinlaan','beresteinlaan-herinrichting','2028','2030','2028',AAN,'Nieuwe inrichting met meer groen, veilige schoolzones en een maximumsnelheid van 30 kilometer per uur.','Beresteinlaan')
dh('De Mient','de-mient-herinrichting','2029','nog niet bekend','2029',AAN,'Nieuwe inrichting en nieuw riool. De gemeente wil de snelheid verlagen van 50 naar 30 kilometer per uur.','Mient')
dh('Eisenhowerlaan','eisenhowerlaan','2029','nog niet bekend','2029',OND,'Het spoor en de halte World Forum worden geschikt voor nieuwe trams met een lage instap. Auto’s mogen straks 30 kilometer per uur.','Eisenhowerlaan',t='ov')
dh('Binckhorstbrug','binckhorstbrug','nog niet bekend','medio 2029','?',OND,'Vernieuwing van de brug, die niet meer geschikt is voor zwaar verkeer. De brug wordt ook klaargemaakt voor de Vlietlijn.',(4.34353,52.06343))

# ---------------- Utrecht
ut('Lombokplein (Westplein)','verkeershinder','2024','2028','nu',AAN,'Het Westplein, de Leidse Rijn en de Graadt van Roggenweg krijgen een nieuwe inrichting met water en groen.','Westplein')
ut('Maliebaan',WV+'oost/maliebaan','april 2025','2027','nu',AAN,'De middenbaan wordt een autovrij wandel- en fietspad. Ook wordt het riool vervangen.','Maliebaan')
ut('Kaatstraat en Adelaarstraat',WV+'noordoost/fietsroute-om-de-noord','26 oktober 2026','augustus 2027','nu',AAN,'Aanleg van de Fietsroute om de Noord, met werk aan asfalt en brug. De Herenweg volgt van augustus tot december 2027.','Kaatstraat','Adelaarstraat')
ut('Taagdreef en omgeving',WV+'overvecht/taagdreef-en-omgeving-opnieuw-inrichten-openbare-ruimte','augustus 2026','2028','nu',OND,'Alle straten in de buurt krijgen nieuw riool, nieuwe tegels en nieuw asfalt.','Taagdreef')
ut('Niels Bohrweg',WV+'west/niels-bohrweg-verkeersveiliger-maken','26 oktober 2026','begin 2027','nu',AAN,'Veiligere inrichting tussen Rutherfordweg en Maarssenbroeksedijk.','Niels Bohrweg|Rutherfordweg|Maarssenbroeksedijk')
ut('Socrateslaan',WV+'zuidwest/socrateslaan-nieuwe-inrichting','al begonnen','voorjaar 2027','nu',AAN,'De straat is bijna klaar. In het voorjaar van 2027 volgt het laatste groen.','Socrateslaan')
ut('Biltstraat','verkeershinder','augustus 2026','augustus 2028','nu',AFS,'De straat is bij de Wittevrouwensingel dicht voor auto’s die de stad uit willen, vanwege een verbouwing. Fietsers kunnen erdoor.','Biltstraat x Wittevrouwensingel')
ut('Perronlaan','verkeershinder','oktober 2026','december 2029','nu',AFS,'Dicht voor al het verkeer tijdens de bouw van ruim 550 appartementen.','Perronlaan')
ut('Werven Oudegracht en Nieuwegracht','verkeershinder','2023','2050','nu',OND,'Herstel van walmuren, kelders en 25 bruggen. Elk jaar is een ander stuk aan de beurt.','Oudegracht','Nieuwegracht')
ut('Loobrug',WV+'vleuten-de-meern/vervangen-loobrug','begin 2027 (al dicht sinds 18 april 2025)','begin 2028','2027',OND,'De brug in de Europaweg verzakt en wordt vervangen. Auto’s en boten kunnen er niet langs, de brug voor fietsers en voetgangers is open.',(5.0197,52.0859))
ut('Europalaan-Zuid',WV+'zuidwest/europalaan-zuid-busbaan-uitbreiden','11 januari 2027','begin augustus 2027','2027',AAN,'Langere busbaan en betere haltes tussen het Europaplein en de Jutfasebrug.','Europalaan|Europaplein|5.105;52.053')
ut('Fietsstraat Alexander Numankade','wonen-en-leven/verkeer/fiets/fietsroutes/doorfietsroute-utrecht-amersfoort','zomer 2027','voorjaar 2028','2027',AAN,'De Alexander Numankade en de Jan van Galenstraat worden een fietsstraat, als deel van de doorfietsroute naar Amersfoort. In een deel komt ook een nieuw riool.','Alexander Numankade','Jan van Galenstraat',t='fiets')
ut('Doorfietsroute Utrecht – Hilversum','wonen-en-leven/verkeer/fiets/fietsroutes/doorfietsroute-utrecht-hilversum','2028','nog niet bekend','2028',AAN,'Betere fietsroute vanaf het Eykmanplein via de Eykmanlaan en de Bastionweg.','Eykmanlaan','Bastionweg',t='fiets')
ut('Doorfietsroute Utrecht – Amsterdam (F2)',WV+'noordwest/fietsroute-utrecht-amsterdam','vanaf 2028','nog niet bekend','2028',AAN,'Fietsroute langs het spoor, over het Amsterdam-Rijnkanaal en door Lage Weide, met een nieuwe tunnel onder het spoor. In 2027 zijn er kleine verbeteringen op de Demkabrug.','2e Daalsedijk',t='fiets')
ut('Fietspad Parkzone Den Hommel','wonen-en-leven/parken-en-groen/parken-en-plantsoenen/parkzone-amsterdam-rijnkanaal/parkzone-den-hommel','voorjaar 2028','nog niet bekend','2028',AAN,'Nieuw fiets- en voetpad langs het Amsterdam-Rijnkanaal, tussen de Johan Wagenaarkade en de Rooseveltlaan.',(5.0815,52.0838),t='fiets')
ut('Gageldijk',WV+'overvecht/gageldijk-opnieuw-inrichten','januari 2027','nog niet bekend','2027',AAN,'De weg wordt een fietsstraat met een maximumsnelheid van 30 kilometer per uur. Het werk gebeurt in zes hoofdfases.','Gageldijk')
ut('Stadsbaantunnel',WV+'leidsche-rijn/stadsbaantunnel','7 maart 2027','28 maart 2027','2027',OND,'De tunnel is drie weken dicht voor nieuwe verlichting en camera’s. Ook op 16 juni, 15 september en 15 december 2027 is hij dicht van 10.00 tot 22.00 uur.','Stadsbaantunnel')
ut('Amsterdamsestraatweg-Noord',WV+'noordwest/amsterdamsestraatweg-noord-verbeteren','begin 2027','nog niet bekend','2027',OND,'Nieuw asfalt op rijbaan en fietspaden tussen de Marnixlaan en de grens met Maarssen, met meer groen en ruimte voor fietsers.','Amsterdamsestraatweg|Marnixlaan|Sophialaan')
ut('Croeselaan',WV+'zuidwest/croeselaan-verbeteren','voorjaar 2027','nog niet bekend','2027',OND,'Nieuw asfalt, meer groen en nieuwe oversteken voor fietsers en voetgangers.','Croeselaan')
ut('Cambridgelaan',WV+'oost/cambridgelaan-opnieuw-inrichten','zomer 2027','nog niet bekend','2027',AAN,'De straat op het Utrecht Science Park wordt een fietsstraat zonder doorgaand autoverkeer.','Cambridgelaan')
ut('Koningsweg',WV+'oost/koningsweg-opnieuw-inrichten','2027','nog niet bekend','2027',AAN,'Nieuw riool en een fietsstraat tussen de Oosterspoorbaan en de Laan van Maarschalkerweerd. De lijn toont de hele straat.','Koningsweg')
ut('Weerdsingel Oostzijde',WV+'noordoost/weerdsingel-oostzijde-fiets-en-wandelvriendelijk-maken','2027','nog niet bekend','2027',AAN,'Groene fietsroute waar de auto te gast is, met een breder wandelpad langs het water.','Weerdsingel O.Z.')
ut('Donaudreef',WV+'overvecht/donaudreef-verkeersveiliger-maken','2027','nog niet bekend','2027',AAN,'De straat wordt een woonstraat met een maximumsnelheid van 30 kilometer per uur en meer groen.','Donaudreef')
ut('Amazonekwartier',WV+'overvecht/amazonekwartier-opnieuw-inrichten','2027 of 2028','nog niet bekend','2027',OND,'Nieuw riool en een nieuwe inrichting van de straten rond het zuidelijke deel van de Amazonedreef.','Amazonedreef')
ut('Welgelegen en Den Hommel',WV+'west/welgelegen-en-den-hommel-opnieuw-inrichten','2027','2029','2027',OND,'Vervanging van riool en asfalt, met veiligere en groenere straten.',(5.0898,52.0828))
ut('Janskerkhof',WV+'binnenstad/janskerkhof-riool-vervangen-en-nieuwe-inrichting','eind 2027 of begin 2028','nog niet bekend','2027',OND,'Nieuw riool en een nieuwe indeling van het plein.','Janskerkhof')

# Wegwerkradar

Statische website met een interactieve kaart (MapLibre GL JS 5.24.0) van grote weg- en ov-projecten in Nederland en lokale werkzaamheden in ruim 90 gemeenten. Schrijf teksten op de site in het Nederlands.

## Bouwen en bekijken
```
pip install -r requirements.txt
python3 bouw.py                              # maakt site/index.html
python3 wegwerk.py                           # haalt wegwerk op bij NDW (paar seconden)
python3 spoorwerk.py                         # haalt werk aan het spoor op (niet vaker dan eens per paar minuten)
python3 rss.py                               # maakt de RSS-feeds in site/rss
python3 plaatjes.py                          # maakt de deelplaatjes en iconen (half minuut)
python3 paginas.py                           # maakt een pagina per project, gemeente en weg
python3 controle.py --links                  # welke projecten en bronlinks zijn verouderd?
python3 start.py                             # open http://localhost:8000, ververst het wegwerk elk uur
```
Open `site/index.html` niet rechtstreeks: de kaartbestanden laden alleen via een webserver. Pas `site/index.html` nooit met de hand aan, want `bouw.py` overschrijft hem.

## Publiceren
- GitHub Pages, via `.github/workflows/publiceren.yml`. Elke push naar `main` bouwt de site en zet hem online. Drie keer per uur staat dezelfde stap gepland voor vers wegwerk, want GitHub voert geplande rondes soms te laat of niet uit. Controleer met `gh run list -e schedule`.
- Werkwijze: wijzig, bouw, bekijk op localhost, en push naar `main` pas als de gebruiker zegt dat het online mag.
- `site/index.html`, `site/kaart/wegwerk.json`, `site/kaart/spoorwerk.json`, `site/kaart/projecten.json`, `site/kaart/grens/` en `site/rss/` staan niet in git, want GitHub maakt ze zelf.
- De code is openbaar. Zet er geen e-mailadressen, wachtwoorden of andere privégegevens in, en gebruik het noreply-adres van GitHub voor commits.
- GitHub stopt het geplande ophalen na 60 dagen zonder wijzigingen. Zet het dan weer aan onder Actions.

## Bestanden
- `projecten.py`: landelijke projecten. `a(...)` is een wegproject, `o(...)` een ov-project, `pz(...)` een gepauzeerd wegproject. Punten zijn (lengtegraad, breedtegraad). `'straight'` voor de punten betekent: teken een schets, volg geen weg of spoor.
  `rw`, `pv` en `sp` zijn korte vormen voor Rijkswaterstaat, provincies en ProRail.
- `lokaal.py`: projecten van Rotterdam (`rd`), Den Haag (`dh`) en Utrecht (`ut`). Bovenaan staat hoe je een plek opschrijft. Draai `python3 kaartdata/straten.py` als je een nieuwe straat gebruikt.
- `gemeenten.py`: projecten van de andere gemeenten. `gm(gemeente, provincie)` begint een gemeente, `g(...)` zet er een project in met de hele bronlink. `'Straat@Plaats'` is een straat in een ander dorp, `'~Buurt'` het midden van een buurt. Draai `python3 kaartdata/straten.py` na een nieuwe straat.
- `bouw.py`: legt projecten op wegen en spoor, bepaalt de kleurgroep, bevat de 24 Amsterdamse projecten (`am(...)`) en de lijst `STEDEN`, en schrijft de pagina. `ver van spoor` in de uitvoer betekent: controleer die plek.
- `geo/straten.json`: ligging van de straten uit `lokaal.py` en `gemeenten.py`, opgehaald bij PDOK.
- `page.html`: HTML en CSS. `app.js`: kaartstijl, filters, lijst, tekens en pop-ups.
- `wegwerk.py`: haalt de planningsfeed van NDW op en schrijft `site/kaart/wegwerk.json` (nu en 30 dagen vooruit). Alleen standaard-Python. Bij een fout of te weinig meldingen blijft het oude bestand staan.
- `spoorwerk.py`: haalt nu en gepland werk aan het spoor op en schrijft `site/kaart/spoorwerk.json`. Alleen standaard-Python. Bron: open reisinformatie via OpenOV/OVapi (GTFS-realtime, zonder sleutel), dezelfde berichten als op ns.nl. Leest de vaste zin "Door werkzaamheden: tussen X en Y ..." en legt het traject op `geo/lijnen.json`. De bron geeft 429 bij te veel verzoeken; dan blijft het oude bestand staan. Gebruik nooit de sleutel uit de website van NS.
- `geo/fietsroutes.json`: ligging van doorfietsroutes, gemaakt door `kaartdata/fietsroutes.py`. Dat script gebruikt punten van de kaartjes van de provincie en een openbare fietsroutedienst van OpenStreetMap. Met namen erachter maakt het alleen die routes opnieuw. Alleen om deze data te maken: de site zelf stuurt nooit een route naar een dienst.
- `geo/stations.json`: ligging van stations, van ProRail via PDOK.
- `start.py`: webserver die `wegwerk.py`, `spoorwerk.py` en `rss.py` elk uur aanroept.
- `rss.py`: maakt een RSS-feed per gemeente (alle 342) en per A- of N-weg uit `wegwerk.json` en `projecten.json` (die `bouw.py` schrijft). Alleen standaard-Python. `SITE` bovenin is het adres van de site: pas dat aan bij een eigen domein, net als `ADRES` in `app.js`.
- `geo/fotos.json`: per project (`plaats|wegnummer|naam`) het adres van een foto op de bronpagina, met de hand uitgekozen. Hernoem je een project, pas dan ook de sleutel aan; `bouw.py` meldt een foto zonder project.
- `plaatjes.py`: deelplaatjes (open graph, 1200x630) in `site/deel` per project, gemeente en weg, plus de iconen en `app.webmanifest`. Nodig: Pillow. Lettertype Overpass staat in `geo/font` (open licentie).
- `kaartdata/logo.py`: het logo, een radar met kaartlijnen, een oranje-witte bouwstreep en een oranje stip. Schrijft `site/logo.svg`, `site/logo-rand.svg` (kop) en `site/favicon.svg` (tabblad en zoekbalk op de telefoon), en op een Mac `geo/logo-*.png` voor `plaatjes.py`. Huiskleuren: donkerblauw `#173a5e` (`--kop`), blauw `#1c5488` (`--act`) en oranje `#f07d14`. De kleuren per startjaar staan daar los van.
- `paginas.py`: `site/project/`, `site/provincie/`, `site/gemeente/`, `site/weg/`, `site/overzicht/` en `sitemap.xml`. Alleen standaard-Python. Een projectpagina stuurt door naar de kaart; LinkedIn en WhatsApp lezen er het deelplaatje. Een gemeentepagina linkt naar de buurgemeenten (`buren()`), uit `geo/gemeenten.json`. Hiërarchie: Nederland (`overzicht/`), provincie, gemeente, met een kruimelpad linksboven (`kruimel()`), ook als BreadcrumbList voor Google.
- `geo/provincies.json`: provincie per gemeente, van PDOK, gemaakt door `kaartdata/provincies.py`. Vernieuw na een herindeling.
- `controle.py`: toont projecten die volgens hun planning al bezig of klaar zijn, en bronlinks die niet meer bestaan. Past niets aan: controleer de bron en wijzig het project zelf.
- `geo/gemeenten.json`: gemeentegrenzen van CBS/Kadaster via PDOK, gemaakt door `kaartdata/gemeentegrenzen.py`. Vernieuw ze na een herindeling.
- `site/kaart/routenet.json`: wegennet voor de routeplanner (snelweg t/m tertiaire wegen, met rijrichting) en de plaatsnamen, gemaakt uit de tegels door `kaartdata/routenet.py`. Laadt pas als iemand de routeplanner gebruikt.
- `site/kaart/spoornet.json`: spoornet voor een route met de trein, zelfde vorm als `routenet.json`, gemaakt uit `geo/lijnen.json` door `kaartdata/spoornet.py`. Dat script dicht gaten in het spoor en meldt stations of omwegen die niet kloppen. Het haalt ook stations zonder gewone treinen uit `geo/stations.json`.
- `site/kaart/*.bin`: OpenStreetMap-tegels tot en met zoom 13. `n0` = zoom 0-8, `m-x-y` = zoom 9-11, `d-x-y` = zoom 12-13. `n0` bevat de lijst van alle pakketten.
- `site/kaart/amsterdam.json` en `gebouwen.json`: straten, grachten en gebouwen, vanaf zoom 13.
- `site/kaart/water.json` en `snelwegen.json`: grovere reservekaart voor als de `.bin`-bestanden niet laden.
- `kaartdata/`: scripts waarmee de kaartdata is gemaakt. Alleen nodig om de ondergrond te vernieuwen. Draai ze vanuit de hoofdmap.

## Afspraken met de gebruiker
- Drie soorten werk, met deze namen: Grote projecten (gekleurd naar startjaar), Lokaal wegwerk (paars, NDW) en Werk aan het spoor (paars, rond teken met trein). Alles samen is Wegwerkradar, dus noem niet een van de drie gewoon Wegwerk als kop.
- Spoorwerk staat op elke zoomstand op de kaart, standaard alles wat gepland is. Gevuld = geen treinen of bussen, open = andere hinder. Zelfde traject en hinder op meer dagen is een teken. Gaat het alleen om internationale treinen, dan een teken zonder lijn, want het werk ligt vaak ergens anders. Storingen staan er niet bij. Een open pop-up staat in de url als `#spoorwerk=kenmerk`.
- De ondergrond is bewust licht en rustig, met snelwegen, N-wegen en spoor als sterkste lijnen (`c` in `style()`).
- Elk van de drie soorten werk heeft een schakelaar aan of uit (`AAN` in `app.js`). Weg, Ov en Fiets zijn drie losse aan- en uitknoppen, in het paneel (`#typ`) en in de legenda op de kaart (`#key`); `TY` in `app.js` onthoudt wat aan staat. Fiets staat standaard uit. Weg neemt ook het lokale wegwerk mee en Ov ook het werk aan het spoor (`BIJ`, `aanT()` en `zetS()`), anders blijven er paarse tekens staan en dat is verwarrend. De ondergrond gaat mee (`infra()`): zonder Weg geen snelwegen en N-wegen, zonder Ov geen spoor. Hoofdstraten blijven vanaf zoom 13 zichtbaar als gewone straat. De schakelaar per blok zet één soort uit. De knop staat aan zolang er van die soort nog iets te zien is. Opent iemand iets uit een soort die uit staat, dan gaat die vanzelf weer aan. De keuze wordt niet bewaard.
- De drie filterblokken zijn in te klappen (`KLAP` in `app.js`). Bij Route staan ze standaard dicht, en na Bekijk route schuift het paneel op een computer door naar de lijst. Op een telefoon klapt het paneel dan dicht, zodat de kaart in beeld is.
- Kleur = jaar waarin het werk start: groen al bezig, geel t/m 2030, oranje 2031 t/m 2034, rood 2035 of later, grijs onbekend, wit gepauzeerd. Rood is nu leeg.
- Lokale projecten zijn pas zichtbaar na inzoomen op de stad (`LZ` in `app.js`, `STEDEN` in `bouw.py`), of als ze binnen de afstand van In de buurt vallen.
- Op een computer zweeft het paneel (`#side`) over de kaart, met ruimte eromheen. De kaart loopt eronder door: `rand()` in `app.js` geeft de bedekte breedte en `setPadding` zorgt dat het midden en inzoomen kloppen. Reken daar altijd mee bij pop-ups, de deelafbeelding en nieuwe knoppen op de kaart (`--L` in `page.html`).
- Op de telefoon vult de kaart het hele scherm, met onderin een balk: Opties (met pijltje) en Lijst. Die klappen `#side` van onderen uit (`blad()` in `app.js`, klasse `uit`). Kiest iemand een plaats, route of project, dan klapt het vanzelf dicht. Verder staan op de kaart alleen de zoekbalk (met het logo en de naam Wegwerkradar in de tekst) en twee kleine links: Buy me a coffee en de naamsvermelding. Geen titel, geen plus en min, geen legenda: de gebruiker wil het daar zo rustig mogelijk. Licht of donker, Deel kaart, Speel af per jaar en Export CSV (`#rb`) staan er in het paneel.
- Op de telefoon begint de kaart ingezoomd op de laatst gekozen plaats (`localStorage`, `gebied`), of op Utrecht (`GEB` en `begin()` in `app.js`), want heel Nederland is daar te druk. Bewaar alleen een gekozen plaats, nooit de locatie van de bezoeker. Een computer begint met heel Nederland.
- Het paneel is bewust compact: drie tabbladen (In de buurt, Route, Updates), daaronder projecten, wegwerk en de lijst.
- Er zijn geen knoppen per gemeente meer: je typt een plaats. Alle invoervelden geven suggesties vanaf de eerste letter (`sug()` en `sugN()` in `app.js`), grote plaatsen eerst. Het gebied per gemeente volgt uit de projecten zelf; alleen de vier grote steden hebben een vast gebied (`VAST`).
- De lijst volgt de kaart (`lijst()` in `app.js`): alleen projecten in beeld, en ingezoomd ook het wegwerk. Bij meer dan `KORT` projecten staat er een samenvatting met de vijf die als eerste starten, en een knop Toon alle. Klikt iemand een project aan in de lijst, dan blijft de lijst staan (`vast`) tot diegene de kaart zelf beweegt of een filter wijzigt. In de buurt, Route en zoeken tonen hun eigen volledige lijst.
- Foto's in pop-ups: alleen een echt beeld van het project zelf, van de bronpagina die er al bij staat. Geen logo's, kaartjes, algemene plaatjes of persfoto's. Kopieer ze niet naar dit project: ze zijn van de bron en laden rechtstreeks van die site (`foto1()` in `app.js`). Foto klein houden, zodat planning en beschrijving zichtbaar blijven.
- Rechtsboven (`#rb`): Buy me a coffee, licht of donker (keuze staat in `localStorage` onder `thema`), Deel kaart en Export CSV. Het script van Buy Me a Coffee staat onderaan `page.html`, na de kaart, en een regel eronder zet de knop in `#rb`. Op smalle schermen is alleen het kopje te zien, op de telefoon is het een gewone link (`#kof`) en laadt het script niet.
- Export CSV is alleen op aanvraag: de knop toont een melding met de huidige weergave en maakt bewust geen bestand. `AANVRAAG` in `app.js` is het contactadres; leeg betekent dat aanvragen nog niet kan. Een echte betaalmuur vraagt een server, want alles in deze site is openbaar.
- De zoekbalk staat linksboven op de kaart en toont plaatsen en projecten. Hij filtert ook de kaart en de lijst.
- Afspelen per jaar (`jaar`, `J0` en `J1` in `app.js`) gebruikt `j=[begin,eind]` uit `bouw.py`. Eind 0 betekent onbekend: het teken wordt dan na het startjaar vaag. Projecten zonder startjaar en gepauzeerde projecten doen niet mee. Lokale projecten zijn stippen zolang je niet bent ingezoomd.
- Deel kaart (`foto()` in `app.js`) maakt in de browser een png van het beeld, met legenda, watermerk (`NAAM`, `ADRES`), datum en naamsvermelding. De tekens zijn HTML en worden door `teken()` nagetekend: pas die aan als de stijl van `.mk` verandert. De eigen locatie en cirkel van de bezoeker staan er bewust niet op. Het deelvenster toont de huidige url. De knoppen voor LinkedIn, X, e-mail en WhatsApp zijn gewone links met die url (geen `window.open` na wachten: dat blokkeren browsers). Op een computer wordt de afbeelding daarbij gekopieerd, want die diensten nemen geen afbeelding aan via een link; telefoons hebben een aparte knop voor het deelmenu.
- Een open pop-up staat in de url: `project/naam/` (uit wegnummer, naam en gemeente, zie `slug` in `app.js`) of `#wegwerk=lengtegraad,breedtegraad`. `#project=naam` blijft ook werken, en `#kaart=west,zuid,oost,noord` opent een gebied. `#gemeente=naam` (de knop op een gemeentepagina) toont de gemeentegrens, met alles erbuiten donkerder (`zetG()`); `bouw.py` schrijft daarvoor `site/kaart/grens/`, één bestand per gemeente. De knop met de gemeentenaam onder de zoekbalk haalt de grens weg. Omdat het adres verandert, laadt `app.js` bestanden altijd via `BASIS`, nooit met een los relatief pad.
- Klopt er iets niet: de link in de pop-up opent een ingevuld bericht op GitHub (openbaar). Met een adres in `MELD` in `app.js` wordt het een e-mail.
- Hernoem je een project, dan werkt een oude link niet meer. Zet de locatie van de bezoeker nooit in de url.
- In de buurt rekent alles uit in de browser. Stuur de locatie van de bezoeker nergens heen. Locatie werkt alleen op `localhost` en via https.
- Werk op je route (`route()` in `app.js`) rekent alles uit in de browser. Gebruik geen externe routedienst en zet de route niet in de url of op de deelafbeelding. `langs()` bepaalt wat meetelt: een lijn moet een stuk meelopen met de route, bij Rijkswaterstaat ook in dezelfde rijrichting. Gemeentelijk werk telt niet mee op een stuk snelweg.
- Bovenaan Route kies je Over de weg of Met de trein (`wijze` in `app.js`). Met de trein telt werk aan het spoor en grote ov-projecten mee, over de weg wegwerk en wegprojecten. Een traject telt bij de trein pas mee als je er een flink deel van rijdt. De route volgt de kortste weg over het spoor, niet de dienstregeling: zeg dat er altijd bij. Bus, tram en metro doen niet mee.
- Een punt kiezen op de kaart klikt vast op de dichtstbijzijnde weg of spoorlijn (`vang()`), ook midden op een lijn. Ver uitgezoomd tellen alleen grotere wegen mee. Stations staan in de suggesties; Rotterdam wordt met de trein Rotterdam Centraal.
- Updates: een gekozen gemeente vult het veld vanzelf in (`volgK()`) en geeft een knop Krijg updates over die gemeente. De e-mailknop is een link naar Feedrabbit met de feed al ingevuld; de bezoeker maakt daar zelf een account. De site verwerkt zelf geen e-mailadressen.
- RSS: adressen van feeds en kenmerken (`guid`) mogen niet veranderen, anders krijgen volgers alles dubbel of niets meer. `slug()` in `rss.py` moet gelijk blijven aan `slug()` in `app.js`.
- Wegwerk van NDW is paars: gevuld = weg dicht, open = andere hinder. Zichtbaar vanaf zoom `WZ` in `app.js`, bij zoeken en in In de buurt.
- Neem uit NDW-meldingen geen vrije tekst over: daar staan soms namen, telefoonnummers en huisadressen in. Alleen de straat, vaste categorieën, datums en de wegbeheerder.
- Weglijnen zijn effen. Ov-lijnen zijn een spoorlijn: streepjes in de kleur van het tijdvak op een lichte tint (`PT` in `app.js`). Schetsen hebben geen donkere rand.
- Elk teken heeft linksboven een weg- of treinicoontje. Iconen staan als `<symbol id="i-...">` bovenaan de body in `page.html`; gebruik `ic('naam')` in `app.js`.
- Fiets is een derde categorie naast weg en ov (`t='fiets'`, landelijk via `f(...)` in `projecten.py`, bij gemeenten met `t='fiets'` achteraan): teken in de vorm van een blad, fietsicoon en een stippellijn. Fietsprojecten tellen niet mee in de routeplanner.
- Vierkant = weg, rond = ov, blad = fiets. Elk project heeft een bronlink. Verzin geen startjaren.

## Bekende beperkingen
- Stand: 29 december 2026. Alleen het wegwerk ververst zichzelf, en alleen zolang `start.py` draait. Online doet GitHub dat een paar keer per dag; de gebruiker vindt dat genoeg. Dat moet op de server, want NDW staat ophalen vanuit de browser niet toe (geen CORS).
- Het kabinet verwerkt de keuzes van oktober 2026 in de Voorjaarsnota van 2027. Controleer de startjaren daarna opnieuw.
- Provinciale projecten zijn onvolledig, vooral in Zeeland, Drenthe, Friesland, Flevoland en Utrecht. De lokale projecten zijn een selectie: niet elke gemeente zet haar werk online en een deel van de sites weigert automatisch ophalen.
- Een gemeente toevoegen: zet haar in `gemeenten.py`. De suggesties en lijstkop volgen vanzelf. Gebouwen en grachten zijn er alleen voor Amsterdam.
- Tegenstrijdige bronnen: Van Brienenoordbrug (hier 2028, elders 2029), Paul Krugerlaan en Uilebomen in Den Haag.
- Spoorwerk zit niet in de RSS-feeds en niet op de pagina's per gemeente. Werk aan tram en metro ontbreekt.
- NDW bevat geen werk aan het spoor. Grote projecten kunnen ook als wegwerk verschijnen. Bij Rijkswaterstaat leidt `wegwerk.py` het wegnummer af uit de ligging; lukt dat niet, dan staat er alleen Rijksweg. Uitleg van het formaat: https://docs.ndw.nu
- Het startjaar van de Merwedelijn is afgeleid, niet letterlijk uit een bron.

- Fietsprojecten (stand december 2026) zijn een selectie. Limburg, Zeeland, Friesland, Groningen en Flevoland hebben er weinig. Overlap met een wegproject mag, want Fiets is een eigen categorie die standaard uit staat. Kampen weigert automatisch ophalen: die planning komt uit een zoekresultaat van de gemeentepagina. Weggelaten omdat de bron of planning ontbreekt: Lochem (Albert Hahnweg), Oirschot (F58, Groene Corridor), Leudalweg, IJsseldijk Zwolle. De rotondes in de N210 staan er bewust niet op: dat werk was in 2025 klaar.
- `gemeenten.py` is gemaakt uit websites van gemeenten en verkeersbesluiten (https://zoek.officielebekendmakingen.nl), stand december 2026. Loop de datums af en toe na.

## Bronnen van de kaartdata
- Straten van alle gemeenten buiten Amsterdam: PDOK Locatieserver (Kadaster).
- Tegels: https://github.com/Pischleuder1/drivechronik-maps, release `nl-map-2026-12-v1` (OpenMapTiles). Zet het bestand neer als `geo/dl/nl.pmtiles` en draai `kaartdata/pack.py` en `kaartdata/lijnen.py` (extra nodig: `pmtiles`, `mapbox-vector-tile`).
- Amsterdam: https://github.com/boraturanli/Bike-Amsterdam (`docs/data`).
- `kaartdata/geo.py` gebruikt ook snelwegen uit https://github.com/TR02345/snelwegplanner1, water uit npm `@geo-maps/earth-waterbodies-10m`, Natural Earth en https://github.com/cartomap/nl. Die ruwe bestanden zitten niet in dit project.
- Laat de naamsvermelding van OpenStreetMap (ODbL) en OpenMapTiles op de kaart staan.

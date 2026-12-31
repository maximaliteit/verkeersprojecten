// Adres van de site zonder project erachter: de adresbalk verandert als er een project open staat
const BASIS=location.origin+location.pathname.replace(/index\.html$/,'');
const $=s=>document.querySelector(s),esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const B=[['nu','Al bezig','nu'],['geel','2027 t/m 2030','’27'],['oranje','2031 t/m 2034','’31'],['rood','2035 of later','’35'],['?','Nog niet bekend','?'],['x','Gepauzeerd','II']];
const cls=b=>b==='?'?'q':b,small=()=>innerWidth<821;
const on=new Set(B.map(b=>b[0]));let cur=null,map=null;
// lok = steden die nu in beeld zijn. hier = gekozen plek voor In de buurt.
let lok=new Set(),hier=null;
// Wegwerk van NDW: WW = alle meldingen, WV = na filters, WZ = zoom vanaf waar het op de kaart staat
let WW=null,WV=[],wt=0,wmax=30,wsl='';const WZ=9.5;
// Werk aan het spoor: SP = alle meldingen, SV = na filters, st = tijd van ophalen, salles = lijst uitgeklapt
let SP=null,SV=[],st=0,salles=false,ssl='',sfout=false;const SK=5;
// Welke soorten werk aan staan: grote projecten, lokaal wegwerk en werk aan het spoor
const AAN={pr:true,wg:true,sp:true};
// Welke grote projecten: weg, ov en fiets. Fiets staat standaard uit. De knoppen staan in het paneel en in de legenda op de kaart.
const TY=new Set(['weg','ov']);
// jaar = jaar dat nu wordt afgespeeld, 0 = uit
let jaar=0;const J0=2026,J1=2035,loopt=d=>d.j&&d.j[0]<=jaar&&(!d.j[1]||d.j[1]>=jaar),vaag=d=>!!jaar&&!d.j[1]&&d.j[0]<jaar;
const LZ=small()?9.9:10.4,STAD=Object.keys(STEDEN);
const sym=d=>d.b==='nu'?'nu':d.b==='?'?'?':d.b==='x'?'II':d.y[0]==='>'?d.y.slice(3)+'+':'’'+d.y.slice(2);
const ic=n=>`<svg class="ic" aria-hidden="true"><use href="#i-${n}"/></svg>`,TI={weg:'weg',ov:'trein',fiets:'fiets'},tic=t=>ic(TI[t]);
const mk=(d,s)=>`<span class="mk ${d.t} b-${cls(d.b)}${d.a?' lok':''}" aria-hidden="true">${s?'':`<i class="bd">${tic(d.t)}</i>`}${s||sym(d)}</span>`;
const title=d=>(d.r?`<span class="sh">${d.r}</span>`:'')+esc(d.n);
DATA.forEach((d,i)=>{d.i=i;d.o=B.findIndex(b=>b[0]===d.b)});
$('#leg').innerHTML=B.map(b=>`<button type="button" data-b="${b[0]}" aria-pressed="true">${mk({t:'weg',b:b[0]},b[2])}<span>${b[1].replace('Nog niet b','B').replace('Bekend','Onbekend')}</span><b></b></button>`).join('');
[...new Set(DATA.flatMap(d=>d.p.split(', ')))].sort().forEach(p=>$('#prov').add(new Option(p,p)));
const KIND={Aanleg:'Aanleg en uitbreiding',Onderhoud:'Onderhoud en vervanging',Afsluiting:'Tijdelijke afsluiting'};
const dt=(i,t)=>`<dt>${ic(i)}${t}</dt>`;
// Op de telefoon dekt de pop-up de knop Deel kaart af, daarom staat er een in de pop-up zelf
const pdeel=()=>`<button type="button" id="pdeel">${ic('deel')}Deel</button>`;
// Fout doorgeven: opent een ingevuld bericht op GitHub. Met een mailadres in MELD wordt het een e-mail (dat adres is dan openbaar).
const MELD='',REPO='https://github.com/maximaliteit/verkeersprojecten';
const meld=d=>{const n=(d.r?d.r+' ':'')+d.n+(d.a?' ('+d.a+')':''),t=encodeURIComponent('Klopt niet: '+n),b=encodeURIComponent(`Project: ${n}\nStart op de kaart: ${d.s}\nBron: ${d.src[1]}\n\nWat klopt er niet?\n`);return MELD?`mailto:${MELD}?subject=${t}&body=${b}`:`${REPO}/issues/new?title=${t}&body=${b}`};
// Foto van de bronpagina, rechtstreeks van die site geladen. Lukt dat niet, dan verdwijnt hij.
const foto1=d=>d.f?`<a class="ft" href="${esc(d.src[1])}" target="_blank" rel="noopener"><img src="${esc(d.f)}" alt="Beeld van ${esc(d.n)} op de bronpagina" width="112" height="84" decoding="async" referrerpolicy="no-referrer" onerror="const p=this.closest('.pop');p.querySelector('.fb').remove();this.parentNode.remove()"></a>`:'';
const popHtml=d=>`<div class="pop k-${cls(d.b)}"><p class="kick">${tic(d.t)}${{weg:'Wegproject',ov:'Ov-project',fiets:'Fietsproject'}[d.t]} <b class="b-${cls(d.b)}">${B[d.o][1]}</b></p><h2>${title(d)}</h2><dl>${dt('kal','Start')}<dd>${esc(d.s)}</dd>${d.e?`${dt('vlag','Klaar')}<dd>${esc(d.e)}</dd>`:''}${dt('werk','Werk')}<dd>${KIND[d.k]}</dd>${dt('pin',d.a?'Plaats':'Provincie')}<dd>${esc(d.a||d.p)}</dd>${hier?`${dt('route',hier.rt?'Op je route':'Afstand')}<dd>${ver(d.km)}</dd>`:''}</dl><div class="tk">${foto1(d)}<p>${esc(d.x)}</p></div><p><a href="${esc(d.src[1])}" target="_blank" rel="noopener">${esc(d.src[0])}</a>${d.f?' <span class="fb">(bron en foto)</span>':''}</p><div class="pk">${pdeel()}<a class="fout" href="${esc(meld(d))}" target="_blank" rel="noopener">Klopt er iets niet?</a></div></div>`;

/* ---------- kaartstijl ---------- */
const mq=matchMedia('(prefers-color-scheme: dark)'),dark=()=>{const t=document.documentElement.dataset.theme;return t?t==='dark':mq.matches};
const fc=f=>({type:'FeatureCollection',features:f}),E=fc([]);
const src={water:GEO.water,grens:GEO.grens,buiten:GEO.buiten,nweg:GEO.nweg,spoor:GEO.spoor,snel:E,aland:E,aveld:E,agroen:E,awater:E,aweg:E,aspoor:E,agracht:E,aplaats:E,astation:E,apark:E,huis:E,hier:E,route:E,
 wbuiten:GEO.wbuiten,steden:fc(GEO.steden.map((c,i)=>({type:'Feature',properties:{n:c[0],p:c[3],i},geometry:{type:'Point',coordinates:[c[1],c[2]]}}))),lijn:E,lokaal:E,stip:E,lead:E,ww:E,wwl:E,sp:E,spl:E,gmask:E,gmlijn:E};
const FT=['Overpass,Segoe UI,system-ui,sans-serif'],FB=['Overpass Bold,Segoe UI Bold,system-ui,sans-serif'];
const OVB=['x','q','rood','oranje','geel','nu'];
function style(){
 const k=dark(),c=k?{land:'#182024',ab:'#12181b',water:'#0f2c3a',veld:'#1a2422',groen:'#1b2a24',huis:'#253036',road:'#56656f',case:'#0d1316',mot:'#8fb0d6',nw:'#6f889f',rail:'#c3ced5',rtus:'#182024',grens:'#5f6f79',txt:'#dfe7eb',halo:'#1d262b',wt:'#86bdd6',gt:'#8db799',edge:'#0b1114'}
  :{land:'#f9f9f7',ab:'#ecedeb',water:'#cbe1ec',veld:'#f1f5ea',groen:'#e2ecd9',huis:'#e8e6e0',road:'#ffffff',case:'#b9bfc3',mot:'#3f618a',nw:'#8199b3',rail:'#3a444c',rtus:'#ffffff',grens:'#a9a9a4',txt:'#2a3841',halo:'#ffffff',wt:'#2f6f91',gt:'#4a7340',edge:'#13232e'};
 const P=k?{nu:'#2ba266',geel:'#f2c314',oranje:'#ec7a13',rood:'#dc3a41',q:'#9aa8b1',x:'#9aa8b1'}:{nu:'#23935a',geel:'#f2c314',oranje:'#ec7a13',rood:'#c4232b',q:'#6b7b85',x:'#6b7b85'};
 // Lichte tint van elke kleur, voor onder de streepjes van ov-lijnen
 const PT=k?{nu:'#c3ecd6',geel:'#fff3bd',oranje:'#ffdcbb',rood:'#f9c9cb',q:'#e3e9ec',x:'#e3e9ec'}:{nu:'#c5ead6',geel:'#fff3b8',oranje:'#ffdcba',rood:'#f7c6c9',q:'#dde4e8',x:'#dde4e8'};
 const pc=['match',['get','b'],...Object.entries(P).flat(),'#888'],z=(...a)=>['interpolate',['exponential',1.5],['zoom'],...a];
 const L=[{id:'bg',type:'background',paint:{'background-color':c.land}}],add=(id,type,source,paint,layout,o)=>L.push({id,type,source,paint,layout:layout||{},...o});
 const rnd={'line-cap':'round','line-join':'round'},halo={'text-color':c.txt,'text-halo-color':c.halo,'text-halo-width':1.6};
 add('buiten','fill','buiten',{'fill-color':c.ab});
 if(vt){
  const vl=(id,type,sl,paint,layout,o)=>L.push({id,type,source:'nl','source-layer':sl,paint,layout:layout||{},...o}),cl=(...v)=>['match',['get','class'],v,true,false];
  vl('v-bebouwd','fill','landuse',{'fill-color':k?'#1f282d':'#f1f0ec'},{},{filter:cl('residential','suburb','quarter','neighbourhood','commercial','retail')});
  vl('v-werk','fill','landuse',{'fill-color':k?'#20272c':'#efeeec'},{},{minzoom:9,filter:cl('industrial','railway','garages')});
  vl('v-groen','fill','landcover',{'fill-color':['match',['get','class'],['wood','forest'],c.groen,'sand',k?'#262621':'#f7f2e4',['wetland'],k?'#1a2827':'#e6efe8',['grass'],k?'#1b2824':'#ebf2e3',c.veld],'fill-opacity':['interpolate',['linear'],['zoom'],7,.6,11,1]},{},{filter:cl('wood','forest','sand','wetland','grass')});
  vl('v-kunst','fill','landuse',{'fill-color':c.groen},{},{minzoom:11,filter:cl('cemetery','pitch','stadium','playground','zoo')});
  vl('v-water','fill','water',{'fill-color':c.water},{},{filter:['!=',['get','brunnel'],'tunnel']});
  vl('v-sloot','line','waterway',{'line-color':c.water,'line-width':z(10,.6,14,2.4,18,8)},rnd,{minzoom:10,filter:['!=',['get','brunnel'],'tunnel']});
  add('wbuiten','fill','wbuiten',{'fill-color':c.water});
  vl('v-prov','line','boundary',{'line-color':c.grens,'line-width':['case',['==',['get','admin_level'],2],1.6,.8],'line-dasharray':[4,3]},{},{filter:['all',['<=',['get','admin_level'],4],['!=',['get','maritime'],1]]});
  const V=[['service',13,z(13,.5,18,7)],['minor',12,z(12,.5,14,2.6,18,16)],['tertiary',10.5,z(10.5,.6,14,4,18,20)],['secondary',9,z(9,.6,14,5,18,22)],['primary',7.5,z(7.5,1,10,2,14,6,18,24)],['trunk',6.5,z(6.5,1.2,10,2.8,14,7,18,24)],['motorway',5,z(5,1.5,10,4,14,8.5,18,24)]];
  const f=n=>['all',['==',['get','class'],n],['==',['geometry-type'],'LineString']],thin=(w,q)=>['interpolate',['exponential',1.5],['zoom'],...w.slice(3).map((v,j)=>j%2?Math.max(.3,v*q):v)];
  V.forEach(([n,mz,w])=>vl('vc-'+n,'line','transportation',{'line-color':c.case,'line-width':w},rnd,{minzoom:mz,filter:f(n)}));
  vl('v-pad','line','transportation',{'line-color':k?'#3b474e':'#d8d5cb','line-width':z(13,.6,18,3),'line-dasharray':[3,1.5]},{},{minzoom:13,filter:f('path')});
  V.forEach(([n,mz,w])=>vl('vf-'+n,'line','transportation',{'line-color':n==='motorway'?c.mot:n==='trunk'||n==='primary'?c.nw:n==='secondary'?(k?'#5f7384':'#b3c1cf'):c.road,'line-width':thin(w,.76)},rnd,{minzoom:n==='motorway'||n==='trunk'||n==='primary'?mz:Math.max(mz,n==='minor'?12.6:n==='service'?13.6:11),filter:f(n)}));
  // Spoor als op een atlaskaart: een donkere lijn met lichte blokjes. Ver uitgezoomd uit een eigen, grover bestand.
  add('v-spoor0','line','spoor',{'line-color':c.rail,'line-width':z(5,.8,8,1.4),'line-opacity':.8},rnd,{maxzoom:8});
  vl('v-tram','line','transportation',{'line-color':c.rail,'line-width':z(11,.7,17,2),'line-opacity':.55},{},{minzoom:11,filter:cl('transit')});
  vl('v-spoor','line','transportation',{'line-color':c.rail,'line-width':z(8,1.4,12,3,17,6)},{},{minzoom:8,filter:cl('rail')});
  vl('v-spoorw','line','transportation',{'line-color':c.rtus,'line-width':z(9,.7,12,1.5,17,3.6),'line-dasharray':[4,4]},{},{minzoom:9,filter:cl('rail')});
 }else{
 add('water','fill','water',{'fill-color':c.water,'fill-antialias':true},{},{filter:['>=',['get','a'],['step',['zoom'],400,7,60,8,12,9,2,10,0]]});
 add('grens','line','grens',{'line-color':c.grens,'line-width':1,'line-dasharray':[4,3]});
 add('spoor','line','spoor',{'line-color':c.rail,'line-width':1.4},{},{maxzoom:12});
 add('nweg','line','nweg',{'line-color':c.nw,'line-width':z(6,.9,12,3)},rnd,{maxzoom:12});
 }
 const A0=L.length;
 add('aland','fill','aland',{'fill-color':vt?(k?'#1f282d':'#f4f3ef'):c.land},{},{minzoom:9.5});
 add('aveld','fill','aveld',{'fill-color':c.veld},{},{minzoom:11});
 add('agroen','fill','agroen',{'fill-color':c.groen},{},{minzoom:9.5});
 add('awater','fill','awater',{'fill-color':c.water},{},{minzoom:9.5,filter:['>=',['get','a'],['step',['zoom'],60,11,25,12,6,13,0]]});
 add('huis','fill','huis',{'fill-color':c.huis},{},{minzoom:13.5});
 const RW=[[0,9.5,z(10,1,14,5,18,18)],[1,9.5,z(10,1.2,14,6,18,24)],[2,10,z(10,.9,14,5,18,22)],[3,11,z(11,.8,14,4.2,18,20)],[4,12,z(12,.5,14,2.8,18,16)],[5,13,z(13,.8,18,12)],[6,13.7,z(13.7,.6,18,7)],[7,13.7,z(13.7,.6,18,5)]].reverse();
 RW.forEach(([i,mz,w])=>add('rc'+i,'line','aweg',{'line-color':c.case,'line-width':w,'line-gap-width':0,'line-opacity':i>4?.7:1},rnd,{minzoom:mz,filter:['==',['get','c'],i]}));
 RW.forEach(([i,mz,w])=>add('rf'+i,'line','aweg',{'line-color':i===0?c.mot:c.road,'line-width':['interpolate',['exponential',1.5],['zoom'],...w.slice(3).map((v,j)=>j%2?Math.max(.3,v*.78):v)]},rnd,{minzoom:mz+(i>1?.6:0),filter:['==',['get','c'],i]}));
 add('aspoor','line','aspoor',{'line-color':c.rail,'line-width':z(10,1.2,16,4)},{},{minzoom:11});
 if(vt)for(let i=A0;i<L.length;i++)L[i].minzoom=Math.max(L[i].minzoom||0,13);
 else add('snel','line','snel',{'line-color':c.mot,'line-width':z(5,.9,10,2.4,14,6,18,18)},rnd);
 add('hier','fill','hier',{'fill-color':k?'#6db8ec':'#1c5488','fill-opacity':.07});
 add('hierr','line','hier',{'line-color':k?'#6db8ec':'#1c5488','line-width':1.5,'line-dasharray':[3,2]});
 add('router','line','route',{'line-color':k?'#0f181e':'#fff','line-width':z(6,6,12,11,16,16)},rnd);add('route','line','route',{'line-color':k?'#6db8ec':'#1f78c8','line-width':z(6,3.5,12,7,16,11)},rnd);
 const vo=['case',['has','v'],.35,1],wk=k?'#d99bea':'#7a2a90';
 add('wwl','line','wwl',{'line-color':wk,'line-width':z(11,1.5,14,4,18,9),'line-opacity':['case',['get','d'],.85,.4]},rnd,{minzoom:11});
 for(const [s,w,o] of [['lijn',z(6,3,10,4.5,14,8),{}],['lokaal',z(10,3,14,7,18,16),{minzoom:LZ}]]){
  add(s+'e','line',s,{'line-color':c.edge,'line-width':['interpolate',['linear'],['zoom'],...w.slice(3).map((v,j)=>j%2?v+2:v)],'line-opacity':['case',['has','v'],.15,.55]},rnd,{...o,filter:['!',['has','g']]});
  add(s,'line',s,{'line-color':pc,'line-width':w,'line-opacity':vo},rnd,{...o,filter:['all',['!',['has','g']],['!',['has','o']],['!',['has','f']]]});
  add(s+'g','line',s,{'line-color':pc,'line-width':w,'line-opacity':vo,'line-dasharray':[1.6,1]},{'line-join':'round'},{...o,filter:['all',['has','g'],['!',['has','o']],['!',['has','f']]]});
  // Fiets als stippellijn: stippen in de volle kleur op een lichte tint
  add(s+'ft','line',s,{'line-color':['match',['get','b'],...Object.entries(PT).flat(),PT.q],'line-width':w,'line-opacity':vo},rnd,{...o,filter:['has','f']});
  add(s+'f','line',s,{'line-color':pc,'line-width':w.map((v,j)=>j>3&&j%2===0?v*.75:v),'line-opacity':vo,'line-dasharray':[0,1.7]},rnd,{...o,filter:['has','f']});
  // Ov als spoorlijn: lichte tint met streepjes in de volle kleur. Een schets heeft geen donkere rand.
  // Per tijdvak een eigen paar lagen: liggen er twee op hetzelfde spoor, dan ligt het project dat het eerst start bovenop.
  for(const b of OVB){const f=['all',['has','o'],['==',['get','b'],b]];
   add(s+'t-'+b,'line',s,{'line-color':PT[b],'line-width':w,'line-opacity':vo},rnd,{...o,filter:f});
   add(s+'o-'+b,'line',s,{'line-color':k&&(b==='q'||b==='x')?'#66757f':P[b],'line-width':w,'line-opacity':vo,'line-dasharray':[2,1.5]},{'line-join':'round'},{...o,filter:f})}}
 add('ww','circle','ww',{'circle-radius':z(8,2.2,10,3.4,13,5.5,17,8),'circle-color':['case',['get','d'],wk,c.halo],'circle-stroke-color':['case',['get','d'],c.halo,wk],'circle-stroke-width':['interpolate',['linear'],['zoom'],8,.8,13,2]},{'circle-sort-key':['case',['get','d'],1,0]},{minzoom:hier?0:WZ});
 // Werk aan het spoor: paarse spoorlijn en een rond teken met een trein, ook als je ver bent uitgezoomd
 add('spl','line','spl',{'line-color':k?'#f0dcf6':'#ecd5f3','line-width':z(6,3,10,5,14,9)},rnd);
 add('splo','line','spl',{'line-color':wk,'line-width':z(6,3,10,5,14,9),'line-opacity':['case',['get','d'],1,.6],'line-dasharray':[2,1.5]},{'line-join':'round'});
 add('sp','symbol','sp',{},{'icon-image':['concat','sp-',['case',['get','d'],'v','o'],k?'d':'l'],'icon-size':z(5,.42,8,.62,11,.85,15,1),'icon-allow-overlap':true,'icon-ignore-placement':true,'symbol-sort-key':['case',['get','d'],1,0]});
 // Tijdens het afspelen: lokale projecten als stip zolang je niet bent ingezoomd
 add('stip','circle','stip',{'circle-radius':z(5,3,8,5,11,7),'circle-color':pc,'circle-opacity':['case',['has','v'],.4,1],'circle-stroke-color':c.edge,'circle-stroke-width':.8,'circle-stroke-opacity':['case',['has','v'],.3,.7]});
 add('kies','line','lijn',{'line-color':c.edge,'line-width':3,'line-gap-width':9},rnd,{filter:['==',['get','i'],-1]});
 add('lead','line','lead',{'line-color':c.txt,'line-width':1,'line-opacity':.6});
 add('leadp','circle','lead',{'circle-radius':2.5,'circle-color':c.txt},{},{filter:['==',['geometry-type'],'Point']});
 // Gekozen gemeente: alles erbuiten donkerder, met de grens als duidelijke lijn. Ligt over wegen en werk, onder de namen.
 add('gmask','fill','gmask',{'fill-color':k?'#000000':'#1c2b36','fill-opacity':k?.5:.36,'fill-antialias':false});
 add('gmlijnr','line','gmlijn',{'line-color':c.halo,'line-width':z(7,4,12,7),'line-opacity':.9},rnd);
 add('gmlijn','line','gmlijn',{'line-color':k?'#6db8ec':'#173a5e','line-width':z(7,2,12,3.5)},rnd);
 add('t-gracht','symbol','agracht',{'text-color':c.wt,'text-halo-color':c.water,'text-halo-width':1},{'symbol-placement':'line','text-field':['get','n'],'text-font':FT,'text-size':12},{minzoom:13.5});
 add('t-weg','symbol','aweg',halo,{'symbol-placement':'line','text-field':['get','n'],'text-font':FT,'text-size':z(13,11,18,16),'symbol-spacing':320,'text-max-angle':32},{minzoom:13,filter:['all',['!=',['get','n'],''],['step',['zoom'],['<=',['get','c'],3],14.3,['<=',['get','c'],5]]]});
 if(vt){const vl=(id,sl,paint,layout,o)=>L.push({id,type:'symbol',source:'nl','source-layer':sl,paint,layout,...o});
  vl('vt-water','water_name',{'text-color':c.wt,'text-halo-color':c.water,'text-halo-width':1},{'text-field':['get','name'],'text-font':FT,'text-size':12.5,'text-max-width':7},{minzoom:8,filter:['==',['geometry-type'],'Point']});
  vl('vt-rivier','waterway',{'text-color':c.wt,'text-halo-color':c.water,'text-halo-width':1},{'symbol-placement':'line','text-field':['get','name'],'text-font':FT,'text-size':12,'symbol-spacing':400},{minzoom:9.5,filter:['match',['get','class'],['river','canal'],true,false]});
  vl('vt-straat','transportation_name',halo,{'symbol-placement':'line','text-field':['get','name'],'text-font':FT,'text-size':z(12,11,18,16),'symbol-spacing':320,'text-max-angle':32},{minzoom:12.5,filter:['match',['get','class'],['motorway','trunk','ferry','rail','transit'],false,true]});
  vl('vt-nummer','transportation_name',{...halo,'text-halo-width':2.5},{'symbol-placement':'line','text-rotation-alignment':'viewport','text-field':['case',['in',';',['get','ref']],['slice',['get','ref'],0,['index-of',';',['get','ref']]],['get','ref']],'text-font':FB,'text-size':11.5,'symbol-spacing':340,'text-padding':12},{minzoom:7.6,filter:['all',['has','ref'],['match',['get','class'],['motorway'],true,['trunk'],['>=',['zoom'],9],['primary','secondary'],['>=',['zoom'],9.8],false]]});
  vl('vt-wijk','place',{...halo,'text-opacity':.8},{'text-field':['get','name'],'text-font':FT,'text-size':12,'text-max-width':8,'symbol-sort-key':['coalesce',['get','rank'],99]},{minzoom:11.5,filter:['match',['get','class'],['suburb','quarter','neighbourhood','hamlet'],true,false]});
  vl('vt-dorp','place',halo,{'text-field':['get','name'],'text-font':FB,'text-size':12.5,'text-max-width':8,'symbol-sort-key':['coalesce',['get','rank'],99]},{minzoom:9.8,filter:['==',['get','class'],'village']});
 }else add('t-snel','symbol','snel',{...halo,'text-halo-width':2.5},{'symbol-placement':'line','text-rotation-alignment':'viewport','text-field':['get','r'],'text-font':FB,'text-size':11.5,'symbol-spacing':340,'text-padding':12},{minzoom:7.6});
 add('t-park','symbol','apark',{'text-color':c.gt,'text-halo-color':c.halo,'text-halo-width':1.2},{'text-field':['get','n'],'text-font':FT,'text-size':12,'text-max-width':7},{minzoom:13});
 add('t-station','symbol','astation',halo,{'text-field':['get','n'],'text-font':FB,'text-size':12},{minzoom:13});
 add('t-wijk','symbol','aplaats',{...halo,'text-opacity':.85},{'text-field':['get','n'],'text-font':FB,'text-size':12.5,'text-max-width':8},{minzoom:11.3,filter:['>',['get','k'],0]});
 add('t-stad','symbol','steden',halo,{'text-field':['get','n'],'text-font':FB,'text-size':['interpolate',['linear'],['zoom'],6,['case',['>',['get','p'],250000],14,11.5],11,['case',['>',['get','p'],90000],19,13.5]],'symbol-sort-key':['get','i'],'text-padding':4,'text-variable-anchor':['top','bottom','left','right'],'text-radial-offset':.7,'text-max-width':8},{filter:['>=',['get','p'],['step',['zoom'],90000,7,60000,8,25000,9,9000,10,4000]]});
 STL=Object.fromEntries(L.map(l=>[l.id,l]));
 return{version:8,sources:Object.assign(vt?{nl:{type:'vector',tiles:['nl://{z}/{x}/{y}'],minzoom:0,maxzoom:13,bounds:[2.936,50.747,7.2305,54.018]}}:{},Object.fromEntries(Object.entries(src).map(([n,data])=>[n,{type:'geojson',data,tolerance:n==='huis'||n==='aweg'?.2:.375}]))),layers:L}
}
let vt=false,STL={};const packs={};let have=new Set();
// Een pakket is een index plus gezipte kaarttegels van OpenStreetMap.
const pack=k=>packs[k]||(packs[k]=fetch(BASIS+'kaart/'+k+'.bin').then(r=>{if(!r.ok)throw Error(k);return r.arrayBuffer()}).then(b=>{const n=new DataView(b).getUint32(0,true);return{h:JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n))),b,o:4+n}}).catch(e=>{delete packs[k];throw e}));
async function tile({url}){const[z,x,y]=url.slice(5).split('/').map(Number),k=z<9?'n0':z<12?`m-${x>>z-8}-${y>>z-8}`:`d-${x>>z-10}-${y>>z-10}`;
 if(k!=='n0'&&!have.has(k))return{data:new ArrayBuffer(0)};
 const p=await pack(k),e=p.h.t[z+'/'+x+'/'+y];if(!e)return{data:new ArrayBuffer(0)};
 return{data:await new Response(new Blob([new Uint8Array(p.b,p.o+e[0],e[1])]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()}}
function put(n,d){src[n]=d;const s=map&&map.getSource(n);if(s)s.setData(d)}

/* ---------- tabbladen ---------- */
const TB=[...document.querySelectorAll('#tabs button')];
function tab(k){TB.forEach(b=>{const a=b.id==='t-'+k;b.setAttribute('aria-selected',a);b.tabIndex=a?0:-1;$('#'+b.id.slice(2)).hidden=!a});klapM=k==='rk'?'route':'kaart';klap()}
// Filterblokken zijn in te klappen. Bij Route staan ze eerst dicht, zodat de lijst met werk meteen in beeld komt.
const KLAP={kaart:{},route:{}};let klapM='kaart';
function klap(){$('#typ').hidden=klapM!=='kaart';document.querySelectorAll('.klap').forEach(b=>{const i=b.getAttribute('aria-controls'),a=AAN[b.previousElementSibling.dataset.k],o=a&&(KLAP[klapM][i]??klapM==='kaart');b.closest('.blok').classList.toggle('af',!a);b.previousElementSibling.checked=a;b.setAttribute('aria-expanded',o);$('#'+i).hidden=!o;b.closest('.blok').classList.toggle('dicht',!o)})}
document.querySelectorAll('.blok.lijn>h2').forEach(h=>h.onclick=e=>{if(e.target.closest('#all,.aan'))return;e.preventDefault();const b=h.querySelector('.klap');if(!AAN[b.previousElementSibling.dataset.k])return;KLAP[klapM][b.getAttribute('aria-controls')]=b.getAttribute('aria-expanded')!=='true';klap()});
$('#tabs').onclick=e=>{const b=e.target.closest('button');if(b)tab(b.id.slice(2))};
$('#tabs').onkeydown=e=>{const d={ArrowRight:1,ArrowLeft:-1}[e.key];if(!d)return;e.preventDefault();const b=TB[(TB.indexOf(document.activeElement)+d+TB.length)%TB.length];tab(b.id.slice(2));b.focus()};

// Weg, Ov en Fiets gaan over alles op de kaart: Weg neemt het lokale wegwerk mee, Ov het werk aan het spoor.
const BIJ={weg:'wg',ov:'sp'},aanT=t=>AAN.pr&&TY.has(t)||!!BIJ[t]&&AAN[BIJ[t]];
function zetS(t,v){if(v&&!AAN.pr){TY.clear();TY.add(t);zetA('pr',true)}if(BIJ[t])zetA(BIJ[t],v);zetT(t,v)}
function typK(){document.querySelectorAll('[data-t]').forEach(b=>b.setAttribute('aria-pressed',aanT(b.dataset.t)));infra()}
// Staat Weg of Ov uit, dan gaan ook de snelwegen en N-wegen of het spoor van de ondergrond uit.
// Hoofdstraten in een stad blijven vanaf zoom 13 staan als gewone straat, anders kun je je daar niet meer oriënteren.
const INFRA={weg:['vc-motorway','vf-motorway','vc-trunk','vf-trunk','vt-nummer','rc0','rf0','snel','nweg','t-snel'],ov:['v-spoor0','v-tram','v-spoor','v-spoorw','spoor','aspoor']};
function infra(){if(!map)return;for(const t in INFRA)for(const l of INFRA[t])if(map.getLayer(l))map.setLayoutProperty(l,'visibility',aanT(t)?'visible':'none');
 const w=aanT('weg');for(const n of['primary','secondary'])for(const v of['vc-','vf-']){const l=v+n;if(!map.getLayer(l))continue;map.setLayerZoomRange(l,w?STL[l].minzoom:13,24);if(v==='vf-')map.setPaintProperty(l,'line-color',STL[w?l:'vf-tertiary'].paint['line-color'])}}
function zetT(t,v){v?TY.add(t):TY.delete(t);typK()}
function zetA(k,v){if(AAN[k]===v)return;AAN[k]=v;if(k==='pr'&&v&&!TY.size){TY.add('weg');TY.add('ov')}klap();typK()}
document.querySelectorAll('.aan').forEach(i=>i.onchange=()=>{zetA(i.dataset.k,i.checked);wmax=30;salles=false;vast=false;close();draw();if(map)moved()});

/* ---------- lijst, filters en tekens ---------- */
let vis=[],shown=[],onder=false;
// Knop onderin: naar de lijst, of terug naar de filters als de lijst al in beeld is
const lijstK=()=>{$('#nl').firstChild.textContent=onder?'Terug naar de filters':hier&&hier.rt?`Op je route: ${vis.length+WV.length}`:AAN.pr?`Lijst: ${veel(LN,'project','projecten')}`:`Lijst: ${LS.length+LW.length} keer werk`;$('#nl').classList.toggle('op',onder)};
// Telefoon: het paneel klapt van onderen over de kaart uit. Op een computer doet dit niets.
const open_=()=>$('#side').classList.contains('uit');
function blad(a){if(!small()||open_()===a)return;const s=$('#side'),f=document.activeElement;s.classList.toggle('uit',a);$('#uit').setAttribute('aria-expanded',a);$('#uit span').textContent=a?'Kaart':'Opties';if(!a&&f&&s.contains(f)&&!f.closest('#bar'))f.blur();kijk()}
$('#uit').onclick=()=>{const a=!open_();if(a)$('#side').scrollTop=0;blad(a)};
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&small()&&open_()&&!e.defaultPrevented&&!document.querySelector('dialog[open]')){blad(false);$('#uit').focus()}});
// Op de telefoon blijft de kaart leeg: de knoppen van rechtsboven staan in het paneel, en Over deze kaart onder de lijst
{const q=matchMedia('(max-width:820px)'),ph=$('#zoek').placeholder,z=()=>{const t=q.matches;(t?$('#side'):$('#bar')).append($('#foot'));t?$('#ctl').append($('#rb')):$('#ob').after($('#rb'));$('#zoek').placeholder=t?'Zoek een plaats op Wegwerkradar':ph};z();q.addEventListener('change',z)}
const kijk=()=>{const s=$('#side'),o=(!small()||open_())&&($('#ctl').getBoundingClientRect().bottom<(small()?s.getBoundingClientRect().top+82:60)||s.scrollTop>40&&s.scrollTop+s.clientHeight>=s.scrollHeight-4);if(o!==onder){onder=o;lijstK()}};addEventListener('scroll',kijk,{capture:true,passive:true});
$('#nl').onclick=()=>{blad(true);$(onder?small()?'#ctl':'#kop':'#list').scrollIntoView({block:'start'});kijk()};
const lineF=d=>({type:'Feature',properties:{i:d.i,b:cls(d.b),...(d.g?{g:1}:{}),...(d.t==='ov'?{o:1}:{}),...(d.t==='fiets'?{f:1}:{}),...(vaag(d)?{v:1}:{})},geometry:{type:'MultiLineString',coordinates:d.l}});
// De lijst volgt de kaart: alleen wat in beeld is. Bij In de buurt, een route of een zoekwoord staat alles erin wat past.
// alles = uitgeklapt, vast = de lijst blijft even staan omdat iemand hem doorloopt.
let alles=false,vast=false,lsl='',LN=0,LW=[],LS=[];const KORT=12;
const veel=(n,a,b)=>`${n} ${n===1?a:b}`;
// Geeft een functie die zegt of een project of melding in het zichtbare deel van de kaart ligt
function zicht(){if(!map)return()=>true;const e=map.getContainer(),a=map.unproject([rand(),0]),b=map.unproject([e.clientWidth,e.clientHeight]),in_=p=>p[0]>=a.lng&&p[0]<=b.lng&&p[1]<=a.lat&&p[1]>=b.lat;return d=>in_(d.c)||!!d.l&&d.l.some(l=>l.some(in_))}
// Volgorde van starten uit de tekst van de startdatum. Zonder maand telt een project als later in dat jaar.
const MD=[['januari',1],['februari',2],['maart',3],['april',4],['mei',5],['juni',6],['juli',7],['augustus',8],['september',9],['oktober',10],['november',11],['december',12],['begin',1.5],['voorjaar',4],['half',6.5],['medio',6.5],['na de zomer',9],['zomer',7],['najaar',10],['eind',11.5]];
const wneer=d=>{const s=d.s.toLowerCase();let b=99,m=12.5;for(const[w,n]of MD){const i=s.indexOf(w);if(i>=0&&i<b){b=i;m=n}}const g=s.match(/\b(\d{1,2}) [a-z]/);return d.j[0]*12+m+(g&&b<99?g[1]/40:0)};
function lijst(nieuw){const q=$('#zoek').value.trim(),R0=+$('#straal').value,volg=map&&!hier&&!q;if(volg&&vast)return;
 const Z=volg?zicht():null,I=volg?shown.filter(Z):vis;LW=volg?(map.getZoom()>=WZ?WV.filter(Z):[]):WV;LS=volg?SV.filter(Z):SV;
 const sl=volg?[I.map(d=>d.i),alles,wmax,wt,LW.map(d=>d.j),st,salles,LS.map(d=>d.j)].join('|'):'';if(!nieuw&&sl===lsl)return;lsl=sl;LN=I.length;
 const li=d=>`<li><button type="button" data-i="${d.i}"${cur===d?' aria-current="true"':''}>${mk(d)}<span><strong>${title(d)}</strong><small>${hier?ver(d.km)+' · ':''}Start: ${esc(d.s)}</small></span></button></li>`,kop=t=>`<li class="hd">${t}</li>`,R=I.filter(d=>!d.a),LA=STAD.map(s=>[s,I.filter(d=>d.a===s)]).filter(x=>x[1].length),
  groep=()=>LA.map(([s,l])=>kop('Lokaal in '+s)+l.map(li).join('')).join('')+(LA.length&&R.length?kop('Rijk en regio'):'')+R.map(li).join(''),
  nw=(LS.length?`<button type="button" class="spring" data-spring="skop">Spoorwerk (${LS.length})</button>`:'')+(LW.length?`<button type="button" class="spring" data-spring="wkop">Wegwerk (${LW.length})</button>`:'');
 let h;
 const af=kop('Grote projecten staan uit'+nw);
 if(hier)h=(!AAN.pr?af:vis.length?kop(`${vis.length} ${vis.length===1?'groot project':'grote projecten'} ${hier.rt?'op je route':`binnen ${R0} km`}${nw}`)+vis.map(li).join(''):`<li class="none">${hier.rt?'Geen grote projecten op je route met deze filters.':`Geen grote projecten binnen ${R0} km met deze filters. Kies een grotere afstand.`}</li>`)+slijst(R0)+wlijst(R0);
 else if(!volg)h=(!AAN.pr?af:I.length?groep():'<li class="none">Geen grote projecten met deze filters. Zet Weg, Ov, Fiets of een startperiode aan, of maak het zoekveld leeg.</li>')+(q.length>2?slijst(0)+wlijst(0):'');
 else if(!AAN.pr)h=af+(LS.length?slijst(0):'')+(LW.length?wlijst(0):'')+(LS.length||LW.length?'':`<li class="none">${AAN.wg||AAN.sp?'Geen werk in beeld. Zoom in of versleep de kaart.':'Alles staat uit. Zet hierboven een soort werk aan.'}</li>`);
 else{
  h=kop(`${I.length?veel(I.length,'groot project','grote projecten'):'Geen grote projecten'} in beeld${alles&&I.length>KORT?'<button type="button" class="spring" data-alles="">Toon minder</button>':nw}`);
  if(!I.length)h+=`<li class="none">${shown.length?'Versleep de kaart of zoom uit.':'Geen grote projecten met deze filters. Zet Weg, Ov, Fiets of een startperiode aan.'}</li>`;
  else if(I.length<=KORT||alles)h+=groep();
  else{const T=B.map(b=>[b,I.filter(d=>d.b===b[0]).length]).filter(x=>x[1]),K=I.filter(d=>d.b!=='nu'&&d.b!=='x'&&d.j).sort((a,b)=>wneer(a)-wneer(b)).slice(0,5),N=K.length?K:I.slice(0,5);
   h+=`<li class="som"><span class="balk" aria-hidden="true">${T.map(([b,n])=>`<i class="b-${cls(b[0])}" style="flex:${n}"></i>`).join('')}</span><span>${[['al bezig',['nu']],['nog te starten',['geel','oranje','rood']],['start onbekend',['?']],['gepauzeerd',['x']]].map(([s,k])=>[I.filter(d=>k.includes(d.b)).length,s]).filter(x=>x[0]).map(x=>x.join(' ')).join(', ')}</span></li>`+`<li class="tus">${K.length?'Starten als eerste':'Een greep uit het werk'}</li>`+N.map(li).join('')+`<li><button type="button" class="meer" data-alles="1">Toon alle ${I.length} grote projecten</button></li>`}
  if(LS.length)h+=slijst(0);if(LW.length)h+=wlijst(0)}
 $('#list').innerHTML=h;lijstK()}
function draw(){
 const q=$('#zoek').value.trim().toLowerCase(),pr=$('#prov').value,so=$('#soort').value;
 const R0=hier&&hier.rt?1e6:+$('#straal').value,base=DATA.filter(d=>(hier?d.km<=R0:!d.a||lok.has(d.a)||q||jaar)&&(!jaar||loopt(d))&&TY.has(d.t)&&(!pr||d.p.split(', ').includes(pr))&&(!so||d.k===so)&&(!q||(d.r+' '+d.n+' '+d.x+' '+d.p+(d.a?' '+d.a:'')).toLowerCase().includes(q)));
 document.querySelectorAll('#leg button').forEach(b=>{b.setAttribute('aria-pressed',on.has(b.dataset.b));b.querySelector('b').textContent=base.filter(d=>d.b===b.dataset.b).length;b.querySelector('.mk').classList.toggle('ov',TY.size===1&&TY.has('ov'));b.querySelector('.mk').classList.toggle('fiets',TY.size===1&&TY.has('fiets'))});
 vis=base.filter(d=>AAN.pr&&on.has(d.b)).sort((a,b)=>hier?a.km-b.km:STAD.indexOf(b.a)-STAD.indexOf(a.a)||a.o-b.o||(a.y||'').replace('>','').localeCompare((b.y||'').replace('>',''))||(a.t<b.t?1:a.t>b.t?-1:0)||a.i-b.i);
 shown=hier?vis:vis.filter(d=>!d.a||lok.has(d.a));
 wfilter(q,R0);sfilter(q,R0);
 lijst(true);
 if(jaar){const n=vis.filter(d=>d.j[0]===jaar).length;const v=vis.filter(vaag).length;$('#ts').textContent=`${vis.length-v} bezig${jaar>J0?`, waarvan ${n} nieuw`:''}${v?`. Einde onbekend: ${v}`:''}`}
 if(hier&&hier.rt)rstand();else if(hier){const r=$('#nbr');r.hidden=false;r.textContent='Bekijk '+([AAN.pr&&veel(vis.length,'project','projecten'),SV.length&&SV.length+' keer spoorwerk',WV.length&&WV.length+' keer wegwerk'].filter(Boolean).join(', ').replace(/, ([^,]*)$/,' en $1')||'de lijst')}
 if(!map)return;
 const s=new Set(shown);if(cur&&!s.has(cur))close();
 DATA.forEach(d=>{const v=s.has(d);if(v){const k=d.el.firstChild.classList;k.toggle('vaag',vaag(d));k.toggle('nieuw',!!jaar&&d.j[0]===jaar)}if(v&&!d.on){d.m.addTo(map);d.on=true}else if(!v&&d.on){d.m.remove();d.on=false}});
 put('stip',jaar&&!hier?fc(vis.filter(d=>!s.has(d)).map(d=>({type:'Feature',properties:{i:d.i,b:cls(d.b),...(vaag(d)?{v:1}:{})},geometry:{type:'Point',coordinates:d.c}}))):E);
 put('lijn',fc(shown.filter(d=>d.l&&!d.a).map(lineF)));put('lokaal',fc(shown.filter(d=>d.l&&d.a).map(lineF)));spread()}
// Duwt overlappende tekens uit elkaar. Een dun lijntje wijst naar de echte plek.
function spread(){
 const zz=map.getZoom(),sm=zz<(small()?7.2:6),md=!sm&&zz<8.2;$('#map').classList.toggle('sm',sm);$('#map').classList.toggle('md',md);
 const min=sm?14:md?21:30,P=shown.map(d=>{const p=map.project(d.c);return{d,x:p.x,y:p.y,ox:p.x,oy:p.y}});
 for(let k=0;k<140;k++){let mv=false;
  for(let i=0;i<P.length;i++)for(let j=i+1;j<P.length;j++){const a=P[i],b=P[j];let dx=b.x-a.x,dy=b.y-a.y;if(Math.abs(dx)>min||Math.abs(dy)>min)continue;let r=Math.hypot(dx,dy);if(r<min){if(r<.5){dx=Math.cos(i*2.4+j);dy=Math.sin(i*2.4+j);r=1}const m=(min-Math.min(r,min))/2+.3;a.x-=dx/r*m;a.y-=dy/r*m;b.x+=dx/r*m;b.y+=dy/r*m;mv=true}}
  if(!mv)break}
 const F=[];
 P.forEach(p=>{const o=[p.x-p.ox,p.y-p.oy];p.d.off=o;p.d.m.setOffset(o);if(Math.hypot(...o)>15){const e=map.unproject([p.x,p.y]);F.push({type:'Feature',properties:{},geometry:{type:'LineString',coordinates:[p.d.c,[e.lng,e.lat]]}},{type:'Feature',properties:{},geometry:{type:'Point',coordinates:p.d.c}})}});
 put('lead',fc(F));if(pop&&cur)pop.setOffset([cur.off[0],cur.off[1]-14])}
let pop=null;
function mark(d,v){if(!d)return;const e=d.el.firstChild;e.classList.toggle('on',v);d.el.style.zIndex=v?9:'';document.querySelectorAll('#list button').forEach(b=>{if(+b.dataset.i===d.i)v?b.setAttribute('aria-current','true'):b.removeAttribute('aria-current')})}
// Wat open staat, staat ook in de url: #project=naam, #spoorwerk=kenmerk of #wegwerk=lengtegraad,breedtegraad (NDW heeft geen vaste nummers)
const slug=d=>(d.r+' '+d.n+' '+(d.a||'')).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
// Een project krijgt een eigen adres (project/naam/): alleen dan zien LinkedIn en WhatsApp het deelplaatje. Die pagina's maakt paginas.py.
const adres=(b,h)=>/^#project=/.test(h)?b+'project/'+h.slice(9)+'/':b+h;
// Gemeente uit de url (#gemeente=naam, vanaf de gemeentepagina's): grens op de kaart, erbuiten donkerder
let GM=null;
const binnen=(p,g)=>g.some(v=>v.reduce((o,r)=>{for(let i=0,j=r.length-1;i<r.length;j=i++){const a=r[i],b=r[j];if(a[1]>p[1]!==b[1]>p[1]&&p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])o=!o}return o},false));
function zetG(g){if(!g&&!GM)return;GM=g;$('#gmx').hidden=!g;
 if(g){const F=(type,coordinates)=>({type:'Feature',properties:{},geometry:{type,coordinates}});$('#gmx span').textContent=g.n;$('#gmx').setAttribute('aria-label',`Gemeentegrens van ${g.n} weghalen`);
  put('gmask',F('MultiPolygon',[[[[-20,40],[30,40],[30,65],[-20,65],[-20,40]],...g.g.map(v=>v[0])],...g.g.flatMap(v=>v.slice(1).map(r=>[r]))]));put('gmlijn',F('MultiLineString',g.g.flat()))}
 else{put('gmask',E);put('gmlijn',E);if(!cur&&/^#gemeente=/.test(location.hash))url('')}
 DATA.forEach(d=>d.el&&d.el.classList.toggle('buiten',!!g&&d.a!==g.n&&!binnen(d.c,g.g)&&!(d.l||[]).some(l=>l.some(p=>binnen(p,g.g)))))}
$('#gmx').onclick=()=>zetG(null);
const url=h=>{const a=adres(BASIS,h||(GM?'#gemeente='+GM.s:''));if(location.href!==a)try{history.replaceState(null,'',a)}catch(e){}};
function close(){const p=pop;pop=null;mark(cur,false);cur=null;if(p){p.remove();url('')}}
function open(d){close();cur=d;url('#project='+slug(d));mark(d,true);const o=d.off||[0,0];venster(d.c,popHtml(d),[o[0],o[1]-14])}
// Breedte die het zwevende paneel aan de linkerkant van de kaart bedekt
const rand=()=>small()?0:Math.round($('#side').getBoundingClientRect().right-$('#mapw').getBoundingClientRect().left);
function venster(c,html,offset){const R=rand(),w=$('#map').clientWidth-R;
 const p=pop=new maplibregl.Popup({maxWidth:Math.min(350,w-24)+'px',offset,anchor:'bottom',closeOnClick:true,focusAfterOpen:false}).setLngLat(c).setHTML(html).addTo(map);
 p.getElement().querySelector('.maplibregl-popup-close-button').setAttribute('aria-label','Sluiten');
 p.on('close',()=>{if(pop===p){pop=null;mark(cur,false);cur=null;url('')}});
 const r=p.getElement().getBoundingClientRect(),m=$('#map').getBoundingClientRect();let dx=0,dy=0;const T=small()?12:66;if(r.top<m.top+T)dy=r.top-m.top-T;if(r.left<m.left+R+12)dx=r.left-m.left-R-12;else{const K=!small()&&r.top-dy<m.top+190?$('#rb').offsetWidth+24:12;if(r.right>m.right-K)dx=Math.min(r.right-m.right+K,r.left-m.left-R-12)}if(dx||dy)map.panBy([dx,dy],{duration:250})}
for(const s of['#typ','#key'])$(s).onclick=e=>{const b=e.target.closest('button');if(!b)return;const t=b.dataset.t;zetS(t,!aanT(t));wmax=30;salles=false;vast=false;close();draw();if(map)moved()};
$('#leg').onclick=e=>{const b=e.target.closest('button');if(!b)return;const k=b.dataset.b;if(on.size===B.length){on.clear();on.add(k)}else if(on.has(k)){on.delete(k);if(!on.size)B.forEach(x=>on.add(x[0]))}else on.add(k);draw()};
$('#all').onclick=()=>{B.forEach(x=>on.add(x[0]));draw()};
$('#zoek').addEventListener('input',()=>{wmax=30;zres();if($('#zoek').value.trim().length>2)laadW()});
// Uitkomsten onder de zoekbalk: eerst plaatsen, dan projecten
const naam0=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
// Namen die bij de getypte letters horen: eerst het begin van de naam, dan het begin van een woord erin. Grote plaatsen eerst.
const ALLE=[...new Set([...GEO.steden.map(c=>c[0]),...STAD])],RANG=new Map(ALLE.map((n,i)=>[naam0(n),i]));
let hierN='';
function sugN(N,t,max){let q=naam0(t);const U=[];if(!N.some(n=>n.startsWith('Station ')))q=q.replace(/^station +/,'');for(const n of N){const m=naam0(n),k=m.startsWith(q)||m.startsWith('station '+q)||m.replace(/^(station )?('s-|den |de |het )?/,'').startsWith(q)?0:q.length>1&&m.split(/[\s-]+/).some(w=>w.startsWith(q))?1:-1;if(k>=0)U.push([k,RANG.has(m)?RANG.get(m):/ centraal$/.test(m)?5e3:1e4+m.length,n])}
 return U.sort((a,b)=>a[0]-b[0]||a[1]-b[1]||a[2].localeCompare(b[2],'nl',{numeric:true})).slice(0,max).map(u=>u[2])}
// Lijst met suggesties onder een veld, te bedienen met muis en pijltjestoetsen
function sug(id,namen,na,ico){const i=$('#'+id),w=document.createElement('span'),u=document.createElement('ul');w.className='sg';i.replaceWith(w);w.append(i,u);u.hidden=true;u.id='sg-'+id;u.setAttribute('role','listbox');u.setAttribute('aria-label','Suggesties');
 for(const[k,v]of[['role','combobox'],['aria-autocomplete','list'],['aria-controls',u.id],['aria-expanded','false']])i.setAttribute(k,v);let a=-1,K=[];
 const dicht_=()=>{u.hidden=true;a=-1;i.setAttribute('aria-expanded','false');i.removeAttribute('aria-activedescendant')},zet=n=>{a=n;[...u.children].forEach((l,k)=>l.setAttribute('aria-selected',k===n));n<0?i.removeAttribute('aria-activedescendant'):i.setAttribute('aria-activedescendant',u.id+'-'+n)},kiesS=n=>{i.value=K[n];dicht_();na&&na(K[n])};
 i.addEventListener('input',async()=>{const t=i.value.trim();if(!t)return dicht_();let N;try{N=await namen()}catch(e){return dicht_()}if(i.value.trim()!==t||document.activeElement!==i)return;K=sugN(N||[],t,7);if(!K.length||K.length===1&&naam0(K[0])===naam0(t))return dicht_();
  u.innerHTML=K.map((n,k)=>`<li role="option" id="${u.id}-${k}" data-k="${k}" aria-selected="false">${ico?ic(ico(n)):''}${esc(n)}</li>`).join('');u.hidden=false;i.setAttribute('aria-expanded','true');zet(-1)});
 i.addEventListener('keydown',e=>{if(u.hidden)return;if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();zet(e.key==='ArrowDown'?(a+1)%K.length:(a<1?K.length:a)-1)}else if(e.key==='Enter'){if(a<0&&K.some(n=>naam0(n)===naam0(i.value.trim())))return dicht_();e.preventDefault();kiesS(Math.max(a,0))}else if(e.key==='Escape'){e.stopPropagation();dicht_()}});
 u.addEventListener('pointerdown',e=>e.preventDefault());u.addEventListener('click',e=>{const l=e.target.closest('li');if(l)kiesS(+l.dataset.k)});i.addEventListener('blur',dicht_)}
function zres(){const q=naam0($('#zoek').value.trim()),u=$('#zr');if(!q){u.hidden=true;return}
 const pl=sugN(ALLE,q,6),
  pj=q.length<2?[]:DATA.filter(d=>naam0(d.r+' '+d.n+' '+(d.a||'')+' '+d.x).includes(q)).sort((a,b)=>naam0(b.r+' '+b.n).includes(q)-naam0(a.r+' '+a.n).includes(q)).slice(0,12);
 u.innerHTML=pl.map(n=>`<li><button type="button" data-p="${esc(n)}">${ic('pin')}<span><strong>${esc(n)}</strong><small>Ga naar deze plaats</small></span></button></li>`).join('')+pj.map(d=>`<li><button type="button" data-i="${d.i}">${tic(d.t)}<span><strong>${title(d)}</strong><small>${d.a?esc(d.a)+', start':'Start'}: ${esc(d.s)}</small></span></button></li>`).join('')||'<li class="none">Geen plaats of project gevonden.</li>';
 u.hidden=false;u.scrollTop=0}
$('#zoek').addEventListener('focus',()=>{blad(false);zres()});$('#speelm').onclick=()=>{blad(false);if(!klok)$('#speel').click()};
$('#lb').addEventListener('keydown',e=>{const K=[...document.querySelectorAll('#zr button')],i=K.indexOf(document.activeElement);
 if(e.key==='Escape'){$('#zr').hidden=true;$('#zoek').focus();$('#zr').hidden=true}else if($('#zr').hidden)return;
 else if(e.key==='ArrowDown'&&K[i+1]){e.preventDefault();K[i+1].focus()}else if(e.key==='ArrowUp'&&i>=0){e.preventDefault();(K[i-1]||$('#zoek')).focus()}
 else if(e.key==='Enter'&&i<0&&K[0]){e.preventDefault();K[0].click()}});
document.addEventListener('pointerdown',e=>{if(!e.target.closest('.zk'))$('#zr').hidden=true});

/* ---------- afspelen per jaar ---------- */
let klok=0;const tknop=()=>{$('#tijd').classList.toggle('aan',!!jaar);$('#tb').hidden=!jaar;$('#speel use').setAttribute('href',klok?'#i-pauze':'#i-speel');jaar?$('#speel').setAttribute('aria-label',klok?'Pauze':'Speel af'):$('#speel').removeAttribute('aria-label')};
function pauze(){clearInterval(klok);klok=0;tknop()}
function zetJ(j){jaar=j;$('#tr').value=j;$('#tj').textContent=j;$('#tr').setAttribute('aria-valuetext',String(j));draw();if(!j||j===J0)wstand()}
$('#tr').min=J0;$('#tr').max=J1;
$('#speel').onclick=()=>{if(klok)return pauze();close();zetA('pr',true);if(!jaar||jaar>=J1)zetJ(J0);klok=setInterval(()=>{if(document.hidden)return;zetJ(jaar+1);if(jaar>=J1)pauze()},1600);tknop()};
$('#tr').oninput=e=>{pauze();zetJ(+e.target.value)};
$('#tx').onclick=()=>{jaar=0;pauze();draw();$('#speel').focus()};
$('#zoek').oninput=$('#prov').onchange=$('#soort').onchange=draw;

/* ---------- In de buurt: afstand tot een gekozen plek, alles in de browser zelf ---------- */
const afst=k=>k<.1?'hier':k<1?Math.round(k*10)*100+' m':k.toLocaleString('nl-NL',{maximumFractionDigits:k<10?1:0})+' km';
// Kortste afstand in kilometers van plek p tot een project (punt of lijn)
function km(d,p){const f=111.32*Math.cos(p[1]*Math.PI/180),v=c=>[(c[0]-p[0])*f,(c[1]-p[1])*110.57];let m=Math.hypot(...v(d.c));
 for(const l of d.l||[])for(let i=1;i<l.length;i++){const a=v(l[i-1]),b=v(l[i]),x=b[0]-a[0],y=b[1]-a[1],t=Math.max(0,Math.min(1,-(a[0]*x+a[1]*y)/(x*x+y*y||1)));m=Math.min(m,Math.hypot(a[0]+t*x,a[1]+t*y))}
 return m}
// In de buurt: afstand. Op een route: aantal kilometers vanaf het begin.
const ver=k=>hier&&hier.rt?(k<.5?'bij het begin':'na '+Math.round(k)+' km'):afst(k);
const nbs=t=>$('#nbs').textContent=t;let hm=null;
const vak=()=>{const r=+$('#straal').value,y=r/110.57,x=r/(111.32*Math.cos(hier.p[1]*Math.PI/180));return[[hier.p[0]-x,hier.p[1]-y],[hier.p[0]+x,hier.p[1]+y]]};
function cirkel(){const[a,b]=vak(),X=(b[0]-a[0])/2,Y=(b[1]-a[1])/2,r=[];for(let i=0;i<=72;i++){const h=i*Math.PI/36;r.push([hier.p[0]+X*Math.cos(h),hier.p[1]+Y*Math.sin(h)])}put('hier',fc([{type:'Feature',properties:{},geometry:{type:'Polygon',coordinates:[r]}}]))}
function toon(){if(!hier)return;close();if(!map)laadW();if(map){wlaag();cirkel();if(!hm){const e=document.createElement('div');e.className='hier';hm=new maplibregl.Marker({element:e})}hm.setLngLat(hier.p).addTo(map);go(vak(),{padding:small()?16:40});moved()}draw();$('#list').scrollTop=0}
function kies(p,naam){if(p[0]<3.2||p[0]>7.3||p[1]<50.7||p[1]>53.7){nbs('Deze plek ligt buiten Nederland. Kies hieronder een plaats.');return}zetG(null);
 rleeg(); hier={p};$('#nbp').hidden=false;DATA.forEach(d=>d.km=km(d,p));if(SP)SP.forEach(d=>d.km=km(d,p));if(WW)WW.forEach(d=>d.km=km(d,p));wmax=30;nbs('Afstand vanaf '+naam+'.');toon()}
let vraag=0;
function locatie(){const n=++vraag,fout=t=>{if(n===vraag)nbs(t+' Kies een plaats of gebruik het midden van de kaart.')};
 if(!navigator.geolocation||!isSecureContext)return fout('Je locatie is hier niet beschikbaar.');
 nbs('Je locatie opvragen. Je browser vraagt om toestemming.');
 navigator.geolocation.getCurrentPosition(r=>{if(n===vraag){$('#plaats').value='';kies([r.coords.longitude,r.coords.latitude],'je locatie');if(hier)blad(false)}},e=>fout(e.code===1?'Je browser deelt je locatie niet.':'Je locatie is niet gevonden.'),{timeout:12000,maximumAge:300000})}
function stop(){vraag++;hier=null;rleeg();$('#nbp').hidden=$('#nbr').hidden=true;nbs('');$('#plaats').value='';if(hm)hm.remove();put('hier',E);close();wlaag();if(map)moved();draw()}
const PL=new Map(GEO.steden.map(c=>[c[0].toLowerCase(),c]));
function plaats(vast){const q=$('#plaats').value.trim().toLowerCase();if(!q)return;const c=PL.get(q)||(vast&&[...PL.values()].find(c=>c[0].toLowerCase().startsWith(q)));if(c){if(hier&&hier.n===c[0])return;vraag++;kies([c[1],c[2]],'het midden van '+c[0]);$('#plaats').value=hier.n=c[0];onthoud(c[0]);volgK(c[0]).then(()=>map&&moved())}else if(vast){nbs('Deze plaats staat niet in de lijst. Kies een grotere plaats in de buurt.')}}
$('#nbk').onclick=()=>{$('#nbp').hidden=false;locatie()};
$('#nbx').onclick=()=>{stop();$('#nbk').focus()};$('#straal').onchange=toon;$('#nbr').onclick=()=>$('#list').scrollIntoView({block:'start'});
$('#nbm').onclick=()=>{if(!map)return;vraag++;const c=map.getCenter();$('#plaats').value='';kies([c.lng,c.lat],'het midden van de kaart');blad(false)};
$('#plaats').onchange=()=>plaats(false);$('#nbf').onsubmit=e=>{e.preventDefault();plaats(true);if(hier&&hier.n===$('#plaats').value)blad(false)};

/* ---------- wegwerk van NDW, klaargezet door wegwerk.py ---------- */
let GEV=[],BEH=[],wbezig=false,wfout=false;
const dicht=d=>d.g<3,nu=()=>Date.now()/6e4;
async function laadW(ook){if(wbezig||(WW&&!ook)||!AAN.wg)return;wbezig=true;
 try{const r=await fetch(BASIS+'kaart/wegwerk.json',{cache:'no-cache'});if(!r.ok)throw 0;const o=await r.json();if(o.t!==wt){wt=o.t;GEV=o.gevolg;BEH=o.beheer;WW=o.w.map((r,j)=>({j,n:r[0],k:r[1],g:r[2],c:r[3],b:BEH[r[4]],per:r[5],np:r[6],z:r[7],l:r[8]||null}));if(hier&&hier.rt){if(!hier.rt.ov)langs(WW,hier.rt)}else if(hier)WW.forEach(d=>d.km=km(d,hier.p));wsl=''}wfout=false}
 catch(e){if(!WW)wfout=true}
 wbezig=false;draw()}
// Eerste tijdvak dat nog niet voorbij is. Einde 0 betekent: geen einddatum bekend.
const vak1=d=>d.per.find(p=>!p[1]||p[1]>nu());
function wfilter(q,R0){const per=$('#wper').value,al=$('#wdicht').checked,t=nu(),tot=per==='nu'?t:t+per*1440;
 WV=!WW||jaar||!AAN.wg||spoorr()?[]:WW.filter(d=>{const p=vak1(d);return p&&p[0]<=tot&&(!al||dicht(d))&&(!hier||d.km<=R0)&&(!q||(d.n+' '+d.k+' '+d.b).toLowerCase().includes(q))});
 if(hier)WV.sort((a,b)=>a.km-b.km);else WV.sort((a,b)=>vak1(a)[0]-vak1(b)[0]);
 wstand();if(!map)return;const s=[wt,per,al,AAN.wg,!!jaar,q,hier?hier.p+'/'+R0:''].join('|');if(s===wsl)return;wsl=s;
 const pr=d=>({j:d.j,d:dicht(d)});
 put('ww',fc(WV.map(d=>({type:'Feature',properties:pr(d),geometry:{type:'Point',coordinates:d.c}}))));
 put('wwl',fc(WV.filter(d=>d.l).map(d=>({type:'Feature',properties:pr(d),geometry:{type:'MultiLineString',coordinates:d.l}}))))}
const DT=o=>new Intl.DateTimeFormat('nl-NL',{timeZone:'Europe/Amsterdam',...o}),dJ=DT({day:'numeric',month:'short',year:'numeric'}),dK=DT({day:'numeric',month:'short'}),dU=DT({hour:'2-digit',minute:'2-digit'});
const dag=m=>{const d=new Date(m*6e4);return(dJ.format(d).slice(-4)===dJ.format(new Date()).slice(-4)?dK:dJ).format(d)},uur=m=>dU.format(new Date(m*6e4));
function wan(d,kort){const p=vak1(d);if(!p)return'voorbij';const[a,b]=p,t=nu(),e=d.np>1?d.z:b;
 if(kort)return a<=t?(e?'nu, tot '+dag(e):'nu'):'vanaf '+dag(a);
 const s=!b?`vanaf ${dag(a)} ${uur(a)}`:dag(a)===dag(b)?`${dag(a)}, ${uur(a)} tot ${uur(b)}`:`${dag(a)} ${uur(a)} tot ${dag(b)} ${uur(b)}`;
 return s+(d.np>1&&d.z>b?`. Daarna vaker, tot ${dag(d.z)}`:'')}
function wstand(){const z=map?map.getZoom():0,u=!AAN.wg,oud=nu()-wt;
 $('#wstand').textContent=u?'':jaar?'Staat uit tijdens het afspelen.':spoorr()?'Staat uit bij een route met de trein.':wfout?'Het wegwerk kon niet laden.':!hier&&z<WZ?'Zoom in om lokaal wegwerk te zien.':!WW?'Wegwerk laden.':`Bijgewerkt op ${dag(wt)} om ${uur(wt)}.${oud>1440?' Dit is ouder dan een dag.':''}`}
const wli=d=>`<li><button type="button" data-w="${d.j}"><span class="wd${dicht(d)?' vol':''}" aria-hidden="true"></span><span><strong>${esc(d.n)}</strong><small>${hier?ver(d.km)+' · ':''}${GEV[d.g]} · ${wan(d,1)}</small></span></button></li>`;
function wlijst(R0){if(!WW||jaar||!AAN.wg||spoorr())return'';const n=LW.length,p=hier&&hier.rt?' op je route':R0?` binnen ${R0} km`:$('#zoek').value.trim()?' gevonden':' in beeld';
 return n?`<li class="hd" id="wkop" tabindex="-1">Lokaal wegwerk: ${n} ${n===1?'melding':'meldingen'}${p}</li>`+LW.slice(0,wmax).map(wli).join('')+(n>wmax?`<li><button type="button" class="meer" data-meer="1">Toon meer lokaal wegwerk</button></li>`:''):`<li class="hd">Lokaal wegwerk: geen meldingen${p}</li>`}
const wHtml=L=>`<div class="pop k-ww"><p class="kick">${ic('kegel')}Lokaal wegwerk</p>${L.slice(0,5).map(d=>`<section><h2>${esc(d.n)}</h2><dl>${dt('kal','Wanneer')}<dd>${wan(d)}</dd>${dt('letop','Gevolg')}<dd>${GEV[d.g]}</dd>${dt('werk','Werk')}<dd>${d.k}</dd>${dt('stad','Beheerder')}<dd>${esc(d.b)}</dd>${hier?`${dt('route',hier.rt?'Op je route':'Afstand')}<dd>${ver(d.km)}</dd>`:''}</dl></section>`).join('')}${L.length>5?`<p>Hier zijn nog ${L.length-5} meldingen. Zoom verder in.</p>`:''}<p><a href="https://opendata.ndw.nu/" target="_blank" rel="noopener">NDW open data</a>, ${dag(wt)} ${uur(wt)}</p>${pdeel()}</div>`;
function openW(L,c){close();url('#wegwerk='+L[0].c.join());venster(c||L[0].c,wHtml(L),[0,-10])}
const wlaag=()=>{if(map&&map.getLayer('ww'))map.setLayerZoomRange('ww',hier?0:WZ,24)};
$('#wper').onchange=$('#wdicht').onchange=()=>{wmax=30;close();draw();if(map)moved()};
setInterval(()=>{if(document.hidden||pop)return;laadS();if(WW)laadW(true)},9e5);

/* ---------- werk aan het spoor, klaargezet door spoorwerk.py ---------- */
// Staat er een route met de trein, of een over de weg?
const spoorr=()=>!!(hier&&hier.rt&&hier.rt.ov),wegr=()=>!!(hier&&hier.rt&&!hier.rt.ov);
let SGEV=[];const stil=d=>d.g<3;
async function laadS(){try{const r=await fetch(BASIS+'kaart/spoorwerk.json',{cache:'no-cache'});if(!r.ok)throw 0;const o=await r.json();if(o.t!==st){st=o.t;SGEV=o.gevolg;
  SP=o.w.map((r,j)=>({j,n:r[0],g:r[1],c:r[2],per:r[3],np:r[3].length,z:r[3].some(p=>!p[1])?0:Math.max(...r[3].map(p=>p[1])),x:r[4],deel:r[5],lg:r[6]||[],l:r[6]?r[6].map(q=>q[1]):null,id:r[7],kop:r[8]}));if(spoorr())langs(SP,hier.rt);else if(hier&&!hier.rt)SP.forEach(d=>d.km=km(d,hier.p));ssl=''}sfout=false}
 catch(e){if(!SP)sfout=true}
 draw()}
function sfilter(q,R0){const per=$('#sper').value,t=nu(),tot=per==='nu'?t:per==='alles'?1/0:t+per*1440;
 SV=!SP||jaar||!AAN.sp||wegr()?[]:SP.filter(d=>{const p=vak1(d);return p&&p[0]<=tot&&(!hier||d.km<=R0)&&(!q||(d.n+' '+d.x+' '+d.kop).toLowerCase().includes(q))});
 if(hier)SV.sort((a,b)=>a.km-b.km);else SV.sort((a,b)=>vak1(a)[0]-vak1(b)[0]);
 $('#sstand').textContent=!AAN.sp?'':jaar?'Staat uit tijdens het afspelen.':sfout?'Het spoorwerk kon niet laden.':wegr()?'Staat uit bij een route over de weg.':nu()-st>1440&&SP?`Bijgewerkt op ${dag(st)}. Dit is ouder dan een dag.`:'';
 if(!map)return;const s=[st,SV.map(d=>d.j).sort()].join('|');if(s===ssl)return;ssl=s;
 put('sp',fc(SV.map(d=>({type:'Feature',properties:{j:d.j,d:stil(d)},geometry:{type:'Point',coordinates:d.c}}))));
 put('spl',fc(SV.flatMap(d=>d.lg.map(([g,l])=>({type:'Feature',properties:{j:d.j,d:g<3},geometry:{type:'LineString',coordinates:l}})))))}
const skort=d=>SGEV[d.g]+(d.deel?' op een deel':'');
const sli=d=>`<li><button type="button" data-s="${d.j}"><span class="sw${stil(d)?' vol':''}" aria-hidden="true">${ic('trein')}</span><span><strong>${esc(d.n)}</strong><small>${hier?ver(d.km)+' · ':''}${skort(d)} · ${wan(d,1)}</small></span></button></li>`;
function slijst(R0){if(!SP||jaar||!AAN.sp||wegr())return'';const n=LS.length,p=hier&&hier.rt?' op je route':R0?` binnen ${R0} km`:$('#zoek').value.trim()?' gevonden':' in beeld';if(!n)return`<li class="hd">Werk aan het spoor: niets${p}</li>`;
 return`<li class="hd" id="skop" tabindex="-1">Werk aan het spoor: ${n} keer${p}</li>`+LS.slice(0,salles?n:SK).map(sli).join('')+(n>SK&&!salles?`<li><button type="button" class="meer" data-smeer="1">Toon al het spoorwerk (${n})</button></li>`:'')}
const sHtml=L=>`<div class="pop k-ww"><p class="kick">${ic('trein')}Werk aan het spoor</p>${L.slice(0,4).map(d=>`<section><h2>${esc(d.n)}</h2><dl>${dt('kal','Wanneer')}<dd>${wan(d)}</dd>${dt('letop','Gevolg')}<dd>${esc(d.x)}</dd>${hier?`${dt('route',hier.rt?'Op je route':'Afstand')}<dd>${ver(d.km)}</dd>`:''}</dl>${d.g===7?'<p>Andere treinen rijden gewoon. Het werk zelf kan op een ander traject of in het buitenland zijn.</p>':''}</section>`).join('')}${L.length>4?`<p>Hier is nog ${L.length-4} keer spoorwerk. Kijk in de lijst.</p>`:''}<p>Check je reis op <a href="https://www.ns.nl/reisinformatie/actuele-situatie-op-het-spoor/" target="_blank" rel="noopener">ns.nl</a>. Stand: ${dag(st)} ${uur(st)}.</p>${pdeel()}</div>`;
function openS(L,c){close();url('#spoorwerk='+L[0].id);venster(c||L[0].c,sHtml(L),[0,-14])}
$('#sper').onchange=()=>{salles=false;close();draw()};
// Tekent het ronde teken met de trein: gevuld als er geen treinen rijden, open bij andere hinder
function steken(id){const m=/^sp-([vo])([ld])$/.exec(id);if(!m||map.hasImage(id))return;const k=m[2]==='d',a=k?'#d99bea':'#7a2a90',b=k?'#16222a':'#fff',v=m[1]==='v',c=document.createElement('canvas');c.width=c.height=56;const g=c.getContext('2d');
 g.beginPath();g.arc(28,28,27,0,7);g.fillStyle=v?b:a;g.fill();g.beginPath();g.arc(28,28,23,0,7);g.fillStyle=v?a:b;g.fill();icoon(g,'trein',12,12,32,v?b:a);map.addImage(id,g.getImageData(0,0,56,56),{pixelRatio:2})}

const naarW=n=>{const k=$('#'+n);if(k){k.scrollIntoView({block:'start'});k.focus({preventScroll:true})}};

/* ---------- Amsterdam: straten, water en huizen uit OpenStreetMap ---------- */
const ABC='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_',IX={};[...ABC].forEach((c,i)=>IX[c]=i);
let O0=[4.72,52.275],SC=250000;
function dec(s){const v=[],o=[];let n=0,sh=0;for(const c of s){const k=IX[c];n|=(k&31)<<sh;sh+=5;if(!(k&32)){v.push(n&1?-(n+1>>>1):n>>>1);n=sh=0}}let x=0,y=0;for(let i=0;i<v.length;i+=2){x+=v[i];y+=v[i+1];o.push([O0[0]+x/SC,O0[1]+y/SC])}return o}
const poly=r=>({type:'Feature',properties:{},geometry:{type:'Polygon',coordinates:r.map(dec)}}),line=(s,p)=>({type:'Feature',properties:p||{},geometry:{type:'LineString',coordinates:dec(s)}}),pt=(x,y,p)=>({type:'Feature',properties:p,geometry:{type:'Point',coordinates:[O0[0]+x/SC,O0[1]+y/SC]}});
let busy=0;const wait=t=>{busy+=t?1:-1;const l=$('#load');if(t)l.textContent=t;l.hidden=!busy};
async function get(f,t){wait(t);try{const r=await fetch(BASIS+'kaart/'+f);if(!r.ok)throw 0;return await r.json()}catch(e){return null}finally{wait()}}
let aS=0,hS=0;
async function amsterdam(){if(aS)return;aS=1;const b=await get('amsterdam.json','Straten van Amsterdam laden');if(!b){aS=0;return}
 O0=b.o;SC=b.s;const[x,y,X,Y]=b.bbox;
 put('aland',fc([{type:'Feature',properties:{},geometry:{type:'Polygon',coordinates:[[[x,y],[X,y],[X,Y],[x,Y],[x,y]]]}}]));
 put('aveld',fc(b.field.map(poly)));put('agroen',fc(b.green.map(poly)));put('awater',fc(b.water.map(r=>{const f=poly(r);let s=0;const q=f.geometry.coordinates[0];for(let i=1;i<q.length;i++)s+=(q[i-1][0]-4.9)*(q[i][1]-52.3)-(q[i][0]-4.9)*(q[i-1][1]-52.3);f.properties.a=Math.abs(s)/2*7.5e5*10;return f})));
 put('aweg',fc(b.roads.map(r=>line(r[3],{c:r[0],n:b.names[r[2]]}))));put('aspoor',fc(b.rail.map(s=>line(s))));put('agracht',fc(b.canals.map(r=>line(r[1],{n:r[0]}))));
 put('aplaats',fc(b.places.map(p=>pt(p[2],p[3],{n:p[0],k:p[1]}))));put('astation',fc(b.stations.map(p=>pt(p[2],p[3],{n:p[0]}))));put('apark',fc(b.parks.map(p=>pt(p[1],p[2],{n:p[0]}))))}
async function huizen(){if(hS)return;hS=1;const b=await get('gebouwen.json','Gebouwen laden');if(!b){hS=0;return}put('huis',fc(Object.values(b).flat().map(poly)))}

/* ---------- deel de kaart als afbeelding ---------- */
// NAAM en ADRES staan in het watermerk en in de berichten. Op localhost verwijst de link naar de openbare site.
const NAAM=$('#kop h1').textContent,ADRES=/^(localhost|127\.|\[)/.test(location.hostname)?'https://maximaliteit.github.io/verkeersprojecten/':BASIS;
let png=null,pnaam='',purl='';
// Tekent een icoon uit page.html op de afbeelding
function icoon(g,n,x,y,m,kl){const s=document.getElementById('i-'+n);g.save();g.translate(x,y);g.scale(m/24,m/24);g.strokeStyle=kl;g.lineCap=g.lineJoin='round';s.querySelectorAll('path').forEach(p=>{g.lineWidth=+(p.getAttribute('stroke-width')||2.2);g.stroke(new Path2D(p.getAttribute('d')))});g.restore()}
const vak4=(g,x,y,w,h,r)=>{g.beginPath();g.roundRect(x,y,w,h,r.map?r.map(v=>Math.min(v,w/2,h/2)):Math.min(r,w/2,h/2))};
const midden=(g,t,x,y)=>{const m=g.measureText(t);g.fillText(t,x-m.width/2,y+(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2)};
// De tekens zijn HTML en staan dus niet op het canvas van de kaart: teken ze na met hun eigen stijl
function teken(g,el,d,o){const Q=e=>(d.t==='fiets'?[w/2,w*.15,w/2,w*.15]:[R,R,R,R]).map(v=>Math.max(0,v+e));const m=el.firstElementChild,r=m.getBoundingClientRect(),c=getComputedStyle(m),x=r.left-o.left,y=r.top-o.top,w=r.width,h=r.height,b=parseFloat(c.borderTopWidth),R=c.borderTopLeftRadius.includes('%')?w/2:parseFloat(c.borderTopLeftRadius),V=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
 g.save();g.globalAlpha=+c.opacity;g.save();g.shadowColor='#0006';g.shadowBlur=6*g.pr;g.shadowOffsetY=2*g.pr;g.fillStyle=c.borderTopColor;vak4(g,x,y,w,h,Q(0));g.fill();g.restore();
 g.strokeStyle=V('--edge');g.lineWidth=1;vak4(g,x-.5,y-.5,w+1,h+1,Q(.5));g.stroke();g.fillStyle=c.backgroundColor;vak4(g,x+b,y+b,w-2*b,h-2*b,Q(-b));g.fill();
 const i=m.querySelector('.bd'),I=i.querySelector('svg').getBoundingClientRect(),s=getComputedStyle(i);
 if(parseFloat(c.fontSize)>0){g.fillStyle=c.color;g.font=`800 ${c.fontSize} Overpass,"Segoe UI",system-ui,sans-serif`;midden(g,sym(d),x+w/2,y+h/2);
  const q=i.getBoundingClientRect(),X=q.left-o.left+q.width/2,Y=q.top-o.top+q.height/2;g.beginPath();g.arc(X,Y,q.width/2,0,7);g.fillStyle=s.backgroundColor;g.fill();g.stroke()}
 icoon(g,TI[d.t],I.left-o.left,I.top-o.top,I.width,s.color);g.restore()}
// Wacht tot alle kaartdelen er zijn en geeft het canvas terug op het moment dat het beeld vers getekend is
const vers=f=>new Promise((ok,nee)=>{const t=setTimeout(()=>nee(new Error('te laat')),15000),klaar=()=>{map.once('render',()=>{clearTimeout(t);try{ok(f(map.getCanvas()))}catch(e){nee(e)}});map.triggerRepaint()};map.once('idle',klaar);map.triggerRepaint()});
const LOGO=new Image();
async function foto(){
 if(!LOGO.src)LOGO.src=BASIS+'logo.svg';try{await LOGO.decode()}catch(e){}
 const R=rand(),W=map.getContainer().clientWidth-R,H=map.getContainer().clientHeight,pr0=map.getPixelRatio(),pr=Math.max(2,Math.min(3,pr0)),h0=src.hier,r0=src.route,css=getComputedStyle(document.documentElement),V=n=>css.getPropertyValue(n).trim(),F='Overpass,"Segoe UI",system-ui,sans-serif';
 await document.fonts.ready;
 // Legenda: alleen wat er in beeld is
 // Het deel onder het paneel komt niet op de afbeelding
 const q=map.getContainer().getBoundingClientRect(),o={left:q.left+R,top:q.top},inB=DATA.filter(d=>vis.includes(d)&&(p=>p.x>=R&&p.y>=0&&p.x<=W+R&&p.y<=H)(map.project(d.c))),K=B.filter(b=>inB.some(d=>d.b===b[0])).map(b=>({t:b[1],k:V('--c-'+cls(b[0])),r:b[0]==='x'}));
 if(map.getLayer('ww')){const w=map.queryRenderedFeatures([[R,0],[R+W,H]],{layers:['ww','wwl']});if(w.length)K.push({t:'Lokaal wegwerk',k:V('--ww'),o:1})}
 if(map.getLayer('sp')&&map.queryRenderedFeatures([[R,0],[R+W,H]],{layers:['sp','spl']}).length)K.push({t:'Werk aan het spoor',k:V('--ww'),i:'trein'})
 const c=document.createElement('canvas'),g=c.getContext('2d');g.pr=pr;
 g.font='600 13px '+F;let lx=14,ly=0;K.forEach(k=>{const w=22+g.measureText(k.t).width;if(lx+w>W-14&&lx>14){lx=14;ly++}k.x=lx;k.y=ly;lx+=w+18});
 const S=K.length?18+(ly+1)*22:0;c.width=Math.round(W*pr);c.height=Math.round((H+S)*pr);
 try{if(h0!==E)put('hier',E);if(r0!==E)put('route',E);if(pr!==pr0)map.setPixelRatio(pr);await vers(k=>g.drawImage(k,Math.round(-R*pr),0,Math.round((W+R)*pr),Math.round(H*pr)))}
 finally{if(pr!==pr0)map.setPixelRatio(pr0);if(h0!==E)put('hier',h0);if(r0!==E)put('route',r0)}
 g.scale(pr,pr);g.textBaseline='alphabetic';
 g.save();g.beginPath();g.rect(0,0,W,H);g.clip();const bij=new Map(DATA.map(d=>[d.el,d]));DATA.forEach(d=>d.el.firstChild.classList.remove('nieuw'));
 map.getContainer().querySelectorAll('.maplibregl-marker').forEach(el=>{const d=bij.get(el);if(d)teken(g,el,d,o)});g.restore();
 const P=V('--panel'),T=V('--fg'),dicht=(x,y,w,h,r)=>{g.save();g.shadowColor='#0005';g.shadowBlur=10*pr;g.shadowOffsetY=2*pr;g.fillStyle=P;vak4(g,x,y,w,h,r);g.fill();g.restore()};
 // Jaar van het afspelen op de afbeelding
 if(jaar){g.font='800 30px '+F;const w=g.measureText(jaar).width;dicht(12,12,w+28,46,8);g.fillStyle=T;midden(g,String(jaar),26+w/2,35)}
 // Watermerk: logo, naam en adres
 const adr=ADRES.replace(/^https?:\/\//,'').replace(/\/$/,'');g.font='600 11.5px '+F;const wa=g.measureText(adr).width;g.font='800 19px '+F;const wn=g.measureText(NAAM).width,ww=Math.min(W-24,58+Math.max(wa,wn)+14),y=H-24-12-48;
 dicht(12,y,ww,48,9);if(LOGO.naturalWidth)g.drawImage(LOGO,21,y+5,38,38);
 g.fillStyle=T;g.font='800 19px '+F;g.fillText(NAAM,70,y+25);g.fillStyle=V('--mut');g.font='600 11.5px '+F;g.fillText(adr,70,y+40,W-24-72);
 // Datum en verplichte naamsvermelding van de kaartgegevens
 const at=new Date().toLocaleDateString('nl-NL',{day:'numeric',month:'long',year:'numeric'})+'  © OpenMapTiles © OpenStreetMap';g.font='500 11px '+F;const wt_=g.measureText(at).width;g.fillStyle=P;g.fillRect(W-wt_-16,H-20,wt_+16,20);g.fillStyle=V('--mut');g.fillText(at,W-wt_-8,H-6);
 if(S){g.fillStyle=P;g.fillRect(0,H,W,S);g.fillStyle=V('--line');g.fillRect(0,H,W,1);g.font='600 13px '+F;K.forEach(k=>{const Y=H+20+k.y*22;g.fillStyle=k.k;if(k.o){g.beginPath();g.arc(k.x+7,Y,6,0,7)}else if(k.i){g.beginPath();g.arc(k.x+7,Y,8,0,7)}else vak4(g,k.x,Y-7,14,14,3);g.fill();if(k.i)icoon(g,k.i,k.x+2,Y-5,10,P);if(k.r){g.strokeStyle=V('--c-q');g.lineWidth=1.5;g.stroke()}g.fillStyle=T;const m=g.measureText('H');g.fillText(k.t,k.x+22,Y+m.actualBoundingBoxAscent/2)})}
 return new Promise((ok,nee)=>c.toBlob(b=>b?ok(b):nee(new Error('leeg')),'image/png'))}

const MAC=/Mac/.test(navigator.platform),ds=t=>$('#ds').textContent=t;
const bestand=()=>new File([png],pnaam,{type:'image/png'});
// Telefoon of tablet: het deelmenu van het toestel stuurt de afbeelding zelf mee
const toestel=()=>{try{return matchMedia('(pointer:coarse)').matches&&!!navigator.canShare&&navigator.canShare({files:[bestand()]})}catch(e){return false}};
const opslaan=()=>{const a=document.createElement('a');a.href=purl;a.download=pnaam;document.body.append(a);a.click();a.remove()};
const kopieer=async()=>{try{await navigator.clipboard.write([new ClipboardItem({'image/png':png})]);return true}catch(e){return false}};
// De link in het deelvenster is de huidige url, zonder extra's als ?v=2. Op localhost met het openbare adres ervoor.
let LINK=ADRES;
const bericht=()=>{const s=hierN&&{dataset:{s:hierN},textContent:hierN};return(cur?(cur.r?cur.r+' ':'')+cur.n+(cur.a?' ('+cur.a+')':''):'Werk aan weg en spoor'+(s?' in '+s.dataset.s:' in Nederland')+(jaar?' in '+jaar:''))+' op de kaart van '+NAAM};
const E_=encodeURIComponent,VIA={linkedin:['je bericht op LinkedIn',(t,u)=>'https://www.linkedin.com/sharing/share-offsite/?url='+E_(u)],x:['je bericht op X',(t,u)=>'https://x.com/intent/post?text='+E_(t)+'&url='+E_(u)],whatsapp:['je bericht op WhatsApp',(t,u)=>'https://wa.me/?text='+E_(t+': '+u)],mail:['je e-mail',(t,u)=>'mailto:?subject='+E_(t)+'&body='+E_(t+':\n'+u+'\n\n')]};
const DB=()=>document.querySelectorAll('#deel .d2 button');
let dv=0;
async function deel(){if(!map)return;const n=++dv;if(klok)pauze();png=null;$('#dimg').hidden=true;DB().forEach(b=>b.disabled=true);$('#dtoe').hidden=true;
 LINK=adres(ADRES,cur?'#project='+slug(cur):location.hash);$('#dl').value=LINK;const t=bericht();document.querySelectorAll('#deel .d4 a').forEach(a=>a.href=VIA[a.dataset.via][1](t,LINK));
 ds('Afbeelding maken…');$('#deel').showModal();
 try{const b=await foto();if(n!==dv)return;png=b;const s=hierN&&{dataset:{s:hierN}};pnaam=[NAAM,s&&s.dataset.s,jaar||'',new Date().toLocaleDateString('sv-SE')].filter(Boolean).join('-').toLowerCase().normalize('NFD').replace(/[^a-z0-9-]+/g,'-').replace(/-+/g,'-')+'.png';
  if(purl)URL.revokeObjectURL(purl);purl=URL.createObjectURL(b);$('#dimg').src=purl;$('#dimg').hidden=false;DB().forEach(b=>b.disabled=false);const T=toestel();$('#dtoe').hidden=!T;ds(T?'De knoppen delen de link. Wil je de afbeelding meesturen, kies dan Deel afbeelding via een app.':'De knoppen delen de link en kopiëren de afbeelding, zodat je die in je bericht kunt plakken.')}
 catch(e){if(n===dv)ds('De afbeelding kon niet worden gemaakt. De link delen kan wel.')}}
$('#dk').onclick=deel;$('#map').addEventListener('click',e=>{if(e.target.closest('#pdeel'))deel()});
$('#deel').addEventListener('close',()=>dv++);$('#dx').onclick=()=>$('#deel').close();$('#deel').onclick=e=>{if(e.target===e.currentTarget)e.currentTarget.close()};
$('#dl').onfocus=e=>e.target.select();
$('#dlk').onclick=async()=>{try{await navigator.clipboard.writeText(LINK);ds('De link is gekopieerd.')}catch(e){$('#dl').focus();$('#dl').select();ds('Kopiëren lukt niet vanzelf. De link is geselecteerd: kopieer hem zelf.')}};
$('#dpng').onclick=()=>{opslaan();ds('Opgeslagen als '+pnaam+'.')};
$('#dkop').onclick=async()=>ds(await kopieer()?'De afbeelding is gekopieerd.':'Kopiëren lukt niet in deze browser. Gebruik PNG opslaan.');
$('#dtoe').onclick=async()=>{try{await navigator.share({files:[bestand()],title:NAAM,text:bericht()+': '+LINK})}catch(x){if(x.name!=='AbortError')ds('Delen lukt niet op dit toestel. Gebruik PNG opslaan.')}};
// Gewone links, dus de browser blokkeert ze niet als pop-up. Kopiëren begint al bij het indrukken van de muis,
// want zodra het nieuwe tabblad voor staat mag deze pagina niet meer bij het klembord.
let kb=null;const D4=$('#deel .d4');
D4.addEventListener('pointerdown',e=>{kb=e.pointerType==='mouse'&&e.button===0&&e.target.closest('a')&&png?kopieer():null});
D4.addEventListener('click',async e=>{const a=e.target.closest('a');if(!a)return;const p=kb||(png&&!toestel()?kopieer():null);kb=null;if(!p)return;
 ds(await p?`De link staat klaar. De afbeelding is gekopieerd: plak hem in ${VIA[a.dataset.via][0]} met ${MAC?'Cmd':'Ctrl'}+V.`:'De link staat klaar. De afbeelding kopiëren lukte niet: gebruik PNG opslaan en voeg hem zelf toe.')});

/* ---------- werk op je route: alles in de browser, er gaat niets naar buiten ---------- */
// wijze = weg of trein. NET is het net dat daarbij hoort: routenet.json of spoornet.json.
let NET=null,netb={},wijze='weg',rv={},pik=null,rm=[],pm={},vm=null;
const RK=2**25,rlon=x=>x/RK*360-180,rlat=y=>Math.atan(Math.sinh(Math.PI*(1-2*y/RK)))*180/Math.PI,rx=l=>(l+180)/360*RK,ry=l=>(1-Math.asinh(Math.tan(l*Math.PI/180))/Math.PI)/2*RK;
// Lengte van een eenheid in meters, op deze breedtegraad
const reen=y=>40075016/RK*Math.cos(rlat(y)*Math.PI/180);
// routenet.json is gemaakt door kaartdata/routenet.py: knopen en wegen als verschillen, in dezelfde letters als amsterdam.json
function net(w=wijze){return netb[w]||(netb[w]=(async()=>{wait(w==='trein'?'Spoornet laden':'Wegennet laden');try{const r=await fetch(BASIS+(w==='trein'?'kaart/spoornet.json':'kaart/routenet.json'));if(!r.ok)throw 0;const o=await r.json();
 const rd=s=>{let i=0;return{v(){let n=0,sh=0,k;do{k=IX[s[i++]];n|=(k&31)<<sh;sh+=5}while(k&32);return n&1?-(n+1>>>1):n>>>1},c(){return IX[s[i++]]}}};
 const N=o.n,M=o.m,X=new Float64Array(N),Y=new Float64Array(N),a=rd(o.k);let x=0,y=0;for(let i=0;i<N;i++){x+=a.v();y+=a.v();X[i]=o.o[0]+o.s*x;Y[i]=o.o[1]+o.s*y}
 const e=rd(o.e),A=new Int32Array(M),B_=new Int32Array(M),T=new Float32Array(M),L=new Float32Array(M),F=new Uint8Array(M),G=new Array(M),uit=new Int32Array(N+1),SN=[100,75,60,48,35];let p=0;
 for(let m=0;m<M;m++){A[m]=p+=e.v();B_[m]=p+e.v();const f=F[m]=e.c(),n=e.v();x=Math.round((X[p]-o.o[0])/o.s);y=Math.round((Y[p]-o.o[1])/o.s);const g=[[X[p],Y[p]]];for(let q=0;q<n;q++){x+=e.v();y+=e.v();g.push([o.o[0]+o.s*x,o.o[1]+o.s*y])}g.push([X[B_[m]],Y[B_[m]]]);G[m]=g;
  let l=0;for(let q=1;q<g.length;q++)l+=Math.hypot(g[q][0]-g[q-1][0],g[q][1]-g[q-1][1]);l*=reen(Y[p]);L[m]=l;const k=f&7;T[m]=l/(f&8?50:SN[k])*3.6+(k>1?4:0);uit[A[m]]++;if(!(f&16))uit[B_[m]]++}
 let s=0;for(let i=0;i<=N;i++){const c=uit[i];uit[i]=s;s+=c}const na=new Int32Array(s),vul=uit.slice(),ok=new Uint8Array(N);
 for(let m=0;m<M;m++){na[vul[A[m]]++]=m;if(!(F[m]&16))na[vul[B_[m]]++]=~m;if((F[m]&7)>1&&!(F[m]&8))ok[A[m]]=ok[B_[m]]=1}
 return{N,X,Y,A,B:B_,T,L,F,G,uit,na,ok,pl:new Map(o.p.map(q=>[naam0(q[0]),q]))}}catch(e){delete netb[w];throw e}finally{wait()}})())}
function knoop(p){const x=rx(p[0]),y=ry(p[1]);let b=-1,m=1/0;for(let i=0;i<NET.N;i++)if(NET.ok[i]){const d=(NET.X[i]-x)**2+(NET.Y[i]-y)**2;if(d<m){m=d;b=i}}return Math.sqrt(m)*reen(y)<5000?b:-1}
// Snelste route met A*, van een van de punten in S naar een van de punten in Z. Een punt is een knoop {n} of een plek op een weg (zie vang).
// Geeft de wegen op volgorde: m vooruit, ~m achteruit, of een los stuk {g,f} aan het begin en eind.
function zoekr(S,Z){const{X,Y,A,B,T,F,G,uit,na,N}=NET,D=new Float64Array(N).fill(1/0),V=new Int32Array(N),H=[],af=new Uint8Array(N),begin_=new Map(),eind=new Map();
 const deel_=q=>{const g=G[q.m];let l=0,v=0;for(let i=1;i<g.length;i++){const d=Math.hypot(g[i][0]-g[i-1][0],g[i][1]-g[i-1][1]);if(i<q.i)v+=d;else if(i===q.i)v+=Math.hypot(q.x-g[i-1][0],q.y-g[i-1][1]);l+=d}return l?v/l:0},P=q=>[q.x,q.y];
 const zx=Z[0].n===undefined?Z[0].x:X[Z[0].n],zy=Z[0].n===undefined?Z[0].y:Y[Z[0].n],u=reen(zy),h=i=>Math.max(0,Math.hypot(X[i]-zx,Y[i]-zy)*u*.97-300)/100*3.6;
 const in_=(f,i)=>{let k=H.length;H.push([f,i]);while(k){const q=k-1>>1;if(H[q][0]<=f)break;H[k]=H[q];k=q}H[k]=[f,i]},pak=()=>{const r=H[0],l=H.pop();if(H.length){let k=0;for(;;){let c=2*k+1;if(c>=H.length)break;if(c+1<H.length&&H[c+1][0]<H[c][0])c++;if(H[c][0]>=l[0])break;H[k]=H[c];k=c}H[k]=l}return r};
 const zet=(n,c,g)=>{if(c<D[n]){D[n]=c;begin_.set(n,g);in_(c+h(n),n)}},naar_=(n,c,g)=>{const e=eind.get(n);if(!e||c<e.c)eind.set(n,{c,g})};let best=1/0,slot=-1,recht=null;
 for(const q of S){if(q.n!==undefined){zet(q.n,0,null);continue}const g=G[q.m],f=q.f=deel_(q),t=T[q.m],k=F[q.m];zet(B[q.m],(1-f)*t,{f:k,g:[P(q),...g.slice(q.i)]});if(!(k&16))zet(A[q.m],f*t,{f:k,g:[P(q),...g.slice(0,q.i).reverse()]})}
 for(const q of Z){if(q.n!==undefined){naar_(q.n,0,null);continue}const g=G[q.m],f=deel_(q),t=T[q.m],k=F[q.m];naar_(A[q.m],f*t,{f:k,g:[...g.slice(0,q.i),P(q)]});if(!(k&16))naar_(B[q.m],(1-f)*t,{f:k,g:[...g.slice(q.i).reverse(),P(q)]});
  // Begin en eind op hetzelfde stuk
  for(const p of S)if(p.m===q.m&&(p.f<=f||!(k&16))){const c=Math.abs(f-p.f)*t;if(c<best){best=c;recht={f:k,g:p.f<=f?[P(p),...g.slice(p.i,q.i),P(q)]:[P(p),...g.slice(q.i,p.i).reverse(),P(q)]}}}}
 while(H.length){const[f,i]=pak();if(f>=best)break;if(af[i])continue;af[i]=1;const z=eind.get(i);if(z&&D[i]+z.c<best){best=D[i]+z.c;slot=i;recht=null}
  for(let q=uit[i];q<uit[i+1];q++){const e=na[q],m=e<0?~e:e,j=e<0?A[m]:B[m],d=D[i]+T[m];if(d<D[j]){D[j]=d;V[j]=e;begin_.delete(j);in_(d+h(j),j)}}}
 if(recht)return[recht];if(slot<0)return null;const r=[];let i=slot;if(eind.get(i).g)r.push(eind.get(i).g);while(!begin_.has(i)){const e=V[i];r.push(e);i=e<0?B[~e]:A[e]}if(begin_.get(i))r.push(begin_.get(i));return r.reverse()}
// Zoekt het punt op een weg of spoor dat het dichtst bij p ligt. mx is de grootste afstand in meters, kl de kleinste soort weg die meetelt.
// Met alle=true: het beste punt op elke weg binnen die afstand.
function vang(N,p,mx,kl=7,alle=false){const x=rx(p[0]),y=ry(p[1]),u=reen(y),M=mx/u,R=Math.ceil(M/2048),cx=x>>11,cy=y>>11,best=new Map();let b=null;
 if(!N.ix){N.ix=new Map();N.G.forEach((g,m)=>{for(let i=1;i<g.length;i++){const a=g[i-1],c=g[i];for(let X=Math.min(a[0],c[0])>>11;X<=Math.max(a[0],c[0])>>11;X++)for(let Y=Math.min(a[1],c[1])>>11;Y<=Math.max(a[1],c[1])>>11;Y++){const k=X*16384+Y;let v=N.ix.get(k);if(!v)N.ix.set(k,v=[]);v.push(m,i)}}})}
 for(let r=0;r<=R;r++){if(b&&!alle&&b.d<(r-1)*2048)break;
  for(let i=-r;i<=r;i++)for(let j=-r;j<=r;j+=Math.abs(i)===r?1:2*r||1){const v=N.ix.get((cx+i)*16384+cy+j);if(!v)continue;
   for(let q=0;q<v.length;q+=2){const m=v[q];if((N.F[m]&7)>kl)continue;const a=N.G[m][v[q+1]-1],c=N.G[m][v[q+1]],dx=c[0]-a[0],dy=c[1]-a[1],t=Math.max(0,Math.min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy||1))),X=a[0]+t*dx,Y=a[1]+t*dy,d=Math.hypot(X-x,Y-y);
    if(d>M)continue;const o=()=>({m,i:v[q+1],x:X,y:Y,d,r:Math.atan2(dy,dx)});if(!b||d<b.d)b=o();if(alle){const w=best.get(m);if(!w||d<w.d)best.set(m,o())}}}}
 return alle?[...best.values()]:b}
// Punten waar een route mag beginnen of eindigen. Op een snelweg telt de overkant mee, op een station elk spoor.
function kand(N,p,st){if(wijze==='trein'){const b=vang(N,p,5000,0);return b?[b,...vang(N,p,Math.max(b.d*reen(b.y)+40,st?220:40),0,true).filter(q=>q.m!==b.m)]:[]}
 const b=vang(N,p,5000);if(!b)return[];return[b,...(N.F[b.m]&16?vang(N,[rlon(b.x),rlat(b.y)],70,7,true).filter(q=>q.m!==b.m&&(N.F[q.m]&15)===(N.F[b.m]&15)&&Math.cos(q.r-b.r)<-.5):[])]}
function baan(wegen){const l=[],S=[],P=[],G=new Map();let s=0;for(const e of wegen){const f=e.g?e.f:NET.F[e<0?~e:e],g=e.g?e.g:e<0?NET.G[~e].slice().reverse():NET.G[e];for(const p of g){const q=l[l.length-1];if(!q||q[0]!==p[0]||q[1]!==p[1]){l.push(p);S.push((f&7)===0)}}}
 const u=reen(l[0][1]);for(let i=1;i<l.length;i++){const a=l[i-1],b=l[i],d=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.max(1,Math.ceil(d*u/15)),r=Math.atan2(b[1]-a[1],b[0]-a[0]);for(let k=0;k<n;k++){const t=(k+.5)/n,x=a[0]+(b[0]-a[0])*t,y=a[1]+(b[1]-a[1])*t,c=(x>>7)+','+(y>>7);let v=G.get(c);if(!v)G.set(c,v=[]);v.push(P.length);P.push([x,y,r,(s+d*t)*u/1000,S[i]])}s+=d}
 return{l:l.map(p=>[rlon(p[0]),rlat(p[1])]),P,G,u,km:s*u/1000}}
// Zet km op de plek langs de route, of oneindig als het werk er niet op ligt.
// Een lijn telt als hij een stuk met de route meeloopt; een kruisende straat dus niet.
function langs(W,rt){const{P,G,u}=rt;
 const bij=(x,y,mx,r,een,gem)=>{const c=Math.ceil(mx/u/128);let b=null,m=mx/u;for(let i=-c;i<=c;i++)for(let j=-c;j<=c;j++)for(const k of G.get((x>>7)+i+','+((y>>7)+j))||[]){const p=P[k],d=Math.hypot(p[0]-x,p[1]-y);if(d>=m||gem&&p[4])continue;if(r!==null){const q=Math.cos(p[2]-r);if(een?q<.6:Math.abs(q)<.6)continue}m=d;b=p}return b};
 for(const d of W){d.km=1/0;const pr=d.i!==undefined,sp=!!d.lg;if(pr&&d.t!==(rt.ov?'ov':'weg'))continue;if(sp&&d.g===7)continue;
  // Een straat van de gemeente naast of boven een snelweg hoort niet bij een route over die snelweg
  const gem=rt.ov?false:pr?!!d.a:d.b.startsWith('Gemeente');
  if(!d.l){const p=bij(rx(d.c[0]),ry(d.c[1]),pr?(d.a?60:150):sp?300:25,null,false,gem);if(p)d.km=p[3];continue}
  // Rijkswaterstaat tekent lijnen in de rijrichting: werk aan de overkant telt dan niet mee
  const een=!pr&&!sp&&d.b.startsWith('Rijkswaterstaat'),mx=sp?70:pr?45:20,st=pr||sp?60:15;let tot=0,ok=0,eerst=1/0;
  // Spoor deelt vaak een kort stuk bij een station: een traject telt pas mee als je er een flink deel van rijdt, of als het een flink deel van je route is
  const spoor=()=>{if(tot&&(ok>.4*tot||ok>400*rt.km))d.km=Math.min(d.km,eerst)};
  for(const l of d.l){if(rt.ov){spoor();tot=ok=0;eerst=1/0}for(let i=1;i<l.length;i++){const ax=rx(l[i-1][0]),ay=ry(l[i-1][1]),bx=rx(l[i][0]),by=ry(l[i][1]),q=Math.hypot(bx-ax,by-ay)*u,n=Math.max(1,Math.ceil(q/st)),r=Math.atan2(by-ay,bx-ax);tot+=q;for(let k=0;k<n;k++){const t=(k+.5)/n,p=bij(ax+(bx-ax)*t,ay+(by-ay)*t,mx,r,een,gem);if(p){ok+=q/n;eerst=Math.min(eerst,p[3])}}}}
  if(rt.ov)spoor();else if(ok>=(pr?300:40)||ok>=.6*tot&&ok>8)d.km=eerst}}
const rs=t=>$('#rs').textContent=t,VELD=['van','via','naar'];
const rleeg=()=>{rm.forEach(m=>m.remove());rm=[];Object.values(pm).forEach(m=>m.remove());pm={};put('route',E);$('#rkn').hidden=true;rs('')};
function rstand(){if(hier.rt.ov){const n=SV.length,d=SV.filter(stil).length,p=vis.length;$('#rkn').hidden=false;rs(`Ongeveer ${Math.round(hier.rt.km)} km over het spoor. ${jaar||!AAN.sp?'Werk aan het spoor staat nu uit.':!SP?(sfout?'Het spoorwerk kon niet laden.':'Spoorwerk laden.'):n?`${n} keer spoorwerk op je route${d?n===1?', zonder treinen':(d===n?', steeds zonder treinen':`, waarvan ${d} keer zonder treinen`):''}.`:'Geen spoorwerk op je route in deze periode.'}${p?` Ook ${p===1?'ligt er 1 project':`liggen er ${p} projecten`} langs.`:''} Je trein kan anders rijden.`);return}
 const uit=jaar||!AAN.wg,n=WV.length,d=WV.filter(dicht).length,p=vis.length;$('#rkn').hidden=false;
 rs(`Ongeveer ${Math.round(hier.rt.km)} km. ${uit?'Wegwerk staat nu uit.':!WW&&!wfout?'Wegwerk laden.':wfout?'Het wegwerk kon niet laden.':n?`${n} keer wegwerk op je route${d?n===1?', met een weg of rijbaan dicht':`, waarvan ${d} keer weg of rijbaan dicht`:''}.`:'Geen wegwerk op je route in deze periode.'}${p?` Ook ${p===1?'ligt er 1 project':`liggen er ${p} projecten`} langs.`:''}`)}
const STN=new Map(GEO.stations.map(s=>[naam0(s[0]),s]));
const dichtst=(L,p)=>{let b=null,m=1/0;for(const s of L){const d=((s[1]-p[0])*.61)**2+(s[2]-p[1])**2;if(d<m){m=d;b=s}}return b};
// Station bij een getypte naam: Rotterdam wordt Rotterdam Centraal. Heeft een plaats geen station, dan het dichtstbijzijnde.
function stat(t,ook){const q=naam0(t).replace(/^station /,''),s=STN.get(q)||STN.get(q+' centraal');if(s||!ook)return s;const n=sugN(GEO.stations.map(s=>s[0]),q,1)[0];if(n&&naam0(n).startsWith(q))return STN.get(naam0(n));const c=PL.get(t.trim().toLowerCase());return c&&dichtst(GEO.stations,[c[1],c[2]])}
// Naam voor een punt dat op de kaart is gekozen
function noem(p,f){if(wijze==='trein'){const s=dichtst(GEO.stations,p);return'Spoor bij '+s[0]}const s=dichtst(NET.pl.values(),p);return((f&7)===0?'Snelweg bij ':'Weg bij ')+s[0]}
// Een veld is een plaatsnaam, een station, of een punt dat op de kaart is gekozen. Geeft de punten waar de route mag beginnen of eindigen.
function rplek(k){const i=$('#r'+k),t=i.value.trim();if(!t)return null;const v=rv[k];
 if(v&&v.t===t){const K=kand(NET,v.p);if(K.length&&v.w!==wijze){v.p=[rlon(K[0].x),rlat(K[0].y)];v.w=wijze;i.value=v.t=noem(v.p,NET.F[K[0].m])}return{p:v.p,K}}
 if(wijze==='trein'){const s=stat(t,true);if(!s)return undefined;i.value=s[0];const p=[s[1],s[2]];return{p,K:kand(NET,p,true)}}
 const q=naam0(t),s=/^station /.test(q)||!NET.pl.has(q)?stat(t):null,c=s||NET.pl.get(q)||[...NET.pl.values()].find(c=>naam0(c[0]).startsWith(q));if(!c)return undefined;i.value=s?'Station '+s[0]:c[0];const p=[c[1],c[2]],n=knoop(p);return{p,K:n<0?[]:[{n}]}}
async function route(){const b=$('#rgo');b.disabled=true;pikuit();document.querySelectorAll('#rf .sg ul').forEach(u=>u.hidden=true);try{const tr=wijze==='trein';
  try{NET=await net()}catch(e){if(hier)stop();rs(`Het ${tr?'spoornet':'wegennet'} kon niet laden. Probeer het opnieuw.`);return}
  const p=VELD.map(rplek),fout=t=>{if(hier)stop();rs(t)};
  for(const[i,n]of[[0,'Van'],[2,'Naar'],[1,'Via']])if(p[i]===undefined||!p[i]&&i!==1){fout(p[i]===undefined?`${tr?'Het station':'De plaats'} bij ${n} is niet gevonden. Kies een ander${tr?' station':'e plaats'} of een punt op de kaart.`:`Vul een ${tr?'station':'plaats'} in bij ${n}, of kies een punt op de kaart.`);$('#r'+VELD[i]).focus();return}
  const o=p.filter(Boolean),q=o.map(c=>c.p),K=o.map(c=>c.K);if(K.some(k=>!k.length)){fout(tr?'Bij een van deze plekken ligt geen spoor. Kies een ander punt.':'Bij een van deze plekken ligt geen grotere weg, of hij ligt op een eiland zonder brug. Kies een ander punt.');return}
  let w=[];for(let i=1;i<K.length;i++){const r=K[i][0].n!==undefined&&K[i][0].n===K[i-1][0].n?[]:zoekr(K[i-1],K[i]);if(!r){fout(tr?'Er is geen route over het spoor gevonden.':'Er is geen route over de weg gevonden, bijvoorbeeld omdat er een veerboot nodig is.');return}w=w.concat(r)}
  if(!w.length){fout('Het begin en eind liggen te dicht bij elkaar.');return}
  zetG(null);if(jaar){jaar=0;pauze()}if(hier)stop();{const t=tr?'ov':'weg';aanT(t)?zetT(t,true):zetS(t,true)}$('#zoek').value='';zetP();
  const rt=baan(w);rt.ov=tr;if(!(rt.km>.05)){fout('Het begin en eind liggen te dicht bij elkaar.');return}
  hier={p:q[0],rt};langs(DATA,rt);if(tr){if(SP)langs(SP,rt)}else if(WW)langs(WW,rt);Object.values(pm).forEach(m=>m.remove());pm={};wmax=30;
  if(map){blad(false);close();wlaag();put('route',fc([{type:'Feature',properties:{},geometry:{type:'LineString',coordinates:rt.l}}]));
   rm=q.map((c,i)=>{const e=document.createElement('div');e.className='rm';e.textContent=i===0?'A':i===q.length-1?'B':'·';return new maplibregl.Marker({element:e}).setLngLat(i===0?rt.l[0]:i===q.length-1?rt.l[rt.l.length-1]:c).addTo(map)});
   const x=rt.l.map(c=>c[0]),y=rt.l.map(c=>c[1]);go([[Math.min(...x),Math.min(...y)],[Math.max(...x),Math.max(...y)]]);moved()}
  if(!tr)laadW();draw();
  // Op een computer schuift het paneel door naar het werk op de route. Op een telefoon blijft de kaart in beeld.
  if(!small())$('#list').scrollIntoView({block:'start',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}finally{b.disabled=false}}
const zetP=()=>{$(wijze==='trein'?'#sper':'#wper').value=$('#rper').value};
function pikuit(){pik=null;if(vm){vm.remove();vm=null}$('#map').classList.remove('pik');document.querySelectorAll('[data-pik]').forEach(b=>b.setAttribute('aria-pressed','false'));if($('#load').dataset.pik){delete $('#load').dataset.pik;$('#load').hidden=!busy}}
$('#rf').onsubmit=e=>{e.preventDefault();route()};
$('#rf').addEventListener('focusin',()=>net().catch(()=>{}));
$('#rf').addEventListener('click',e=>{const b=e.target.closest('[data-pik]');if(!b||!map)return;const k=b.dataset.pik;if(pik===k)return pikuit();pikuit();close();pik=k;b.setAttribute('aria-pressed','true');$('#map').classList.add('pik');const l=$('#load');net().catch(()=>{});l.textContent=`${small()?'Tik':'Klik'} op een ${wijze==='trein'?'spoorlijn':'weg'}`;l.dataset.pik=1;l.hidden=false;blad(false)});
// Punt kiezen: het klikt vast op de dichtstbijzijnde weg of spoorlijn. Een stip loopt mee met de muis.
{let neer=null,bz=0;const m=$('#map'),bol=c=>{const e=document.createElement('div');e.className=c;return new maplibregl.Marker({element:e})};
 const pak=async e=>{const r=map.getContainer().getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top,c=map.unproject([x,y]),N=await net(),z=map.getZoom();
  // Ver uitgezoomd staan kleine wegen niet op de kaart, dus daar klikt een punt niet op vast
  const h=vang(N,[c.lng,c.lat],Math.min(20000,70*156543*Math.cos(c.lat*Math.PI/180)/2**(z+1)),wijze==='trein'?0:z<9?2:z<10.5?3:7);return h&&{p:[rlon(h.x),rlat(h.y)],f:N.F[h.m]}};
 m.addEventListener('pointermove',e=>{if(!pik||bz||e.pointerType==='touch')return;bz=1;requestAnimationFrame(async()=>{try{const h=await pak(e);if(!pik)return;if(!h){if(vm){vm.remove();vm=null}return}if(vm)vm.setLngLat(h.p);else vm=bol('vang').setLngLat(h.p).addTo(map)}catch(x){}finally{bz=0}})});
 m.addEventListener('pointerdown',e=>neer=[e.clientX,e.clientY],true);
 m.addEventListener('click',async e=>{if(!pik||!neer||Math.hypot(e.clientX-neer[0],e.clientY-neer[1])>8)return;e.stopPropagation();e.preventDefault();const k=pik;let h;try{h=await pak(e)}catch(x){pikuit();rs('De lijnen konden niet laden. Probeer het opnieuw.');return}
  if(pik!==k)return;if(!h){$('#load').textContent=`${small()?'Tik':'Klik'} dichter bij een ${wijze==='trein'?'spoorlijn':'weg'}`;return}
  NET=await net();pikuit();const t=noem(h.p,h.f);rv[k]={p:h.p,t,w:wijze};$('#r'+k).value=t;if(pm[k])pm[k].remove();pm[k]=bol('vang').setLngLat(h.p).addTo(map);
  if($('#rvan').value.trim()&&$('#rnaar').value.trim())route();else{const n=k==='van'?'naar':'van';rs(`Punt gekozen: ${t}. Kies nu ook ${n==='naar'?'waar je naartoe gaat':'waar je vertrekt'}.`);blad(true);if(small())$('#rk').scrollIntoView({block:'start'});$('#r'+n).focus({preventScroll:true})}},true);
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&pik)pikuit()})}
$('#rper').onchange=()=>{if(hier&&hier.rt){zetP();if(!hier.rt.ov)laadW();draw()}};
for(const[i,w]of[['#wper','weg'],['#sper','trein']])$(i).addEventListener('change',()=>{if(wijze===w)$('#rper').value=$(i).value});
// Over de weg of met de trein. Staan de velden al ingevuld, dan komt de nieuwe route meteen.
$('#rwz').onclick=e=>{const b=e.target.closest('button');if(!b||b.dataset.w===wijze)return;pikuit();wijze=b.dataset.w;const t=wijze==='trein';$('#rwz').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));
 const a=$('#rper').querySelector('[value=alles]');a.hidden=a.disabled=!t;$('#rper').value=$(t?'#sper':'#wper').value;for(const k of['van','naar'])$('#r'+k).placeholder=t?'Station of punt op het spoor':'Plaats, station of punt op de kaart';
 net().catch(()=>{});if($('#rvan').value.trim()&&$('#rnaar').value.trim())route();else{if(hier&&hier.rt)stop();rs('')}};
$('#rlijst').onclick=()=>$('#list').scrollIntoView({block:'start'});$('#rwis').onclick=()=>{stop();VELD.forEach(k=>$('#r'+k).value='');rv={};$('#rvan').focus({preventScroll:true})};
$('#rom').onclick=()=>{const a=$('#rvan').value,b=rv.van;$('#rvan').value=$('#rnaar').value;rv.van=rv.naar;$('#rnaar').value=a;rv.naar=b;route()};

/* ---------- blijf op de hoogte: feeds van rss.py ---------- */
let FD=null,fa='';const fbasis=location.protocol==='file:'?ADRES:BASIS;
let fbez=null,fkeus='';const feeds=()=>FD?Promise.resolve():fbez||(fbez=haalF().finally(()=>fbez=null));
const haalF=async()=>{try{const r=await fetch(BASIS+'rss/lijst.json',{cache:'no-cache'});if(!r.ok)throw 0;const o=await r.json();FD=new Map([...o.gemeenten,...o.wegen].map(f=>[naam0(f[0]),f]))}catch(e){$('#fs').textContent='De feeds konden niet laden. Probeer het later opnieuw.'}};
async function volg(){await feeds();if(!FD)return;const t=$('#fz').value.trim(),f=FD.get(naam0(t))||FD.get(naam0(t).replace(/\s/g,''));$('#fu').hidden=!f;
 if(!f){$('#fs').textContent=t.length>1&&!document.activeElement.matches('#fz')?'Deze gemeente of weg is niet gevonden.':'Kies een gemeente of weg.';return}
 fa=fbasis+'rss/'+f[1];$('#fa').value=fa;
 // De maildienst haalt de feed zelf op, dus altijd het openbare adres
 $('#fm').href='https://feedrabbit.com/subscriptions/new?url='+encodeURIComponent(ADRES.replace(/\/?$/,'/')+'rss/'+f[1]);
 $('#fs').textContent=`${f[0]}: nu ${f[2]} keer lokaal wegwerk en ${f[3]} ${f[3]===1?'groot project':'grote projecten'}.`}
// Een gekozen gemeente staat meteen klaar om te volgen
$('#stv').onclick=()=>{$('#fz').value=$('#stv').dataset.n;tab('fk');volg();$('#fm').focus({preventScroll:true})};
async function volgK(n){fkeus=n;await feeds();if(fkeus===n&&FD&&FD.has(naam0(n))){$('#fz').value=n;volg()}}
$('#fz').addEventListener('focus',feeds);$('#fz').oninput=$('#fz').onchange=()=>{fkeus='';volg()};$('#fa').onfocus=e=>e.target.select();
$('#fk2').onclick=async()=>{try{await navigator.clipboard.writeText(fa);$('#fs').textContent='Het adres is gekopieerd. Plak het in je RSS-lezer.'}catch(e){$('#fa').focus();$('#fa').select()}};

sug('plaats',()=>GEO.steden.map(c=>c[0]),()=>{plaats(true);if(hier)blad(false)});
sug('fz',async()=>{await feeds();return FD?[...FD.values()].map(f=>f[0]):[]},()=>{fkeus='';volg()});
VELD.forEach(k=>sug('r'+k,async()=>wijze==='trein'?GEO.stations.map(s=>s[0]):[...[...(await net()).pl.values()].map(p=>p[0]),...GEO.stations.map(s=>'Station '+s[0])],0,n=>wijze==='trein'||n.startsWith('Station ')?'trein':'pin'));

/* ---------- licht en donker ---------- */
const thK=()=>{const d=dark();$('#th span').textContent=d?'Licht':'Donker';$('#th use').setAttribute('href',d?'#i-zon':'#i-maan');$('#th').setAttribute('aria-label',d?'Lichte weergave':'Donkere weergave')};thK();mq.addEventListener('change',thK);
$('#th').onclick=()=>{const t=dark()?'light':'dark';document.documentElement.dataset.theme=t;try{localStorage.setItem('thema',t)}catch(e){}thK()};

/* ---------- export naar CSV: alleen op aanvraag ---------- */
// Vul hier een openbaar contactadres of formulier in (https://... of mailto:...). Leeg = aanvragen kan nog niet.
const AANVRAAG='';
$('#cs').onclick=()=>{const Z=zicht(),p=shown.filter(Z).length,sw=SV.filter(Z).length,w=hier||map&&map.getZoom()>=WZ?WV.filter(Z).length:0;
 $('#csn').textContent=`Je huidige weergave: ${p} ${p===1?'groot project':'grote projecten'}${sw?`, ${sw} keer spoorwerk`:''}${w?` en ${w} keer lokaal wegwerk`:''}.`;$('#csa').innerHTML=AANVRAAG?`<a href="${esc(AANVRAAG)}" target="_blank" rel="noopener">Vraag de export aan</a>`:'Aanvragen kan binnenkort.';$('#csvd').showModal()};
$('#cx').onclick=()=>$('#csvd').close();$('#csvd').onclick=e=>{if(e.target===e.currentTarget)e.currentTarget.close()};

/* ---------- start ---------- */
const NL=[[3.3,50.72],[7.25,53.58]],inS=s=>{const b=map.getBounds(),x=STEDEN[s].box;return b.getWest()<x[2]&&b.getEast()>x[0]&&b.getSouth()<x[3]&&b.getNorth()>x[1]};
$('#ngem').textContent=STAD.length;
// Laat rechts ruimte voor de knoppen
const home=()=>map.fitBounds(NL,{padding:{left:6,top:6,bottom:6,right:small()?6:$('#rb').offsetWidth+22},animate:false});
// Op een telefoon is heel Nederland te druk: begin bij de laatst gekozen plaats, of bij Utrecht
const GEB='Utrecht',onthoud=n=>{if(small())try{localStorage.setItem('gebied',n)}catch(e){}},begin=()=>{if(!small()||location.hash)return home();let n='';try{n=localStorage.getItem('gebied')||''}catch(e){}
 const c=PL.get(n.toLowerCase())||PL.get(GEB.toLowerCase());c?map.jumpTo({center:[c[1],c[2]],zoom:LZ+1}):home()};
const go=(b,o)=>map.fitBounds(b,{padding:small()?40:90,animate:false,...o});
function moved(){if(hier||map.getZoom()>=WZ)laadW();wstand();const z=map.getZoom(),a=inS('Amsterdam'),l=z>=LZ?STAD.filter(inS):[],m=map.getCenter();
 // Een stadsknop is ingedrukt als het midden van de kaart in die stad ligt
 // Gebieden van buurgemeenten overlappen: alleen de dichtstbijzijnde licht op
 const af=s=>{const x=STEDEN[s].beeld;return Math.hypot((m.lng-(x[0]+x[2])/2)*.61,m.lat-(x[1]+x[3])/2)},hierin=z<LZ?[]:STAD.filter(s=>{const x=STEDEN[s].box;return m.lng>x[0]&&m.lng<x[2]&&m.lat>x[1]&&m.lat<x[3]}).sort((a,b)=>af(a)-af(b));
 const sg=hier?(hier.n&&FD&&FD.has(naam0(hier.n))?hier.n:''):hierin[0]||'';hierN=hierin[0]||'';$('#stadb').hidden=!sg;$('#sth').hidden=!!hier;$('#stv').textContent=sg?'Krijg updates over '+sg:'';$('#stv').dataset.n=sg;
 $('#gebs').hidden=!small()||!!hier||!hierN;$('#gebs').textContent=hierN?`Je ziet nu ${hierN} en omgeving.`:'';
 if(a&&z>=(vt?12.3:9.3))amsterdam();if(a&&z>=13.3)huizen();if(l.join()!==[...lok].join()){lok=new Set(l);draw()}else lijst()}
async function start(){
 if(!window.maplibregl){$('#load').hidden=false;$('#load').textContent='De kaart kon niet laden. De lijst werkt wel.';draw();return}
 draw();wait('Kaart laden');try{const p=await pack('n0');have=new Set(p.h.p);maplibregl.addProtocol('nl',tile);vt=true}catch(e){vt=false}wait();
 try{map=new maplibregl.Map({container:'map',style:style(),bounds:NL,fitBoundsOptions:{padding:6},minZoom:5,maxZoom:18,maxBounds:[[-6,49.2],[12,55.2]],attributionControl:false,dragRotate:false,pitchWithRotate:false,touchPitch:false,fadeDuration:120})}
 catch(e){map=null;$('#load').hidden=false;$('#load').textContent='Deze browser kan de kaart niet tekenen. De lijst werkt wel.';draw();return}
 map.touchZoomRotate.disableRotation();map.keyboard.disableRotation();window.kaart=map;
 // De kaart rekent met het vrije deel naast het paneel
 const ruim=()=>map.setPadding({left:rand(),top:0,right:0,bottom:0});ruim();begin();
 map.getCanvas().setAttribute('aria-label','Kaart met werk aan weg en spoor');
 DATA.forEach(d=>{const el=d.el=document.createElement('div');el.innerHTML=mk(d);el.tabIndex=0;el.setAttribute('role','button');el.setAttribute('aria-label',(d.r?d.r+' ':'')+d.n);
  d.m=new maplibregl.Marker({element:el}).setLngLat(d.c);el.setAttribute('aria-label',(d.r?d.r+' ':'')+d.n);
  el.onclick=e=>{e.stopPropagation();$('#tip').hidden=true;open(d)};el.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();e.stopPropagation();open(d)}};
  el.onmouseenter=()=>{const t=$('#tip'),m=$('#mapw').getBoundingClientRect(),r=el.getBoundingClientRect();t.textContent=(d.r?d.r+' ':'')+d.n;t.hidden=false;t.style.left=Math.max(rand()+4,Math.min(m.width-t.offsetWidth-4,r.left-m.left+r.width/2-t.offsetWidth/2))+'px';t.style.top=Math.max(4,r.top-m.top-t.offsetHeight-5)+'px'};el.onmouseleave=()=>$('#tip').hidden=true});
 map.on('zoomend',()=>{moved();spread()});map.on('moveend',moved);map.on('movestart',e=>{if(e.originalEvent)vast=false});
 for(const s of['pointerdown','keydown','input','change'])document.addEventListener(s,e=>{if(!e.target.closest||!e.target.closest('#list,.maplibregl-popup'))vast=false},true);
 map.on('movestart',()=>$('#tip').hidden=true);
 const PL_=['stip','lijn','lijng','lijnft','lokaal','lokaalg','lokaalft',...OVB.flatMap(b=>['lijnt-'+b,'lokaalt-'+b])];
 for(const l of PL_){map.on('mouseenter',l,()=>map.getCanvas().style.cursor='pointer');map.on('mouseleave',l,()=>map.getCanvas().style.cursor='')}
 // Klik op een lijn of wegwerk: ruim gebied, zodat het ook met een vinger lukt. Een project op dezelfde plek gaat voor.
 map.on('click',e=>{const{x,y}=e.point,s=small()?9:4,h=map.queryRenderedFeatures([[x-s,y-s],[x+s,y+s]],{layers:PL_});if(h.length){const d=DATA[h[0].properties.i];setTimeout(()=>open(d));return}
  const S=map.queryRenderedFeatures([[x-s,y-s],[x+s,y+s]],{layers:['sp','spl']});if(S.length){const Q=S.filter(q=>q.layer.id==='sp'),L=[...new Set((Q.length?Q:S).map(q=>q.properties.j))].map(j=>SP[j]);setTimeout(()=>openS(L,Q.length?L[0].c:e.lngLat));return}
  if(!WW)return;const r=small()?11:6,f=map.queryRenderedFeatures([[x-r,y-r],[x+r,y+r]],{layers:['ww','wwl']});if(!f.length)return;
  const v=d=>{const p=map.project(d.c);return Math.hypot(p.x-x,p.y-y)},P=f.filter(q=>q.layer.id==='ww'),L=[...new Set((P.length?P:f).map(q=>q.properties.j))].map(j=>WW[j]).sort((a,b)=>v(a)-v(b));setTimeout(()=>openW(L,P.length?L[0].c:e.lngLat))});
 for(const l of['ww','wwl','sp','spl']){map.on('mouseenter',l,()=>map.getCanvas().style.cursor='pointer');map.on('mouseleave',l,()=>map.getCanvas().style.cursor='')}
 map.on('styleimagemissing',e=>steken(e.id));
 map.on('style.load',()=>{for(const n in src)if(n!=='steden'&&src[n]!==E)map.getSource(n).setData(src[n]);wlaag();infra()});
 $('#zi').onclick=()=>map.zoomIn();$('#zo').onclick=()=>map.zoomOut();
 $('#sth').onclick=()=>{blad(false);zetG(null);if(hier)stop();close();home()};
 $('#zr').onclick=e=>{const b=e.target.closest('button');if(!b)return;$('#zr').hidden=true;
  if(b.dataset.p){zetG(null);if(hier)stop();close();const n=b.dataset.p;volgK(n);onthoud(n);const s=STEDEN[n],c=GEO.steden.find(c=>c[0]===n);$('#zoek').value='';c?map.jumpTo({center:[c[1],c[2]],zoom:LZ+1.2}):go([s.beeld.slice(0,2),s.beeld.slice(2)],{padding:4});draw();moved();return}
  naar(DATA[b.dataset.i])};
 const naar=(d,w)=>{blad(false);if(w)zetA(w==='s'?'sp':'wg',true);if(!w&&!vis.includes(d)){zetA('pr',true);zetT(d.t,true);$('#prov').value=$('#soort').value='';B.forEach(x=>on.add(x[0]));if(hier)stop();if(jaar&&!loopt(d)){jaar=0;pauze()}draw()}
  close();
  if(d.l){const p=d.l.flat(),x=p.map(c=>c[0]),y=p.map(c=>c[1]);go([[Math.min(...x),Math.min(...y)],[Math.max(...x),Math.max(...y)]],{maxZoom:w==='s'?12:w?15.5:d.a?14.5:11.5})}else map.jumpTo({center:d.c,zoom:w==='s'?11:w?15.5:d.a?14.5:11});
  if(!w&&d.a&&map.getZoom()<LZ)map.jumpTo({center:d.c,zoom:LZ+.2});
  moved();w==='s'?openS([d]):w?openW([d]):open(d)};
 $('#list').onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.spring){naarW(b.dataset.spring);return}
  if(b.dataset.smeer){vast=false;salles=true;lijst(true);document.querySelectorAll('#list [data-s]')[SK]?.focus({preventScroll:true});return}
  if('alles' in b.dataset){alles=!!b.dataset.alles;vast=false;lijst(true);if(!alles)$('#list').scrollIntoView({block:'start'});const e=document.querySelector(alles?'#list [data-i]':'#list [data-alles]');e&&e.focus({preventScroll:true});kijk();return}
  if(b.dataset.meer){vast=false;const n=document.querySelectorAll('#list [data-w]').length;wmax+=30;draw();document.querySelectorAll('#list [data-w]')[n]?.focus();return}
  // Wie de lijst doorloopt houdt hem, ook al springt de kaart naar een project
  vast=!hier;
  if(b.dataset.s!==undefined){naar(SP[b.dataset.s],'s');return}
  const w=b.dataset.w!==undefined,d=w?WW[b.dataset.w]:DATA[b.dataset.i];naar(d,w)};
 // Een link met een project of wegwerk opent dat meteen, ook als je de url zelf aanpast
 const uitUrl=async()=>{const h=location.hash,m=/^#(project|wegwerk|spoorwerk|kaart|gemeente)=(.+)$/.exec(h);if(!m){zetG(null);close();return}
  if(m[1]==='gemeente'){const s=m[2].toLowerCase();if(!/^[a-z0-9-]+$/.test(s))return;let g;try{const r=await fetch(BASIS+'kaart/grens/'+s+'.json');if(!r.ok)throw 0;g=await r.json()}catch(e){return}if(location.hash!==h)return;
   GM=null;close();if(hier)stop();zetG({...g,s});const p=g.g.flat(2),x=p.map(c=>c[0]),y=p.map(c=>c[1]);go([[Math.min(...x),Math.min(...y)],[Math.max(...x),Math.max(...y)]],{padding:small()?{top:112,bottom:34,left:16,right:16}:{top:56,bottom:84,left:24,right:24}});url('');moved();return}
  if(m[1]==='project'){const d=DATA.find(d=>slug(d)===m[2].toLowerCase());if(d)naar(d);return}
  if(m[1]==='spoorwerk'){for(let i=0;i<100&&!SP&&!sfout;i++)await new Promise(r=>setTimeout(r,100));const d=(SP||[]).find(d=>d.id===m[2]);if(d&&location.hash===h){naar(d,'s');draw()}return}
  const c=m[2].split(',').map(Number);
  if(m[1]==='kaart'){if(c.length===4&&c.every(Number.isFinite)){zetG(null);close();go([c.slice(0,2),c.slice(2)],{padding:30});moved();url('')}return}
  if(c.length!==2||!c.every(Number.isFinite))return;
  close();zetA('wg',true);draw();map.jumpTo({center:c,zoom:15.5});laadW();for(let i=0;i<100&&!WW;i++)await new Promise(r=>setTimeout(r,100));if(!WW||location.hash&&location.hash!==h)return;const L=WW.filter(w=>w.c[0]===c[0]&&w.c[1]===c[1]);if(L.length)openW(L)};
 addEventListener('hashchange',uitUrl);
 const re=()=>map.setStyle(style(),{diff:false});mq.addEventListener('change',re);new MutationObserver(re).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
 let w=innerWidth;addEventListener('resize',()=>{if(innerWidth!==w){w=innerWidth;map.resize();ruim();if(!cur&&map.getZoom()<8)home()}});
 draw();moved();laadS();
 if(!vt){get('water.json','Kaart laden').then(g=>g&&put('water',g));get('snelwegen.json','Kaart laden').then(g=>g&&put('snel',g))}
 if(location.hash)uitUrl()}
// Ruimt op wat een eerdere proefversie met meldingen in de browser bewaarde
try{localStorage.removeItem('meldingen')}catch(e){}
start();

document.querySelectorAll('a[data-b]').forEach(a=>a.href=BASIS+a.dataset.b);

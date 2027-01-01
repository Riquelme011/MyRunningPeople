// Moja sezona, mapa trka i "Nađi mi trku". Sve radi u pregledaču, bez naloga i praćenja.
{
const sve=(s,k=document)=>[...k.querySelectorAll(s)],jedan=(s,k=document)=>k.querySelector(s);
const EN=document.documentElement.lang==='en',n=new Date(),iso=d=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`,danas=iso(n);
const za=x=>Math.round((Date.parse(x)-Date.parse(danas))/864e5),dana=d=>EN?`${d} ${d===1?'day':'days'}`:`${d} ${d%10===1&&d%100!==11?'dan':'dana'}`;
const kad=d=>d>1?(EN?`in ${d} days`:`još ${dana(d)}`):d===1?(EN?'tomorrow':'sutra'):EN?'today':'danas';
const el=(t,a={},...deca)=>{const e=document.createElement(t);for(const[k,v]of Object.entries(a))v!=null&&(k in e&&k!=='list'?e[k]=v:e.setAttribute(k,v));e.append(...deca.filter(x=>x!=null));return e};
const trkeUJednini=k=>EN?`${k} ${k===1?'race':'races'}`:`${k} ${k%10>1&&k%10<5&&(k%100<12||k%100>14)?'trke':'trka'}`;

// ---------- čuvanje
const KLJUC='mrp-sezona';let kes=null;
const moje=window.mojeTrke=()=>{if(kes)return kes;try{kes=JSON.parse(localStorage.getItem(KLJUC))||{}}catch{kes={}}return kes};
const upisi=o=>{kes=o;try{localStorage.setItem(KLJUC,JSON.stringify(o))}catch{}osvezi();dispatchEvent(new Event('mojetrke'))};
addEventListener('storage',e=>{if(e.key===KLJUC){kes=null;osvezi();dispatchEvent(new Event('mojetrke'))}});
const osvezi=()=>{const m=moje(),k=Object.keys(m).length;
 for(const b of sve('[data-srce]')){const da=!!m[b.dataset.srce];b.hidden=false;b.setAttribute('aria-pressed',da);const s=jedan('span',b);if(s)s.textContent=da?s.dataset.da:s.dataset.ne}
 for(const s of sve('.sacuvane span'))s.textContent=k||''};
document.addEventListener('click',e=>{const b=e.target.closest('[data-srce]');if(!b)return;const m={...moje()},id=b.dataset.srce;if(m[id])delete m[id];else m[id]={};upisi(m)});
osvezi();

// ---------- strana Moja sezona
const sez=jedan('.sezona');
if(sez)(async()=>{
 let T={};try{const r=await fetch(sez.dataset.izvor);if(!r.ok)throw 0;T=await r.json()}catch{jedan('.plan-trka',sez).textContent=EN?'The calendar could not be loaded. Please try again.':'Kalendar nije učitan. Pokušaj ponovo.';return}
 const kut=jedan('.plan-trka',sez),por=jedan('.poruka',sez);
 // trke prenete iz drugog pregledača (npr. iz Instagrama u Safari)
 const dod=new URLSearchParams(location.search).get('dodaj');if(dod){const o={...moje()};for(const s of dod.split(',').slice(0,60))if(T[s])o[s]??={};history.replaceState(null,'',location.pathname);upisi(o);setTimeout(()=>jedan('.slika-sezone')?.scrollIntoView(),300)}
 const deljen=()=>{const h=location.hash.match(/^#plan=([\w,-]+)/);return h?h[1].split(',').filter(x=>T[x]).slice(0,60):null};
 const razmak=(a,b)=>{const d=Math.round((Date.parse(b.datum)-Date.parse(a.kraj))/864e5),treba=a.duz?.some(x=>x==='maraton'||x==='ultra')?28:a.duz?.includes('polu')?14:0;
  if(d<=0)return EN?'These two races are on the same day.':'Ove dve trke su istog dana.';
  return d<treba?(EN?`Only ${dana(d)} between these races. Make sure you have time to recover.`:`Između ove dve trke je samo ${dana(d)}. Proveri da li stižeš da se oporaviš.`):null};
 const crtaj=()=>{const tudje=deljen(),m=moje();
  // podaci se osvežavaju iz kalendara, a prošle trke ostaju zapamćene
  if(!tudje){let menjano=false;const novo={...m};for(const s in novo)if(T[s]){const{ime,datum,kraj,tekst,mesto,put,slika,duz}=T[s];if(JSON.stringify(novo[s])!==JSON.stringify({ime,datum,kraj,tekst,mesto,put,slika,duz})){novo[s]={ime,datum,kraj,tekst,mesto,put,slika,duz};menjano=true}}if(menjano){kes=novo;try{localStorage.setItem(KLJUC,JSON.stringify(novo))}catch{}}}
  const lista=(tudje?tudje.map(s=>[s,T[s]]):Object.entries(moje())).filter(([,t])=>t.ime).sort((a,b)=>a[1].datum.localeCompare(b[1].datum));
  const pred=lista.filter(([,t])=>t.kraj>=danas),pros=lista.filter(([,t])=>t.kraj<danas);kut.replaceChildren();
  if(tudje)kut.append(el('div',{className:'deljen'},el('p',{textContent:EN?`Someone shared a plan with you: ${trkeUJednini(lista.length)}.`:`Neko ti je poslao plan: ${trkeUJednini(lista.length)}.`}),el('button',{type:'button',className:'dugme',textContent:EN?'Add to my season':'Dodaj u moju sezonu',onclick:()=>{const o={...moje()};for(const[s]of lista)o[s]??={};history.replaceState(null,'',location.pathname);upisi(o);crtaj()}}),el('button',{type:'button',className:'dugme obris',textContent:EN?'Show mine':'Prikaži moju',onclick:()=>{history.replaceState(null,'',location.pathname);crtaj()}})));
  if(pred.length){const[,t]=pred[0],d=Math.max(0,za(t.datum));kut.append(el('div',{className:'sledeca'},el('b',{textContent:d||(EN?'Today':'Danas')}),el('p',{},el('span',{textContent:d?(EN?`${d===1?'day':'days'} to`:`${d%10===1&&d%100!==11?'dan':'dana'} do starta:`):(EN?'you run':'trčiš')}),el('strong',{textContent:t.ime}))))}
  const red=([s,t],stara)=>el('li',{},t.slika?el('img',{src:t.slika,alt:'',width:96,height:77,loading:'lazy'}):null,el('div',{},T[s]?el('a',{href:t.put,textContent:t.ime}):el('strong',{textContent:t.ime}),el('small',{textContent:`${t.tekst} ${t.mesto}`.replace(/(\d{4}) /,'$1, ')})),el('span',{className:'kad',textContent:stara?(EN?'done':'istrčano'):kad(Math.max(0,za(t.datum)))}),tudje?null:el('button',{type:'button',className:'ukloni',textContent:EN?'Remove':'Ukloni','aria-label':(EN?'Remove: ':'Ukloni: ')+t.ime,onclick:()=>{const o={...moje()};delete o[s];upisi(o);crtaj()}}));
  if(pred.length){const ul=el('ol',{className:'moje'});pred.forEach((x,i)=>{if(i){const w=razmak(pred[i-1][1],x[1]);if(w)ul.append(el('li',{className:'upoz',textContent:w}))}ul.append(red(x))});kut.append(ul)}
  if(pros.length)kut.append(el('h2',{textContent:EN?'Already run':'Istrčano'}),el('ol',{className:'moje stare'},...pros.reverse().map(x=>red(x,true))));
  jedan('.bez',sez).hidden=lista.length>0;jedan('.akcije',sez).hidden=!pred.length||!!tudje;sez.pred=tudje?[]:pred;sez.trke=T;sez.dispatchEvent(new Event('nacrtano'))};
 crtaj();addEventListener('hashchange',crtaj);addEventListener('storage',crtaj);
 jedan('.akcije',sez).addEventListener('click',async e=>{const a=e.target.dataset?.a;if(!a)return;const p=sez.pred;
  if(a==='podeli'){const url=`${location.origin}${location.pathname}#plan=${p.map(([s])=>s).join(',')}`,title=EN?'My race season':'Moja trkačka sezona';
   if(navigator.share&&matchMedia('(pointer:coarse)').matches){try{await navigator.share({title,url})}catch{}return}
   try{await navigator.clipboard.writeText(url);por.textContent=EN?'Link copied. Paste it into a message.':'Link je kopiran. Nalepi ga u poruku.'}catch{por.replaceChildren(el('input',{readOnly:true,value:url,'aria-label':'Link'}))}}
  else{const c=x=>x.replace(/([,;\\])/g,'\\$1'),posle=x=>{const d=new Date(x+'T12:00Z');d.setUTCDate(d.getUTCDate()+1);return d.toISOString().slice(0,10).replace(/-/g,'')};
   const t=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//My Running People//Sezona//SR',...p.flatMap(([s,t])=>['BEGIN:VEVENT',`UID:${s}@trke`,`DTSTAMP:${danas.replace(/-/g,'')}T000000Z`,`DTSTART;VALUE=DATE:${t.datum.replace(/-/g,'')}`,`DTEND;VALUE=DATE:${posle(t.kraj)}`,`SUMMARY:${c(t.ime)}`,`LOCATION:${c(t.mesto)}`,`URL:${location.origin}${t.put}`,'END:VEVENT']),'END:VCALENDAR',''].join('\r\n');
   const u=URL.createObjectURL(new Blob([t],{type:'text/calendar'}));el('a',{href:u,download:EN?'my-season.ics':'moja-sezona.ics'}).click();setTimeout(()=>URL.revokeObjectURL(u),5000)}})
})();

// ---------- nađi mi trku
const lista=jedan('.kal.lista');
const kartica=r=>{const d=r.dataset,a=jedan('.sta a',r),img=jedan('.broj img',r);return el('article',{className:'predlog'},img?el('img',{src:img.getAttribute('src'),alt:'',width:96,height:77}):null,el('div',{},el('a',{href:a.getAttribute('href'),textContent:a.textContent}),el('small',{textContent:`${d.grad}, ${jedan('.duz',r).textContent.trim().replace(/\s+km/g,' km').replace(/km\s*(?=\S)/g,'km, ')}`}),el('small',{textContent:`${kad(Math.max(0,za(d.datum)))}${+d.km>=10?(EN?`, ${d.km} km from Belgrade`:`, ${d.km} km od Beograda`):''}`})),el('button',{type:'button',className:'srce','aria-pressed':'false','aria-label':(EN?'Save: ':'Sačuvaj: ')+a.textContent,'data-srce':d.id,innerHTML:'<svg aria-hidden="true"><use href="#i-srce"/></svg>'}))};
const nf=jedan('.nadji form');
if(nf&&lista)nf.addEventListener('submit',e=>{e.preventDefault();const f=new FormData(nf),k=f.get('kada'),ko=f.get('koliko'),da=f.get('daleko'),kut=jedan('.predlozi');
 const M={prolece:[3,4,5],leto:[6,7,8],jesen:[9,10,11]};
 const s=sve('.trka',lista).filter(r=>za(r.dataset.datum)>=7&&!r.dataset.ceka),duz=r=>ko==='trail'?r.dataset.vrsta==='trail':r.dataset.vrsta!=='trail'&&r.dataset.duz.split(' ').includes(ko),vr=r=>!k||(k==='3'?za(r.dataset.datum)<=92:M[k].includes(+r.dataset.datum.slice(5,7))),bl=r=>!da||(r.dataset.km!==''&&+r.dataset.km<=+da);
 const uzmi=(l,vec=[])=>{const g=new Set(vec.map(r=>r.dataset.grad)),o=[];for(const r of l)if(!vec.includes(r)&&!g.has(r.dataset.grad)&&o.length+vec.length<3){g.add(r.dataset.grad);o.push(r)}return o};
 const tacno=uzmi(s.filter(r=>duz(r)&&vr(r)&&bl(r))),blizu=uzmi(s.filter(r=>duz(r)&&(vr(r)||bl(r))).sort((a,b)=>(vr(b)-vr(a))||a.dataset.datum.localeCompare(b.dataset.datum)),tacno);
 kut.replaceChildren();
 if(tacno.length)kut.append(el('div',{className:'grupa'},...tacno.map(kartica)));
 if(blizu.length)kut.append(el('p',{textContent:tacno.length?(EN?'Close, but further away or at another time:':'Blizu toga, ali malo dalje ili u drugo vreme:'):(EN?'Nothing fits exactly. These come closest:':'Ništa se ne poklapa potpuno. Ovo je najbliže:')}),el('div',{className:'grupa'},...blizu.map(kartica)));
 if(!tacno.length&&!blizu.length)kut.append(el('p',{textContent:EN?'No such race in the calendar yet. Try another distance.':'Takve trke još nema u kalendaru. Probaj drugu dužinu.'}));osvezi()});

// ---------- mapa
const mapa=jedan('.mapa');
if(mapa&&lista){const NS='http://www.w3.org/2000/svg',plat=jedan('.platno',mapa),iz=jedan('.izabrano',mapa),dug=sve('[data-prikaz]'),pocetak=iz.innerHTML;let svg,g,v,izabran='',prosla='';
 const X=o=>(o+180)/360*1000,Y=a=>(.5-Math.log(Math.tan(Math.PI/4+a*Math.PI/360))/(2*Math.PI))*1000;
 const okvir=(z,j,i,s)=>({x:X(z),y:Y(s),w:X(i)-X(z),h:Y(j)-Y(s)}),P={srbija:okvir(18.6,42.1,23.2,46.3),azija:okvir(33,-10,146,54),afrika:okvir(-19,-36,53,38),severna:okvir(-162,8,-52,60),juzna:okvir(-84,-50,-33,13),okeanija:okvir(110,-46,160,-8),region:okvir(12.8,40.6,24.6,47.4),evropa:okvir(-12,35,33,61),svet:okvir(-162,-46,164,71)};
 const uklopi=b=>{const r=plat.clientWidth/plat.clientHeight;let{x,y,w,h}=b;if(w/h<r){x-=(h*r-w)/2;w=h*r}else{y-=(w/r-h)/2;h=w/r}return{x,y,w,h}};
 const naredne=()=>{iz.innerHTML=pocetak;iz.append(...sve('.trka',lista).filter(r=>!r.hidden).slice(0,4).map(kartica));osvezi()};
 const tacke=()=>{const m=new Map();for(const r of sve('.trka',lista))if(!r.hidden&&r.dataset.lat){const k=r.dataset.lat+','+r.dataset.lon;m.has(k)||m.set(k,{k,x:X(+r.dataset.lon),y:Y(+r.dataset.lat),grad:r.dataset.grad,r:[]});m.get(k).r.push(r)}return[...m.values()]};
 const prikazi=t=>{izabran=t.k;iz.replaceChildren(el('h3',{textContent:`${t.grad}: ${trkeUJednini(t.r.length)}`}),...t.r.map(kartica));osvezi();crtaj()};
 const crtaj=()=>{if(!svg||mapa.hidden)return;svg.setAttribute('viewBox',`${v.x} ${v.y} ${v.w} ${v.h}`);const px=v.w/plat.clientWidth;svg.style.setProperty('--px',px*1000);
  const grupe=[];for(const t of tacke().sort((a,b)=>b.r.length-a.r.length)){const q=grupe.find(q=>Math.hypot(q.x-t.x,q.y-t.y)<27*px);q?(q.t.push(t),q.br+=t.r.length):grupe.push({x:t.x,y:t.y,t:[t],br:t.r.length})}
  const zauzeto=grupe.map(q=>({x:(q.x-v.x)/px,y:(q.y-v.y)/px,p:q.br>1?14:8,v:q.br>1?13:8}));const fok=document.activeElement?.dataset?.k;g.replaceChildren();
  for(const q of grupe){if(q.x<v.x-v.w*.05||q.x>v.x+v.w*1.05||q.y<v.y-v.h*.05||q.y>v.y+v.h*1.05)continue;const vise=q.t.length>1,a=document.createElementNS(NS,'g');a.setAttribute('transform',`translate(${q.x} ${q.y}) scale(${px})`);a.setAttribute('class','tacka'+(q.t.some(t=>t.k===izabran)?' iz':''));a.setAttribute('tabindex',0);a.setAttribute('role','button');a.dataset.k=q.t[0].k;
   a.setAttribute('aria-label',vise?(EN?`${q.t.length} cities, ${trkeUJednini(q.br)}, zoom in`:`Gradova: ${q.t.length}, ${trkeUJednini(q.br)}, približi`):`${q.t[0].grad}, ${trkeUJednini(q.br)}`);
   const d=(ime,o,tekst)=>{const e=document.createElementNS(NS,ime);for(const k in o)e.setAttribute(k,o[k]);if(tekst!=null)e.textContent=tekst;a.append(e)};d('circle',{r:22,class:'meta'});d('circle',{r:vise?14:q.br>1?12:8});if(q.br>1)d('text',{y:5},q.br);if(v.w<210){const ime=q.t[0].grad+(vise?' +':''),pol=ime.length*3.7+4,cx=(q.x-v.x)/px,cy=(q.y-v.y)/px-(q.br>1?21:17);if(cx>pol&&cx<plat.clientWidth-pol&&cy>8&&!zauzeto.some(z=>Math.abs(z.x-cx)<z.p+pol&&Math.abs(z.y-cy)<z.v+8)){zauzeto.push({x:cx,y:cy,p:pol,v:8});d('text',{class:'ime',y:-(q.br>1?17:13)},ime)}}
   const otvori=()=>{if(!vise)return prikazi(q.t[0]);const xs=q.t.map(t=>t.x),ys=q.t.map(t=>t.y),x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys),s=Math.max(x1-x0,y1-y0,.6)*.6;v=uklopi({x:x0-s,y:y0-s,w:x1-x0+2*s,h:y1-y0+2*s});oznaci('');crtaj()};
   a.addEventListener('click',()=>{if(!vuca)otvori()});a.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();otvori()}});g.append(a)}
  if(fok)sve('.tacka',g).find(x=>x.dataset.k===fok)?.focus({preventScroll:true})};
 const oznaci=p=>{for(const b of sve('[data-pogled]',mapa))b.setAttribute('aria-pressed',b.dataset.pogled===p)};
 const pogled=p=>{v=uklopi(P[p]);oznaci(p);crtaj()};
 const zum=f=>{const w=Math.min(1000,Math.max(3,v.w*f)),h=w*v.h/v.w;v={x:v.x+(v.w-w)/2,y:v.y+(v.h-h)/2,w,h};oznaci('');crtaj()};
 let vuca=false,od=null;
 const otvoriMapu=async()=>{if(!svg){try{const r=await fetch('/mapa.svg');if(!r.ok)throw 0;plat.innerHTML=await r.text()}catch{plat.textContent=EN?'The map could not be loaded.':'Mapa nije učitana.';return}
   svg=jedan('svg',plat);svg.setAttribute('role','group');g=document.createElementNS(NS,'g');svg.append(g);
   svg.addEventListener('pointerdown',e=>{od={x:e.clientX,y:e.clientY,v:{...v}};vuca=false});
   addEventListener('pointermove',e=>{if(!od)return;const dx=e.clientX-od.x,dy=e.clientY-od.y;if(!vuca&&Math.hypot(dx,dy)<6)return;vuca=true;const px=v.w/plat.clientWidth;v={...v,x:od.v.x-dx*px,y:od.v.y-dy*px};oznaci('');crtaj()});
   for(const t of['pointerup','pointercancel'])addEventListener(t,()=>{od=null;setTimeout(()=>vuca=false,0)});
   new ResizeObserver(()=>{if(v&&!mapa.hidden&&plat.clientWidth){v=uklopi(v);crtaj()}}).observe(plat)}
  if(!izabran)naredne();const zona=mapa.parentElement.dataset.deo||'svet';v&&zona===prosla?crtaj():pogled(prosla=zona)};
 mapa.addEventListener('click',e=>{const b=e.target.closest('button');if(!svg||!b)return;if(b.dataset.pogled)pogled(b.dataset.pogled);if(b.dataset.zum)zum(+b.dataset.zum)});
 const kp='prikaz:'+location.pathname;for(const b of dug)b.addEventListener('click',()=>{const m=b.dataset.prikaz==='mapa';mapa.hidden=!m;lista.hidden=m;for(const d of dug)d.setAttribute('aria-pressed',d===b);window.zapamti?.(kp,m);if(m)otvoriMapu()});
 document.querySelector('.filteri').parentElement.addEventListener('filtrirano',()=>{izabran='';naredne();const zona=mapa.parentElement.dataset.deo||'svet';if(svg&&!mapa.hidden&&zona!==prosla)pogled(prosla=zona);else crtaj()});if(window.seti?.(kp))dug.find(b=>b.dataset.prikaz==='mapa')?.click()}

// ---------- prijava i odjava za nedeljni mejl
const PG=EN?{ime:'Please enter your name.',mejl:'That email address does not look right.',saglasnost:'Please tick the box to agree.',previse:'Too many attempts. Please wait a minute.',x:'It did not work this time. Please try again.'}:{ime:'Upiši ime i prezime.',mejl:'Mejl adresa nije ispravna.',saglasnost:'Štikliraj polje da pristaješ.',previse:'Previše pokušaja. Sačekaj minut.',x:'Nije uspelo. Pokušaj ponovo.'};
for(const f of sve('form.prijava,form.odjava')){const pr=f.matches('.prijava'),por=jedan('.poruka',f),d=jedan('button',f);
 if(!pr){const m=new URLSearchParams(location.search).get('m');if(m)f.mejl.value=m}
 f.addEventListener('submit',async e=>{e.preventDefault();const x=pr?{ime:f.ime.value,mejl:f.mejl.value,sajt:f.sajt.value,saglasnost:f.saglasnost.checked,jezik:EN?'en':'sr'}:{mejl:f.mejl.value};
  const lose=k=>{por.textContent=PG[k]||PG.x;por.className='poruka greska';f[k]?.focus?.()};
  if(pr&&x.ime.trim().length<2)return lose('ime');if(!/^\S+@\S+\.\S+$/.test(x.mejl.trim()))return lose('mejl');if(pr&&!x.saglasnost)return lose('saglasnost');
  d.disabled=true;por.className='poruka';por.textContent='';
  try{const r=await fetch(pr?'/api/prijava':'/api/odjava',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(x)}),o=await r.json().catch(()=>({}));if(!r.ok)return lose(o.greska);
   por.textContent=pr?(f.matches('[data-vodic]')?(EN?'Done, here is your guide.':'To je to, evo tvog vodiča.'):EN?'You are on the list. See you at the start!':'Na spisku si. Vidimo se na startu!'):(EN?'Done. If the address was on the list, it is now deleted.':'Gotovo. Ako je adresa bila na spisku, sada je obrisana.');f.reset();const v=jedan('.preuzmi',f);if(v){v.hidden=false;d.hidden=true;jedan('a',v).focus()}}catch{lose('x')}finally{d.disabled=false}})}
// ---------- rezervacija knjige „Lagano, a jako“
for(const f of sve('form.rezervacija')){const por=jedan('.poruka',f),d=jedan('button',f),ru=!!f.closest('[lang=ru]'),P=ru?{mejl:'Проверьте адрес электронной почты.',previse:'Слишком много попыток. Подождите минуту.',x:'Не получилось. Попробуйте ещё раз.'}:PG;
 f.addEventListener('submit',async e=>{e.preventDefault();const lose=k=>{por.textContent=P[k]||P.x;por.className='poruka ceo greska';if(k==='mejl')f.mejl.focus()},m=f.mejl.value.trim();if(!/^\S+@\S+\.\S+$/.test(m))return lose('mejl');
 d.disabled=true;por.className='poruka ceo';por.textContent='';try{const r=await fetch('/api/rezervacija',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({mejl:m,sajt:f.sajt.value,knjiga:f.knjiga.value})}),o=await r.json().catch(()=>({}));if(!r.ok)return lose(o.greska);f.reset();por.textContent=ru?'Готово. Мы напишем вам, когда книга выйдет.':EN?'Noted. We will email you once, when the book is out.':'Zapisano. Javljamo ti se jednom, kad knjiga izađe.'}catch{lose('x')}finally{d.disabled=false}})}
// ---------- javi mi kad izađe knjiga
for(const f of sve('form.knjiga')){const por=jedan('.poruka',f),d=jedan('button',f);f.addEventListener('submit',async e=>{e.preventDefault();const lose=k=>{por.textContent=PG[k]||PG.x;por.className='poruka greska';f[k]?.focus?.()},m=f.mejl.value.trim();if(!/^\S+@\S+\.\S+$/.test(m))return lose('mejl');
 d.disabled=true;por.className='poruka';por.textContent='';try{const r=await fetch('/api/knjiga',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({mejl:m,sajt:f.sajt.value,jezik:EN?'en':'sr'})}),o=await r.json().catch(()=>({}));if(!r.ok)return lose(o.greska);f.reset();por.textContent=EN?'Noted. You will hear from us once, when the book is out.':'Zapisano. Javljamo ti se jednom, kad knjiga izađe.'}catch{lose('x')}finally{d.disabled=false}})}
}

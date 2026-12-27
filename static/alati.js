{
const EN=document.documentElement.lang==='en',$=(s,k=document)=>k.querySelector(s),$$=(s,k=document)=>[...k.querySelectorAll(s)];
// ---------- kalkulator tempa
const f=$('#kalkulator');if(f){
 const T=EN?{km:'Kilometre',v:'Time',p:'Pace',s:'Speed',c:'Time at finish',d:'Distance',cilj:'Finish',kop:'Link copied',polu:'Half marathon',mar:'Marathon',i:'per km'}:{km:'Kilometar',v:'Vreme',p:'Tempo',s:'Brzina',c:'Vreme na cilju',d:'Dužina',cilj:'Cilj',kop:'Link je kopiran',polu:'Polumaraton',mar:'Maraton',i:'po km'};
 const vr=s=>{s=Math.round(s);const h=Math.floor(s/3600),m=Math.floor(s%3600/60),x=String(s%60).padStart(2,'0');return h?`${h}:${String(m).padStart(2,'0')}:${x}`:`${m}:${x}`};
 const br=(x,n=1)=>x.toFixed(n).replace(/\.0+$/,'').replace('.',EN?'.':',');const n=i=>{const x=parseInt(f[i].value,10);return x>0?x:0};
 const km=()=>{const x=parseFloat(f.km.value.replace(',','.'));return x>0&&x<=500?x:0};
 let glavni='vreme';
 const tabela=(gde,glava,redovi)=>{const t=document.createElement('table'),h=t.createTHead().insertRow();for(const g of glava){const e=document.createElement('th');e.textContent=g;h.append(e)}const b=t.createTBody();for(const r of redovi){const red=b.insertRow();r.forEach((x,i)=>{const e=document.createElement(i?'td':'th');e.textContent=x;red.append(e)})}$(gde).replaceChildren(t)};
 const upisiVreme=s=>{s=Math.round(s);f.h.value=Math.floor(s/3600);f.m.value=String(Math.floor(s%3600/60)).padStart(2,'0');f.s.value=String(s%60).padStart(2,'0')};
 const upisiTempo=p=>{p=Math.round(p);f.tm.value=Math.floor(p/60);f.ts.value=String(p%60).padStart(2,'0')};
 const racunaj=()=>{const k=km();for(const b of $$('[data-km]',f))b.setAttribute('aria-pressed',+b.dataset.km===k);
  let v=glavni==='vreme'?n('h')*3600+n('m')*60+n('s'):(n('tm')*60+n('ts'))*k;const p=k?v/k:0,ok=k&&v&&p>=100&&p<=1800;
  if(ok)glavni==='vreme'?upisiTempo(p):upisiVreme(v);
  for(const x of['#prolazi','#procene'])$(x).closest('section').hidden=!ok;$('.kalk-dugmad').hidden=!ok;const o=$('.ishod');o.replaceChildren();if(!ok)return;
  for(const[a,b]of[[T.c,vr(v)],[T.p,vr(p)+' /km'],[T.s,br(3600/p)+' km/h']]){const d=document.createElement('div'),x=document.createElement('b');x.textContent=b;d.append(a,x);o.append(d)}
  const kor=k<=12?1:5,t=[];for(let i=kor;i<k-.05;i+=kor)t.push([i+' km',vr(p*i)]);if(k>30){const i=t.findIndex(x=>x[0]==='25 km');t.splice(i,0,[T.polu,vr(p*21.0975)])}t.push([T.cilj,vr(v)]);tabela('#prolazi',[T.km,T.v],t);
  tabela('#procene',[T.d,T.v,T.p],[[5,'5 km'],[10,'10 km'],[21.0975,T.polu],[42.195,T.mar]].filter(x=>Math.abs(x[0]-k)>.2).map(([d,i])=>{const w=v*(d/k)**1.06;return[i,vr(w),vr(w/d)+' /km']}));
  history.replaceState(null,'',`?km=${k}&t=${Math.round(v)}`)};
 f.addEventListener('click',e=>{const b=e.target.closest('[data-km]');if(!b)return;f.km.value=br(+b.dataset.km,4).replace(/0+$/,m=>/[.,]/.test(br(+b.dataset.km,4))?'':m);racunaj()});
 f.addEventListener('input',e=>{const i=e.target.name;if(i==='tm'||i==='ts')glavni='tempo';else if(i!=='km')glavni='vreme';racunajBezPolja(i)});
 // polje u kom kucaš ne diramo dok kucaš
 function racunajBezPolja(){const a=document.activeElement,c=a?.value;racunaj();if(a&&f.contains(a)&&a.value!==c)a.value=c}
 f.addEventListener('submit',e=>e.preventDefault());
 $('#podeli').addEventListener('click',async e=>{const b=e.currentTarget,s=b.textContent;try{await navigator.clipboard.writeText(location.href);b.textContent=T.kop;setTimeout(()=>b.textContent=s,2000)}catch{prompt('',location.href)}});
 const q=new URLSearchParams(location.search),qk=parseFloat(q.get('km')),qt=parseInt(q.get('t'),10);
 f.km.value=String(qk>0&&qk<=500?qk:21.0975).replace('.',EN?'.':',');const k0=km();upisiVreme(qt>0&&qt<4e5?qt:k0*7200/21.0975);racunaj()}
// ---------- prijava trke
const g=$('#nova-trka');if(g){const por=$('.poruka',g),d=$('button',g);
 const G=EN?{naziv:'Please enter the race name.',datum:'Please choose a date from today up to two years ahead.',grad:'Please enter the town.',drzava:'Please choose a country.',duzine:'Please choose or enter at least one distance.',link:'Please enter a working link, for example https://my-race.com.',mejl:'That email address does not look right.',previse:'Too many attempts. Please wait a minute.',puno:'We have too many submissions right now. Please try again in a few days.',x:'It did not work this time. Please try again.',ok:'Thank you! We will check the race and add it to the calendar.'}
 :{naziv:'Upiši naziv trke.',datum:'Izaberi datum, od danas do dve godine unapred.',grad:'Upiši grad ili mesto.',drzava:'Izaberi državu.',duzine:'Izaberi ili upiši bar jednu dužinu.',link:'Upiši ispravan link, na primer https://moja-trka.rs.',mejl:'Mejl adresa nije ispravna.',previse:'Previše pokušaja. Sačekaj minut.',puno:'Trenutno imamo previše prijava. Pokušaj ponovo za nekoliko dana.',x:'Nije uspelo. Pokušaj ponovo.',ok:'Hvala! Pregledaćemo trku i dodati je u kalendar.'};
 g.datum.min=new Date().toLocaleDateString('sv');
 g.addEventListener('submit',async e=>{e.preventDefault();const lose=k=>{por.textContent=G[k]||G.x;por.className='poruka greska';(k==='duzine'?$('[name=d]',g):g[k])?.focus?.()};
  const x={};for(const i of['naziv','datum','vreme','grad','drzava','vrsta','start','link','mejl','sajt'])x[i]=g[i].value.trim();x.duzine=[...$$('[name=d]:checked',g).map(c=>c.value),g.duzine.value].join(' ');
  if(x.naziv.length<4)return lose('naziv');if(!x.datum||!g.datum.validity.valid)return lose('datum');if(x.grad.length<2)return lose('grad');if(!/\d/.test(x.duzine))return lose('duzine');if(!/\S\.\S/.test(x.link))return lose('link');
  d.disabled=true;por.className='poruka';por.textContent='';
  try{const r=await fetch('/api/trka',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(x)}),o=await r.json().catch(()=>({}));if(!r.ok)return lose(o.greska);por.textContent=G.ok;g.reset()}catch{lose('x')}finally{d.disabled=false}})}

// ---------- priča trkača: slike se smanje u pregledaču, a time nestaju i podaci o lokaciji
const p=$('#nova-prica');if(p){const por=$('.poruka',p),d=$('button.dugme',p),kut=$('#slike-izbor'),br=$('#broj-znakova');let slike=[];const SAV=['staza','start','smestaj','hrana','savet'],savetaIma=()=>SAV.filter(k=>p['s_'+k].value.trim().length>2).length;
 const G=EN?{naslov:'Please enter a title.',tekst:'Please write at least 300 characters, and at most 8,000.',ime:'Please tell us how to credit you.',instagram:'Please enter only your Instagram name, for example @myname.',mejl:'That email address does not look right.',saglasnost:'Please tick the box to agree.',fotke:'One of the photos could not be read. Remove it and try another.',velika:'One of the photos is too large.',cetiri:'You can add up to 4 photos.',previse:'Too many attempts. Please wait a minute.',puno:'We have too many stories waiting right now. Please try again in a few days.',x:'It did not work this time. Your text is still here, please try again.',ok:'Thank you! We will read your story. When it is published, we will email you the link and an image for your Story.',salje:'Sending…',ukloni:'Remove',trka:'Pick your race from the list, or click that it is not there.',grad:'Please enter the town.',drzava:'Please choose a country.',nadjena:(n,g,d)=>`Found: ${n}, ${g}. ${d?'Next date: '+d.split('-').reverse().map(Number).join('.')+'.':'We do not have the next date yet.'} Your story will be linked to it.`,nijedna:'It is none of these, add it',nema:'We do not have this race yet. Tell us the country and town, and it joins the calendar with your story.',ns:n=>`${n}: my experience`,zn:n=>`${n} of 8,000 characters${n<300&&savetaIma()<2?`, ${300-n} more to go, or fill in two tips above`:''}`}
 :{naslov:'Upiši naslov.',tekst:'Napiši bar 300 znakova, a najviše 8.000.',ime:'Upiši kako da te potpišemo.',instagram:'Upiši samo ime sa Instagrama, na primer @mojeime.',mejl:'Mejl adresa nije ispravna.',saglasnost:'Štikliraj polje da pristaješ.',fotke:'Jedna slika ne može da se pročita. Ukloni je i probaj drugu.',velika:'Jedna slika je prevelika.',cetiri:'Možeš da dodaš najviše 4 slike.',previse:'Previše pokušaja. Sačekaj minut.',puno:'Trenutno čeka previše priča. Pokušaj ponovo za nekoliko dana.',x:'Nije uspelo. Tekst je i dalje ovde, pokušaj ponovo.',ok:'Hvala! Pročitaćemo priču, a kad bude na sajtu, na mejl ti stižu link i slika za Story.',salje:'Šaljem…',ukloni:'Ukloni',trka:'Izaberi trku sa spiska, ili klikni da je nema.',grad:'Upiši grad.',drzava:'Izaberi državu.',nadjena:(n,g,d)=>`Nađena: ${n}, ${g}. ${d?'Sledeći datum: '+d.split('-').reverse().map(Number).join('.')+'.':'Sledeći datum još nemamo.'} Tvoja priča će biti povezana sa njom.`,nijedna:'Nije nijedna od ovih, dodaj je',nema:'Ovu trku još nemamo. Upiši državu i grad, pa ulazi u kalendar zajedno sa tvojom pričom.',ns:n=>`${n}: moje iskustvo`,zn:n=>`${n} od 8.000 znakova${n<300&&savetaIma()<2?`, još bar ${300-n}, ili popuni dva saveta gore`:''}`};
 const brojZ=()=>br.textContent=G.zn(p.tekst.value.trim().length);p.tekst.addEventListener('input',brojZ);brojZ();
 for(const k of SAV)p['s_'+k].addEventListener('input',brojZ);
 // trka: dok kuca, traži je u kalendaru; ako je nema, traži državu i grad da bi ušla
 const iz=$('#trka-izbor'),ts=$('#trka-stanje'),nt=$('#trka-nema'),OPSTE=['trka','trke','maraton','polumaraton','marathon','half','trail','run','race'],goli=t=>(t||'').toLowerCase().replace(/đ/g,'dj').normalize('NFD').replace(/[\u0300-\u036f]/g,'');let trke=null,izabrana=null,nova=false,dirao=false;
 p.naslov.addEventListener('input',()=>dirao=true);
 const ucitaj=async()=>trke||(trke=(await fetch('/price-trke.json').then(r=>r.json()).catch(()=>[])).map(t=>({...t,s:goli(t.n+' '+t.e+' '+t.g+' '+t.h),ime:EN&&t.e||t.n,mesto:EN?t.h:t.g}))),naslovi=n=>{if(!dirao&&n)p.naslov.value=G.ns(n.replace(/^\d+\. /,'').replace(/ 20\d\d\.?$/,'')).slice(0,90)};
 const uzmi=t=>{izabrana=t;nova=false;nt.hidden=true;iz.replaceChildren();p.trka.value=t.ime;p.grad.value=t.g;ts.textContent=G.nadjena(t.ime,t.mesto,t.d);ts.classList.add('ima');naslovi(t.ime)};
 const dodaj=()=>{izabrana=null;nova=true;nt.hidden=false;iz.replaceChildren();ts.textContent=G.nema;ts.classList.remove('ima');naslovi(p.trka.value.trim())};
 const trazi=async()=>{izabrana=null;ts.textContent='';ts.classList.remove('ima');const v=goli(p.trka.value).trim();if(v.length<3){nova=false;nt.hidden=true;return iz.replaceChildren()}await ucitaj();if(goli(p.trka.value).trim()!==v)return;
  const r=v.split(/[^a-z0-9]+/).filter(x=>x.length>1),bitne=r.filter(x=>!OPSTE.includes(x)),l=trke.map(t=>{const kor=bitne.filter(x=>t.s.includes(x.length>6?x.slice(0,5):x)).length;return{t,o:bitne.length&&!kor?0:kor*3+r.filter(x=>t.s.split(/[^a-z0-9]+/).includes(x)).length}}).filter(x=>x.o>=(bitne.length?Math.max(3,bitne.length*3-3):1)).sort((a,b)=>b.o-a.o||(b.t.d>'')-(a.t.d>'')||a.t.n.length-b.t.n.length).slice(0,6);
  if(!l.length)return v.length>4?dodaj():iz.replaceChildren();nova=false;nt.hidden=true;
  const b=(tekst,k,kl='')=>{const e=document.createElement('button');e.type='button';e.className=kl;e.textContent=tekst;e.onclick=k;return e};iz.replaceChildren(...l.map(({t})=>b(`${t.ime}, ${t.mesto}`,()=>uzmi(t))),b(G.nijedna,dodaj,'nije'))};
 p.trka.addEventListener('input',trazi);const q=new URLSearchParams(location.search),kd=/^(20\d\d)-(\d\d)$/.exec(q.get('kad')||'');if(kd){p.godina.value=kd[1];p.mesec.value=kd[2]}if(q.get('trka'))ucitaj().then(()=>{const t=trke.find(t=>t.k===q.get('trka'));if(t)uzmi(t)});else if(q.get('grad'))p.grad.value=q.get('grad').slice(0,60);
 const lose=k=>{por.textContent=G[k]||G.x;por.className='poruka greska';p[k]?.focus?.()};
 const smanji=async f=>{const b=await createImageBitmap(f,{imageOrientation:'from-image'}),k=Math.min(1,1600/Math.max(b.width,b.height)),c=document.createElement('canvas');c.width=Math.round(b.width*k);c.height=Math.round(b.height*k);c.getContext('2d').drawImage(b,0,0,c.width,c.height);
  for(const q of[.82,.7,.55,.4]){const x=await new Promise(r=>c.toBlob(r,'image/jpeg',q));if(x&&x.size<850000)return x}throw 0};
 const crtaj=()=>{kut.replaceChildren(...slike.map(s=>{const f=document.createElement('figure'),i=document.createElement('img'),b=document.createElement('button');i.src=s.url;i.alt='';b.type='button';b.textContent=G.ukloni;b.onclick=()=>{URL.revokeObjectURL(s.url);slike=slike.filter(x=>x!==s);crtaj()};f.append(i,b);return f}))};
 p.slike.addEventListener('change',async()=>{const f=[...p.slike.files];p.slike.value='';por.className='poruka';por.textContent='';for(const x of f){if(slike.length>=4){lose('cetiri');break}try{const b=await smanji(x);slike.push({blob:b,url:URL.createObjectURL(b)});crtaj()}catch{lose('fotke')}}});
 p.addEventListener('submit',async e=>{e.preventDefault();const x={};for(const i of['naslov','trka','grad','tekst','ime','instagram','mejl','sajt'])x[i]=p[i].value.trim();x.saglasnost=p.saglasnost.checked;
  if(x.trka&&!izabrana&&!nova)return lose('trka');if(nova&&x.trka){if(!p.drzava.value)return lose('drzava');if(x.grad.length<2)return lose('grad');x.nova={drzava:p.drzava.value,link:p.link.value.trim()}}
  x.trka_k=izabrana&&x.trka?izabrana.k:'';x.kad=p.godina.value?p.godina.value+(p.mesec.value?'-'+p.mesec.value:''):'';x.opet=p.opet.value;x.saveti={};for(const k of SAV)x.saveti[k]=p['s_'+k].value.trim();
  if(x.naslov.length<5)return lose('naslov');if(x.tekst.length<300&&!(x.trka&&savetaIma()>1))return lose('tekst');if(x.ime.length<2)return lose('ime');if(!/^\S+@\S+\.\S+$/.test(x.mejl))return lose('mejl');if(!x.saglasnost)return lose('saglasnost');
  d.disabled=true;por.className='poruka';por.textContent=G.salje;
  try{for(const s of slike)if(!s.id){const r=await fetch('/api/prica-slika',{method:'POST',headers:{'content-type':'image/jpeg'},body:s.blob}),o=await r.json().catch(()=>({}));if(!r.ok)return lose(o.greska);s.id=o.id}
   x.fotke=slike.map(s=>s.id);const r=await fetch('/api/prica',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(x)}),o=await r.json().catch(()=>({}));if(!r.ok)return lose(o.greska);
   p.reset();slike=[];izabrana=null;nova=false;dirao=false;nt.hidden=true;ts.textContent='';crtaj();brojZ();por.textContent=G.ok}catch{lose('x')}finally{d.disabled=false}})}

// ---------- prijava ekipe
const k=$('#nova-ekipa');if(k){const por=$('.poruka',k),d=$('button',k);
 const G=EN?{naziv:'Please enter the crew name.',grad:'Please enter the town.',drzava:'Please choose a country.',opis:'Please tell us a little more, at least 20 characters.',link:'Please enter a working link, for example your Instagram page.',mejl:'That email address does not look right.',previse:'Too many attempts. Please wait a minute.',puno:'We have too many submissions right now. Please try again in a few days.',x:'It did not work this time. Please try again.',ok:'Thank you! We will check the details and add your crew.'}
 :{naziv:'Upiši naziv ekipe.',grad:'Upiši grad ili mesto.',drzava:'Izaberi državu.',opis:'Napiši malo više, bar 20 znakova.',link:'Upiši ispravan link, na primer do Instagram strane.',mejl:'Mejl adresa nije ispravna.',previse:'Previše pokušaja. Sačekaj minut.',puno:'Trenutno imamo previše prijava. Pokušaj ponovo za nekoliko dana.',x:'Nije uspelo. Pokušaj ponovo.',ok:'Hvala! Pregledaćemo podatke i dodati ekipu.'};
 k.addEventListener('submit',async e=>{e.preventDefault();const lose=y=>{por.textContent=G[y]||G.x;por.className='poruka greska';k[y]?.focus?.()},x={};for(const i of['naziv','grad','drzava','opis','termini','link','mejl','sajt'])x[i]=k[i].value.trim();
  if(x.naziv.length<3)return lose('naziv');if(x.grad.length<2)return lose('grad');if(x.opis.length<20)return lose('opis');if(!/\S\.\S/.test(x.link))return lose('link');
  d.disabled=true;por.className='poruka';por.textContent='';try{const r=await fetch('/api/ekipa',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(x)}),o=await r.json().catch(()=>({}));if(!r.ok)return lose(o.greska);k.reset();por.textContent=G.ok}catch{lose('x')}finally{d.disabled=false}})}

// ---------- kako do trke (ista pravila kao kako_do_trke u sajt.py)
const pt=$('#put');if(pt){const P=JSON.parse(pt.dataset.put),s=$('#polazak'),r=Math.PI/180,KP='mrp-polazak';
 const crtaj=()=>{const o=s.selectedOptions[0].dataset,a=+o.lat*r,b=+o.lon*r,c=P.lat*r,e=P.lon*r,km=Math.round(12742*Math.asin(Math.sqrt(Math.sin((c-a)/2)**2+Math.cos(a)*Math.cos(c)*Math.sin((e-b)/2)**2)));
  const isti=km<15,prvo=P.uvek||P.ostrvo||km>=700,avion=prvo||km>=400&&o.kod!==P.kod;$('[data-km]',pt).textContent=km.toLocaleString(EN?'en':'sr-Latn');$('#put-savet').hidden=isti;$('#put-isti').hidden=!isti;
  const v=prvo?'avion':avion?'oba':'kopno';$$('[data-savet]',pt).forEach(x=>x.hidden=x.dataset.savet!==v);$('.nacini',pt).hidden=isti;$('.nacini',pt).classList.toggle('avion-prvi',prvo);
  $$('[data-nacin]',pt).forEach(x=>{const n=x.dataset.nacin;x.hidden=n==='letovi'||n==='automobil'?!avion:P.uvek;if(!P.adrese[n])return;const u=P.adrese[n].replace('{A}',encodeURIComponent(o.en)),m=P.partneri[n];x.href=m?m.replace('{url_kodiran}',encodeURIComponent(u)).replace('{url}',u):u});
  const k=$('[data-kolima]',pt);if(k)k.hidden=isti||P.uvek};
 try{const z=localStorage.getItem(KP);if(z&&[...s.options].some(o=>o.value===z)){s.value=z;crtaj()}}catch{}
 s.addEventListener('change',()=>{crtaj();try{localStorage.setItem(KP,s.value)}catch{}})}

// ---------- podeli trku i dopuni podatke
const pd=$('#podeli-trku');if(pd){pd.hidden=false;const n=pd.textContent;pd.addEventListener('click',async()=>{const u=pd.dataset.url||$('link[rel=canonical]').href;if(navigator.share&&matchMedia('(pointer:coarse)').matches)try{return await navigator.share({title:pd.dataset.naslov||$('h1').textContent,url:u})}catch(e){if(e.name==='AbortError')return}
 try{await navigator.clipboard.writeText(u);pd.textContent=EN?'Link copied':'Link je kopiran'}catch{prompt(EN?'Copy:':'Kopiraj:',u)}setTimeout(()=>pd.textContent=n,2000)})}
// slika za Story: sajt ne sme sam da otvori Instagram ili TikTok, ali telefon nudi izbor aplikacija sa već ubačenom slikom.
// Na telefonu se slika nikad ne skida sama. Ako pregledač ne ume da deli slike (npr. sajt otvoren unutar Instagrama), nudimo otvaranje u Safariju ili Chrome-u.
const UA=navigator.userAgent,IOS=/iPhone|iPad|iPod/.test(UA)||(/Macintosh/.test(UA)&&navigator.maxTouchPoints>1),ANDR=/Android/.test(UA);
for(const a of document.querySelectorAll('[data-story]')){let f=null,d=null,pao=0,mesto=null;const url=a.dataset.url||$('link[rel=canonical]').href;
 if(!IOS&&!ANDR&&!matchMedia('(pointer:coarse)').matches){a.textContent=EN?'Download the image':'Preuzmi sliku';continue}
 const kazi=(t,...dug)=>{if(!mesto){mesto=document.createElement('p');mesto.className='story-poruka';mesto.setAttribute('role','status');a.after(mesto)}mesto.replaceChildren(t);for(const [ime,adr,skini] of dug){const x=document.createElement('a');x.className='dugme obris';x.href=adr;x.textContent=ime;if(skini)x.download=a.download||'story.jpg';mesto.append(x)}};
 const izlaz=()=>{const s=location.href.replace(/^https?:\/\//,'');kazi(EN?'This browser cannot send the image to another app. Open the page in your phone\u2019s main browser and tap the same button.':'Ovaj pregledač ne ume da pošalje sliku drugoj aplikaciji. Otvori stranu u glavnom pregledaču telefona i klikni na isto dugme.',
  ...(IOS?[[EN?'Open in Safari':'Otvori u Safariju','x-safari-https://'+s]]:ANDR?[[EN?'Open in Chrome':'Otvori u Chrome-u',`intent://${s}#Intent;scheme=https;package=com.android.chrome;end`]]:[]),[EN?'Save the image instead':'Ipak sačuvaj sliku',a.href,1])};
 let ume=false;try{ume=!!navigator.share&&!!navigator.canShare&&navigator.canShare({files:[new File(['x'],'x.jpg',{type:'image/jpeg'})]})}catch{}
 const uzmi=()=>f||(f=fetch(a.href).then(r=>{if(!r.ok)throw 0;return r.blob()}).then(b=>d=new File([b],a.download||'story.jpg',{type:'image/jpeg'})).catch(()=>f=null));
 if(ume)new IntersectionObserver((x,o)=>{if(x.some(e=>e.isIntersecting)){uzmi();o.disconnect()}},{rootMargin:'900px'}).observe(a);
 a.addEventListener('click',async e=>{e.preventDefault();if(!ume)return izlaz();const jos=EN?'The image is ready. Tap once more.':'Slika je spremna. Klikni još jednom.';if(!d){kazi(EN?'Preparing the image…':'Pripremam sliku…');await uzmi();return kazi(d?jos:EN?'The image did not load. Please try again.':'Slika nije učitana. Probaj ponovo.')}
  const p=navigator.share({files:[d]});navigator.clipboard?.writeText(url).then(()=>kazi(EN?'Pick Instagram or TikTok. The link is copied, add it as a Link sticker.':'Izaberi Instagram ili TikTok. Link je kopiran, dodaj ga kao stiker „Link“.')).catch(()=>kazi(EN?'Pick Instagram or TikTok.':'Izaberi Instagram ili TikTok.'));
  try{await p}catch(x){if(x.name==='AbortError')return;++pao<2&&x.name==='NotAllowedError'?kazi(jos):izlaz()}})}
const dp=$('#dopuna');if(dp){const por=$('.poruka',dp),d=$('.dugme',dp);
 const G=EN?{prazno:'Please fill in at least one field.',vreme:'Please check the start time.',duzine:'Please enter distances as numbers, for example 5 / 10 / 21.1.',link:'Please enter a working link.',mejl:'That email address does not look right.',previse:'Too many attempts. Please wait a minute.',puno:'We have too many submissions right now. Please try again in a few days.',x:'It did not work this time. Please try again.',ok:'Thank you! We will check the details and update the race.'}
 :{prazno:'Popuni bar jedno polje.',vreme:'Proveri vreme starta.',duzine:'Upiši dužine brojevima, na primer 5 / 10 / 21,1.',link:'Upiši ispravan link.',mejl:'Mejl adresa nije ispravna.',previse:'Previše pokušaja. Sačekaj minut.',puno:'Trenutno imamo previše prijava. Pokušaj ponovo za nekoliko dana.',x:'Nije uspelo. Pokušaj ponovo.',ok:'Hvala! Proverićemo podatke i dopuniti trku.'};
 dp.addEventListener('submit',async e=>{e.preventDefault();const lose=y=>{por.textContent=G[y]||G.x;por.className='poruka greska';dp[y]?.focus?.()},x={trka:dp.dataset.trka};for(const i of['duzine','vreme','start','link','poruka','mejl','sajt'])x[i]=dp[i].value.trim();
  if(!x.duzine&&!x.vreme&&!x.start&&!x.link&&!x.poruka)return lose('prazno');
  d.disabled=true;por.className='poruka';por.textContent='';try{const r=await fetch('/api/dopuna',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(x)}),o=await r.json().catch(()=>({}));if(!r.ok)return lose(o.greska);dp.reset();por.textContent=G.ok}catch{lose('x')}finally{d.disabled=false}})}
}

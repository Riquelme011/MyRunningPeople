{
const sve=(s,k=document)=>[...k.querySelectorAll(s)];
const n=new Date(), danas=`${n.getFullYear()}-${String(n.getMonth()+1).padStart(2,'0')}-${String(n.getDate()).padStart(2,'0')}`;
const cisto=s=>s.toLowerCase().replace(/đ/g,'dj').normalize('NFD').replace(/[\u0300-\u036f]/g,'');
const EN=e=>e.closest('[lang]').lang==='en';
// odbrojavanje
for(const e of sve('[data-odbroj]')){const d=Math.round((Date.parse(e.dataset.odbroj)-Date.parse(danas))/864e5),en=EN(e);e.textContent=d>1?(en?`in ${d} days`:`još ${d} ${d%10===1&&d%100!==11?'dan':'dana'}`):d===1?(en?'tomorrow':'sutra'):d===0?(en?'today':'danas'):en?'under way or finished':'u toku ili održana'}
// naslovna: slike se smenjuju, a prelaz mišem preko trke odmah pokazuje njen grad
for(const n of sve('.naslovna')){const sl=sve('.slajd',n),tr=sve('a',n.nextElementSibling||n),dug=n.querySelector('.stani');if(!dug||tr.length!==sl.length)continue;
 let i=0,ide=!matchMedia('(prefers-reduced-motion:reduce)').matches,drzi=false;
 const idi=k=>{i=k;for(const l of[sl,tr])l.forEach((e,j)=>e.classList.toggle('vidi',j===k));const s=sl[(k+1)%sl.length].querySelector('img');s.loading='eager'};
 const natpis=()=>dug.textContent=ide?dug.dataset.stani:dug.dataset.pusti;dug.hidden=false;natpis();
 dug.addEventListener('click',()=>{ide=!ide;natpis()});
 tr.forEach((a,k)=>{for(const e of['pointerenter','focus'])a.addEventListener(e,()=>{drzi=true;idi(k)});for(const e of['pointerleave','blur'])a.addEventListener(e,()=>{drzi=false})});
 idi(0);setInterval(()=>{if(ide&&!drzi&&!document.hidden)idi((i+1)%sl.length)},6000)}
// filteri; izbor se pamti u kartici pregledača, pa povratak sa strane trke zatekne sve kako je bilo
const nazad=performance.getEntriesByType('navigation')[0]?.type==='back_forward';
window.zapamti=(k,x)=>{try{x===undefined?0:sessionStorage.setItem(k,JSON.stringify(x))}catch{}};window.seti=k=>{try{return JSON.parse(sessionStorage.getItem(k))}catch{return null}};
for(const f of sve('.filteri')){const kljuc='filteri:'+location.pathname,staro=seti(kljuc);
 const kut=f.parentElement,en=EN(f),lista=kut.querySelector('.lista'),redovi=sve('.trka',lista),prazno=kut.querySelector('.prazno'),q=f.elements;
 for(const r of redovi)r.t=cisto(r.dataset.tekst);const cip=sve('[data-brzo]',f),plus=(x)=>{const y=new Date(n);y.setDate(y.getDate()+x);return `${y.getFullYear()}-${String(y.getMonth()+1).padStart(2,'0')}-${String(y.getDate()).padStart(2,'0')}`},ned=plus((7-n.getDay())%7),sub=plus((7-n.getDay())%7-1);
 const BRZO={vikend:r=>r.dataset.datum<=ned&&r.dataset.kraj>=(sub<danas?danas:sub),km300:r=>r.dataset.km!==''&&+r.dataset.km<=300,km600:r=>r.dataset.km!==''&&+r.dataset.km<=600,prvi:r=>r.dataset.duz.split(' ').includes('polu')&&r.dataset.vrsta==='ulica'&&!r.dataset.ceka&&r.dataset.datum>=plus(84),moje:r=>(window.mojeTrke?.()||{})[r.dataset.id]};
 // deo sveta: svaka trka je u tačno jednom delu (Region je bez Srbije, Evropa bez Srbije i regiona); isti izbor važi za listu i mapu
 const delovi=sve('[data-izbor]',f);let deo='';
 const izaberi=x=>{deo=x;for(const b of delovi)b.setAttribute('aria-pressed',b.dataset.izbor===x);if(delovi.length)kut.dataset.deo=x};
 // bez filtera svaki mesec prvo pokazuje Srbiju i region; ostale trke otvara dugme na kraju meseca, a klik na Svet otvara sve
 let sveTrke=false,spremno=false;const otkriveni=new Set(),meseci=sve('.mesec',lista);
 const ponisti=kut.querySelector('.rezultat')&&document.createElement('button');if(ponisti){ponisti.type='button';ponisti.className='ponisti';ponisti.textContent=en?'Clear filters':'Poništi filtere';ponisti.hidden=true;kut.querySelector('.rezultat').after(ponisti);ponisti.addEventListener('click',()=>{prazno.querySelector('button').click();f.elements.tekst.focus({preventScroll:true})})}
 let sviDatumi=false;kut.querySelector('.svi-datumi')?.addEventListener('click',()=>{sviDatumi=true;primeni()});
 const primeni=()=>{const t=q.tekst.value,d=q.duz.value,z=q.zemlja.value,v=q.vrsta.value;let k=0;const reci=cisto(t).split(/\s+/).filter(Boolean);
  for(const r of redovi){const da=r.dataset.kraj>=danas&&reci.every(x=>r.t.includes(x))&&(!d||r.dataset.duz.split(' ').includes(d))&&(!z||r.dataset.zemlja===z)&&(!deo||r.dataset.deo===deo)&&(!v||r.dataset.vrsta===v)&&cip.every(c=>c.getAttribute('aria-pressed')!=='true'||BRZO[c.dataset.brzo](r));r.hidden=!da;k+=da}
  lista.classList.toggle('trazi',!!(reci.length||d||z||v||(deo&&k<=40)||cip.some(c=>c.getAttribute('aria-pressed')==='true')));const jf=f.querySelector('.jos-filtera');if(jf){const b=!!d+!!z+!!v;jf.textContent=(en?'More filters':'Još filtera')+(b?` (${b})`:'')}
  for(const s of sve('.deo,.mesec',lista))s.hidden=!s.querySelector('.trka:not([hidden])');
  for(const s of sve('.mesec h2 small',lista)){const b=sve('.trka:not([hidden])',s.closest('.mesec')).length;s.textContent=b+(en?(b===1?' race':' races'):b%10>1&&b%10<5&&(b%100<12||b%100>14)?' trke':' trka')}
  kut.querySelector('.rezultat').textContent=k+(en?(k===1?' race':' races'):k%10>1&&k%10<5&&(k%100<12||k%100>14)?' trke':' trka');prazno.hidden=k>0;
  const cek=sve('[data-ocekuje]',kut);if(cek.length){let c=0;for(const l of cek){const da=(!deo||l.dataset.ocekuje===deo)&&!z&&!d&&!v&&reci.every(x=>cisto(l.textContent).includes(x))&&!cip.some(c=>c.getAttribute('aria-pressed')==='true');l.hidden=!da||(c>=6&&!sviDatumi);c+=da}
   const jos=kut.querySelector('.svi-datumi');if(jos)jos.hidden=sviDatumi||c<=6;
   kut.querySelector('.ocekuje').hidden=!c;if(c){const a=document.createElement('a');a.href='#cekamo-datum';a.textContent=en?`${c} more waiting for a date`:`još ${c} čeka datum`;kut.querySelector('.rezultat').append(', ',a)}}
  const pocetno=!sveTrke&&!deo&&!reci.length&&!d&&!z&&!v&&!cip.some(c=>c.getAttribute('aria-pressed')==='true');
  for(const m of sve('.mesec',lista)){const r=sve('.trka:not([hidden])',m),dalje=r.filter(x=>x.dataset.deo!=='srbija'&&x.dataset.deo!=='region'),kriju=pocetno&&!otkriveni.has(m)&&dalje.length>0&&dalje.length<r.length;
   for(const x of sve('.dalje',m))x.classList.remove('dalje');m.querySelector('.ostale')?.remove();if(!kriju)continue;
   for(const x of dalje)x.classList.add('dalje');for(const s of sve('.deo',m))s.classList.toggle('dalje',!s.querySelector('.trka:not([hidden]):not(.dalje)'));
   const b=document.createElement('button');b.type='button';b.className='dugme obris ostale';b.textContent=(en?'Show other races ':'Prikaži i ostale trke ')+`(${dalje.length})`;
   b.addEventListener('click',()=>{otkriveni.add(m);primeni();dalje[0].querySelector('a')?.focus({preventScroll:true})});m.querySelector('h2').nextElementSibling.append(b)}
  if(ponisti)ponisti.hidden=pocetno||!k;
  if(spremno)zapamti(kljuc,{t,d,z,v,deo,cip:cip.filter(c=>c.getAttribute('aria-pressed')==='true').map(c=>c.dataset.brzo),sve:sveTrke,dat:sviDatumi,otk:meseci.map((m,i)=>otkriveni.has(m)?i:-1).filter(i=>i>=0),zat:meseci.map(m=>+m.classList.contains('zatvoren')),sk:f.classList.contains('skupljeni')});
  kut.dispatchEvent(new Event('filtrirano'))};
 const jf=f.querySelector('.jos-filtera');if(jf){jf.hidden=false;f.classList.add('skupljeni');jf.addEventListener('click',()=>{jf.setAttribute('aria-expanded',!f.classList.toggle('skupljeni'));primeni()})}
 // dalji meseci su sklopljeni; otvara ih klik na mesec, a pretraga i filteri uvek gledaju ceo kalendar
 let otvoreno=0;for(const m of sve('.mesec',lista)){const r=sve('.trka',m).filter(x=>x.dataset.kraj>=danas);if(!r.length)continue;const h=m.querySelector('h2'),b=document.createElement('button'),s=document.createElement('small');b.type='button';s.textContent=r.length+(en?(r.length===1?' race':' races'):r.length%10>1&&r.length%10<5&&(r.length%100<12||r.length%100>14)?' trke':' trka');b.append(h.textContent,s);h.replaceChildren(b);
  const z=otvoreno>=10;otvoreno+=r.length;m.classList.toggle('zatvoren',z);b.setAttribute('aria-expanded',!z);b.addEventListener('click',()=>{if(lista.classList.contains('trazi'))return;b.setAttribute('aria-expanded',!m.classList.toggle('zatvoren'));primeni()})}
 for(const c of cip)c.addEventListener('click',()=>{c.setAttribute('aria-pressed',c.getAttribute('aria-pressed')!=='true');primeni()});addEventListener('mojetrke',primeni);
 for(const b of delovi)b.addEventListener('click',()=>{sveTrke=!b.dataset.izbor;izaberi(b.dataset.izbor);q.zemlja.value='';primeni()});q.zemlja.addEventListener('input',()=>{if(q.zemlja.value)izaberi('')});
 // telefon: prečice odmah ispod istaknutih trka uključe pravi filter i spuste do njega
 const pre=kut.querySelector('.precice');if(pre){pre.hidden=false;for(const b of sve('button',pre))b.addEventListener('click',()=>{const k=b.dataset.precica,v=k==='vikend',c=cip.find(x=>x.dataset.brzo==='vikend');
  f.reset();for(const x of cip)x.setAttribute('aria-pressed',v&&x===c);izaberi(v?'':k);primeni();
  const cilj=v?c:delovi.find(x=>x.dataset.izbor===k);cilj.focus({preventScroll:true});cilj.parentElement.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})})}
 f.addEventListener('input',primeni);f.addEventListener('submit',e=>e.preventDefault());
 prazno.querySelector('button').addEventListener('click',()=>{f.reset();izaberi('');sveTrke=false;for(const c of cip)c.setAttribute('aria-pressed',false);primeni()});
 if(staro){q.tekst.value=staro.t||'';for(const[i,x]of[['duz',staro.d],['zemlja',staro.z],['vrsta',staro.v]]){q[i].value=x||'';if(q[i].selectedIndex<0)q[i].value=''}if(delovi.some(b=>b.dataset.izbor===staro.deo))izaberi(staro.deo);
  for(const c of cip)c.setAttribute('aria-pressed',!!staro.cip?.includes(c.dataset.brzo));sveTrke=!!staro.sve;sviDatumi=!!staro.dat;
  if(staro.zat?.length===meseci.length){for(const i of staro.otk||[])if(meseci[i])otkriveni.add(meseci[i]);meseci.forEach((m,i)=>{const b=m.querySelector('h2 button');if(b){m.classList.toggle('zatvoren',!!staro.zat[i]);b.setAttribute('aria-expanded',!staro.zat[i])}})}
  if(jf&&staro.sk===false){f.classList.remove('skupljeni');jf.setAttribute('aria-expanded',true)}}
 spremno=true;primeni();
 // posle „nazad“ strana se vraća i na isto mesto, tek kad je spisak ponovo isfiltriran
 const ky=kljuc+':y',y=seti(ky);addEventListener('pagehide',()=>zapamti(ky,Math.round(scrollY)));if(nazad&&y){history.scrollRestoration='manual';const idi=()=>scrollTo(0,y);addEventListener('load',()=>{idi();requestAnimationFrame(idi);setTimeout(()=>history.scrollRestoration='auto',500)})}
}
// dugi spiskovi: prvih nekoliko, pa "prikaži sve"
for(const l of sve('[data-skupi]')){const d=[...l.children],n=matchMedia('(max-width:760px)').matches&&+l.dataset.tel||+l.dataset.skupi;if(d.length<=n+1)continue;d.slice(n).forEach(x=>x.hidden=true);const b=document.createElement('button');b.type='button';b.className='dugme obris skupi';b.textContent=(EN(l)?'Show all ':'Prikaži sve ')+`(${d.length})`;l.after(b);b.addEventListener('click',()=>{d.forEach(x=>x.hidden=false);b.remove();const a=d[n].matches('a')?d[n]:d[n].querySelector('a');a?.focus({preventScroll:true})})}
// vesti: teme i "prikaži još"
for(const n of sve('.novosti')){const kart=sve('.vest',n),dug=sve('.teme button',n),jos=n.querySelector('.jos');if(!jos)continue;let t='',k=13;
 const crtaj=()=>{const m=kart.filter(v=>!t||v.dataset.tema===t);kart.forEach(v=>{v.hidden=true;v.classList.remove('prva')});m.slice(0,k).forEach((v,i)=>{v.hidden=false;v.classList.toggle('prva',!i)});jos.hidden=m.length<=k;for(const d of dug)d.setAttribute('aria-pressed',d.dataset.t===t)};
 for(const d of dug)d.addEventListener('click',()=>{t=d.dataset.t;k=13;crtaj()});jos.addEventListener('click',()=>{k+=12;crtaj()});crtaj()}
// restorani: uživo sa Google mapa, tek na klik
for(const o of sve('.obroci'))o.addEventListener('click',async e=>{const b=e.target.closest('button');if(!b)return;
 for(const x of sve('button',o))x.setAttribute('aria-pressed',x===b);
 const kut=o.nextElementSibling,el=(t,x,h)=>{const q=document.createElement(t);if(x)q.textContent=x;if(h){q.href=h;q.target='_blank';q.rel='noopener'}return q};
 const en=EN(o),zahtev=o.z=(o.z||0)+1;kut.replaceChildren(el('p',en?'Loading…':'Učitavam…'));
 try{const r=await fetch(`/api/mesta?grad=${o.dataset.grad}&obrok=${b.dataset.obrok}&jezik=${en?'en':'sr'}`);if(!r.ok)throw 0;const {mesta}=await r.json();if(zahtev!==o.z)return;if(!mesta.length)throw 0;
  const l=el('ol');for(const m of mesta){const i=el('li');i.append(el('a',m.naziv,m.mapa),el('span',en?`${m.ocena} out of 5, ${m.broj.toLocaleString('en')} ratings. ${m.adresa}`:`${String(m.ocena).replace('.',',')} od 5, ${m.broj.toLocaleString('sr-Latn')} ocena. ${m.adresa}`));l.append(i)}
  const g=el('p','Google Maps');g.translate=false;g.style.fontFamily='Roboto,sans-serif';kut.replaceChildren(g,l,el('a',en?'See all on the map':'Pogledaj sve na mapi',b.dataset.mapa))
 }catch{if(zahtev!==o.z)return;const p=el('p',en?'Suggestions are not available right now. ':'Predlozi trenutno nisu dostupni. ');p.append(el('a',en?'Open in Google Maps':'Otvori na Google mapama',b.dataset.mapa));kut.replaceChildren(p)}
});
// podkast: plejer se učitava tek na klik
for(const b of sve('[data-plejer]'))b.addEventListener('click',()=>{const f=document.createElement('iframe');f.src=b.dataset.plejer;f.title=b.dataset.naslov;f.allow='autoplay; encrypted-media; fullscreen; picture-in-picture';f.allowFullscreen=true;f.className=b.dataset.vrsta;b.replaceWith(f)});
// samo za pregled na jednoj strani
const strane=sve('.strana');
if(strane.length){const idi=()=>{const h=location.hash.slice(1),c=strane.find(s=>s.dataset.strana===h)||strane[0];for(const s of strane)s.hidden=s!==c;scrollTo(0,0)};addEventListener('hashchange',idi);idi()}
}

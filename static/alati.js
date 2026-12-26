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
}

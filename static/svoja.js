// Šabloni za Story koje posetilac popuni sam. Sve se crta u telefonu, ništa se ne šalje.
{const kut=document.querySelector('.svoja'),f=kut.querySelector('form'),c=kut.querySelector('canvas'),x=c.getContext('2d'),a=f.querySelector('[data-story]'),EN=document.documentElement.lang==='en';
const T='#221512',Z='#ffd91a',B='#fff',S='#c9beb4',W=1080,H=1920,X=84,sab=[...document.querySelectorAll('[data-sab]')];let koji='godina',foto=null,fajl=null,adr='',trke=[],red=0;
const fn=(v,d=700)=>`${d} ${v}px ${d===700?'"Barlow Condensed"':'Barlow'},sans-serif`,v=n=>f[n].value.trim();
const logo=new Image();logo.src='/logo.svg';logo.onload=()=>crtaj();
const pravo=(px,py,w,h,r,b)=>{x.fillStyle=b;x.beginPath();x.roundRect(px,py,w,h,r);x.fill()};
const tekst=(t,px,py,vel,b,d)=>{x.font=fn(vel,d);x.fillStyle=b;x.textBaseline='top';x.fillText(t,px,py)};
const stane=(t,px,py,w,vel,b,d=700)=>{for(;vel>26;vel-=2){x.font=fn(vel,d);if(x.measureText(t).width<=w)break}tekst(t,px,py,vel,b,d);return vel};
const prelom=(t,w,od,doo,n)=>{for(let q=od;;q-=6){x.font=fn(q);const l=[''];for(const r of t.split(/\s+/)){const p=(l.at(-1)+' '+r).trim();if(x.measureText(p).width<=w||!l.at(-1))l[l.length-1]=p;else l.push(r)}if(l.length<=n&&l.every(r=>x.measureText(r).width<=w)||q<=doo)return[l.slice(0,n),q]}};
const naslov=(t,y,od,n,b)=>{const[l,q]=prelom(t,W-2*X,od,56,n);for(const r of l){tekst(r,X,y,q,b);y+=q}return y};
const oblik=(n,j,d,p)=>n%10===1&&n%100!==11?j:n%10>1&&n%10<5&&(n%100<12||n%100>14)?d:p;
const nacrti={
 godina(y){const br=n=>parseInt(v(n).replace(/\D/g,''),10)||0,l=[['trka',n=>EN?(n===1?'race':'races'):oblik(n,'trka','trke','trka')],['km',n=>EN?'km':oblik(n,'kilometar','kilometra','kilometara')],['gradova',n=>EN?(n===1?'city':'cities'):oblik(n,'grad','grada','gradova')],['zemalja',n=>EN?(n===1?'country':'countries'):oblik(n,'zemlja','zemlje','zemalja')]].map(([i,o])=>[br(i),o]).filter(q=>q[0]);
  const prazno=!l.length,s=prazno?[[12,()=>EN?'races':'trka'],[850,()=>EN?'km':'kilometara'],[7,()=>EN?'cities':'gradova'],[4,()=>EN?'countries':'zemlje']]:l,naj=v('naj'),h=foto?160:235,redova=Math.ceil(s.length/2);y=1370-redova*(h+24)-(naj?170:0);
  tekst((EN?'My ':'Moja ')+kut.dataset.god,X-4,y-(foto?165:215),foto?150:200,B);s.forEach(([n,o],i)=>{const siri=s.length%2&&i===s.length-1,w=siri?W-2*X:444,px=X+(i%2)*468,py=y+Math.floor(i/2)*(h+24);pravo(px,py,w,h,20,Z);stane(n.toLocaleString(EN?'en':'sr-Latn'),px+30,py+(foto?12:18),w-60,foto?100:150,T);tekst(o(n),px+32,py+(foto?108:168),foto?36:44,T,500)});
  if(naj){y+=redova*(h+24);tekst(EN?'Favourite race':'Najdraža trka',X,y+14,40,S,500);stane(naj,X,y+62,W-2*X,84,Z)}},
 idem(){const t=v('koja')||(EN?'Pick your race':'Izaberi trku'),dat=v('datum'),dana=dat?Math.round((new Date(dat+'T12:00')-new Date(new Date().toDateString()+' 12:00'))/864e5):null;
  const[l,q]=prelom(t,W-2*X,150,64,3);let y=(dana!==null&&dana>=0?960:1180)-l.length*q;tekst(EN?'I am running':'Idem na trku',X,y-86,64,Z);for(const r of l){tekst(r,X,y,q,B);y+=q}
  const m=[v('grad'),dat&&(EN?new Date(dat+'T12:00').toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'}):dat.split('-').reverse().map(Number).join('.')+'.')].filter(Boolean).join(', ');if(m){stane(m,X,y+14,W-2*X,48,S,500);y+=70}
  if(dana!==null&&dana>=0){if(!dana)tekst(EN?'Today!':'Danas!',X,y+30,240,Z);else{tekst(String(dana),X-6,y+18,280,Z);x.font=fn(280);const w=x.measureText(String(dana)).width;tekst(EN?(dana===1?'day':'days'):oblik(dana,'dan','dana','dana'),X+w+26,y+96,76,B);tekst(EN?'to the start':'do starta',X+w+26,y+172,76,B)}}},
 gotovo(){const t=v('naziv')||(EN?'Your race':'Tvoja trka'),du=v('duzina'),vr=v('vreme'),[l,q]=prelom(t,W-2*X,140,64,3);let y=(du||vr?1060:1240)-l.length*q;x.font=fn(76);pravo(X,y-122,x.measureText(EN?'Done!':'Istrčano!').width+52,92,14,Z);tekst(EN?'Done!':'Istrčano!',X+26,y-114,76,T);for(const r of l){tekst(r,X,y,q,B);y+=q}
  y+=34;const w=du&&vr?444:W-2*X;[[du,EN?'distance':'dužina'],[vr,EN?'time':'vreme']].filter(r=>r[0]).forEach(([n,o],i)=>{pravo(X+i*468,y,w,225,20,Z);stane(n,X+i*468+30,y+26,w-60,124,T);tekst(o,X+i*468+32,y+160,42,T,500)})}};
function crtaj(){x.fillStyle=T;x.fillRect(0,0,W,H);
 if(foto){const k=Math.max(W/foto.width,1300/foto.height),w=foto.width*k,h=foto.height*k;py=-h*f.pomeri.value/100,dno=Math.min(1290,py+h);x.drawImage(foto,(W-w)/2,py,w,h);const g=x.createLinearGradient(0,Math.min(620,dno-420),0,dno-4);g.addColorStop(0,'#22151200');g.addColorStop(.5,'#221512b8');g.addColorStop(1,'#221512');x.fillStyle=g;x.fillRect(0,0,W,H)}
 else{x.strokeStyle='#ffd91a3d';x.lineWidth=5;for(let r=150;r<1500;r+=62){x.beginPath();x.arc(W,150,r,0,7);x.stroke()}}
 nacrti[koji]();const im=v('ime');if(logo.naturalWidth)x.drawImage(logo,X,1440,430,430*40/234);if(im){x.textAlign='right';stane(im,W-X,1452,400,50,B);x.textAlign='left'}
 x.font=fn(62);const w=x.measureText('myrunningpeople.com').width;pravo(X,1540,w+56,96,14,Z);tekst('myrunningpeople.com',X+28,1556,62,T);
 clearTimeout(red);red=setTimeout(()=>c.toBlob(b=>{if(!b)return;fajl=new File([b],'my-running-people.jpg',{type:'image/jpeg'});URL.revokeObjectURL(adr);a.href=adr=URL.createObjectURL(b)},'image/jpeg',.9),120)}
a.zivo=()=>fajl;
const izaberi=k=>{koji=k;for(const b of sab)b.setAttribute('aria-pressed',b.dataset.sab===k);for(const s of f.querySelectorAll('fieldset'))s.hidden=s.dataset.za!==k;if(k==='idem'&&!trke.length)ucitaj();crtaj()};
const ucitaj=async()=>{try{const o=await fetch(EN?'/en/races.json':'/trke.json').then(r=>r.json());trke=Object.entries(o).map(([s,t])=>({s,...t}));document.getElementById('spisak-trka').replaceChildren(...trke.map(t=>{const e=document.createElement('option');e.value=t.ime;e.label=t.mesto+', '+t.tekst;return e}))}catch{}};
const nadji=t=>{if(t){f.koja.value=t.ime;f.datum.value=t.datum;f.grad.value=t.mesto.split(',')[0]}};
for(const b of sab)b.addEventListener('click',()=>izaberi(b.dataset.sab));
f.addEventListener('input',async e=>{if(e.target.name==='koja')nadji(trke.find(t=>t.ime===f.koja.value));if(e.target.name==='slika'){const s=f.slika.files[0];foto=null;if(s)try{const b=await createImageBitmap(s,{imageOrientation:'from-image'}),k=Math.min(1,2200/Math.max(b.width,b.height));const q=document.createElement('canvas');q.width=b.width*k;q.height=b.height*k;q.getContext('2d').drawImage(b,0,0,q.width,q.height);foto=q}catch{f.slika.value='';alert(EN?'This photo cannot be read. Try another one.':'Ova slika ne može da se pročita. Probaj drugu.')}f.pomeri.closest('label').hidden=!foto}crtaj()});
f.addEventListener('submit',e=>e.preventDefault());
const q=new URLSearchParams(location.search).get('trka');if(q){izaberi('idem');ucitaj().then(()=>{nadji(trke.find(t=>t.s===q));crtaj();document.getElementById('svoja').scrollIntoView()})}else crtaj();
Promise.all([document.fonts.load(fn(100),'Čđ1'),document.fonts.load(fn(40,500),'Čđ1')]).then(crtaj)}

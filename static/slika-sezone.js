// Slika od izabranih trka, za Story i objavu. Crta se u telefonu, ništa se ne šalje.
{const sez=document.querySelector('.sezona'),kut=document.querySelector('.slika-sezone'),f=kut.querySelector('form'),c=kut.querySelector('.svoja>canvas'),a=kut.querySelector('[data-story]'),izb=kut.querySelector('.izbor-trka'),EN=document.documentElement.lang==='en';
const T='#221512',Z='#ffd91a',B='#fff',S='#c9beb4',W=1080,X=84;let H=1920,x=null,koji='spisak',fajl=null,adr='',red=0,sve=[],zadnje='';const bez=new Set(),slike={};
const MES=EN?['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']:['jan','feb','mar','apr','maj','jun','jul','avg','sep','okt','nov','dec'];
const fn=(v,d=700)=>`${d} ${v}px ${d===700?'"Barlow Condensed"':'Barlow'},sans-serif`;
const kutija=(px,py,w,h,r,b)=>{x.fillStyle=b;x.beginPath();x.roundRect(px,py,w,h,r);x.fill()};
const tekst=(t,px,py,vel,b,d)=>{x.font=fn(vel,d);x.fillStyle=b;x.textBaseline='top';x.fillText(t,px,py)};
const sir=(t,vel,d)=>{x.font=fn(vel,d);return x.measureText(t).width};
const skrati=(t,w,vel,d)=>{if(sir(t,vel,d)<=w)return t;while(t.length>4&&sir(t+'…',vel,d)>w)t=t.slice(0,-1).trimEnd();return t+'…'};
const stane=(t,px,py,w,vel,b,d,naj=30)=>{while(vel>naj&&sir(t,vel,d)>w)vel-=2;tekst(skrati(t,w,vel,d),px,py,vel,b,d);return vel};
const oblik=(n,j,d,p)=>n%10===1&&n%100!==11?j:n%10>1&&n%10<5&&(n%100<12||n%100>14)?d:p;
const trka=n=>EN?(n===1?'race':'races'):oblik(n,'trka','trke','trka'),zem=n=>EN?(n===1?'country':'countries'):oblik(n,'zemlja','zemlje','zemalja'),gra=n=>EN?(n===1?'city':'cities'):oblik(n,'grad','grada','gradova');
const dan=t=>{const[,m,d]=t.datum.split('-').map(Number);return[String(d),MES[m-1]]},grad=t=>t.mesto.split(',')[0],drz=t=>t.mesto.split(', ').at(-1);
const mes=t=>grad(t)===drz(t)?grad(t):t.mesto;
const godine=l=>{const g=[...new Set(l.map(t=>t.datum.slice(0,4)))];return g.length>1?`${g[0]}/${g.at(-1).slice(2)}`:g[0]};
const jos=n=>EN?`and ${n} more`:`i još ${n}`;
const ime=()=>f.ime.value.trim();
const naslov=(l,y)=>{const n=ime();if(n)stane(n,X,y,W-2*X,46,Z,500);tekst((EN?'My ':'Moja ')+godine(l),X-4,y+(n?58:0),H>1500?170:140,B);return y+(n?58:0)+(H>1500?200:165)};
const mere=()=>H>1500?{vrh:220,dno:1470}:{vrh:64,dno:1190};
const krugovi=()=>{x.strokeStyle='#ffd91a30';x.lineWidth=5;for(let r=150;r<H*.8;r+=62){x.beginPath();x.arc(W,120,r,0,7);x.stroke()}};
const nacrti={
 spisak(l){krugovi();const{vrh,dno}=mere();let y=naslov(l,vrh);const naj=H>1500?8:7,p=l.slice(0,l.length>naj?naj-1:naj),v=l.length-p.length,red=Math.min(p.length<4?250:p.length<6?190:150,(dno-y-(v?70:0))/p.length),k=red-(red>180?24:16);
  for(const t of p){const[d,m]=dan(t),s=Math.max(132,Math.min(k,180));kutija(X,y,s,k,14,Z);x.textAlign='center';tekst(d,X+s/2,y+k*.06,k*.62,T);tekst(m,X+s/2,y+k*.62,k*.3,T);x.textAlign='left';const q=stane(t.ime,X+s+28,y+k*.08,W-2*X-s-28,Math.min(92,k*.46),B,700,38);stane(mes(t),X+s+28,y+k*.6,W-2*X-s-28,Math.min(48,k*.27),S,500,24);y+=red}
  if(v)tekst(jos(v),X,y+8,46,Z)},
 slike(l){const{vrh,dno}=mere(),y0=naslov(l,vrh),naj=H>1500?8:6,p=l.slice(0,naj),v=l.length-p.length,kol=p.length<3?1:2,r=Math.ceil(p.length/kol),raz=14,w0=(W-2*X-raz*(kol-1))/kol,h=(dno-y0-raz*(r-1))/r;
  p.forEach((t,i)=>{const siri=p.length%kol&&!i,mesto=p.length%kol?i&&i+1:i,w=siri?W-2*X:w0,px=X+(siri?0:(mesto%kol)*(w0+raz)),py=y0+Math.floor(mesto/kol)*(h+raz);x.save();x.beginPath();x.roundRect(px,py,w,h,18);x.clip();const s=slike[t.s];
   if(s){const k=Math.max(w/s.naturalWidth,h/s.naturalHeight);x.drawImage(s,px+(w-s.naturalWidth*k)/2,py+(h-s.naturalHeight*k)/2,s.naturalWidth*k,s.naturalHeight*k)}else{x.fillStyle='#4a3520';x.fillRect(px,py,w,h);x.strokeStyle='#ffd91a66';x.lineWidth=4;for(let r=40;r<w+h;r+=44){x.beginPath();x.arc(px+w,py,r,0,7);x.stroke()}}
   const g=x.createLinearGradient(0,py+h*.25,0,py+h);g.addColorStop(0,'#22151200');g.addColorStop(1,'#221512f2');x.fillStyle=g;x.fillRect(px,py,w,h);x.restore();
   const[d,m]=dan(t),dt=EN?`${d} ${m}`:`${d}. ${m}`,u=kol===1?1.3:1;stane(grad(t),px+22,py+h-116*u,w-44,64*u,B,700,34);kutija(px+18,py+18,sir(dt,40*u)+28,52*u,10,Z);tekst(dt,px+32,py+24,40*u,T);stane(t.ime,px+22,py+h-46*u,w-44,29*u,S,500,20)});
  if(v){const t='+'+v;kutija(W-X-sir(t,60)-40,vrh+(H>1500?60:40),sir(t,60)+40,84,14,Z);tekst(t,W-X-sir(t,60)-20,vrh+(H>1500?70:50),60,T)}},
 broj(l){const{vrh,dno}=mere(),y=vrh,h=dno-y,ze=new Set(l.map(drz)),gr=[...new Set(l.map(grad))];kutija(X,y,W-2*X,h,36,Z);for(const[u,v]of[[60,60],[W-2*X-60,60],[60,h-60],[W-2*X-60,h-60]]){x.fillStyle=T;x.beginPath();x.arc(X+u,y+v,17,0,7);x.fill()}
  const v=H>1500?1:.82,w=W-2*X-150,n=ime();x.textAlign='center';const s=W/2;stane(n||((EN?'My ':'Moja sezona ')+godine(l)+(EN?' season':'')),s,y+52*v,w-60,60*v,T);tekst(String(l.length),s,y+110*v,430*v,T);tekst(trka(l.length),s,y+520*v,120*v,T);
  stane(`${gr.length} ${gra(gr.length)}, ${ze.size} ${zem(ze.size)}`,s,y+665*v,w,54*v,T,500);x.fillStyle=T;x.fillRect(X+75,y+750*v,w,5);
  let q=74*v,r;for(;;q-=4){r=[''];for(const g of gr){const o=r.at(-1)?r.at(-1)+' · '+g:g;if(sir(o,q)<=w||!r.at(-1))r[r.length-1]=o;else r.push(g)}if(r.length*q*1.12<=h-790*v-(H>1500?190:150)||q<34)break}
  const mesta=Math.floor((h-790*v-(H>1500?190:150))/(q*1.12));if(r.length>mesta){r=r.slice(0,mesta);r[mesta-1]+=' …'}r.forEach((t,i)=>tekst(skrati(t,w,q),s,y+785*v+i*q*1.12,q,T));
  const p=l[0],[d,m]=dan(p);tekst(EN?'First up':'Prva na redu',s,y+h-172*v,36*v,T,500);stane(`${p.ime}, ${EN?`${d} ${m}`:`${d}. ${m}`}`,s,y+h-128*v,w-40,54*v,T,700,32);x.textAlign='left'}};
const logo=new Image();logo.src='/logo.svg';logo.onload=()=>crtaj();
const nacrtaj=(koji,plat)=>{x=plat.getContext('2d');plat.width=W;plat.height=H;x.fillStyle=T;x.fillRect(0,0,W,H);const l=izabrane();if(!l.length)return;nacrti[koji](l);
 const y=H>1500?1512:1216;if(logo.naturalWidth)x.drawImage(logo,X,y+9,330,330*40/234);x.textAlign='right';const s=sir('myrunningpeople.com',46);kutija(W-X-s-36,y,s+36,74,12,Z);tekst('myrunningpeople.com',W-X-18,y+13,46,T);x.textAlign='left';
 if(koji==='slike'){const au=[...new Set(l.slice(0,H>1500?8:6).filter(t=>slike[t.s]&&t.foto).map(t=>t.foto))];if(au.length){let v=19;const t=(EN?'Photo: ':'Foto: ')+au.join('; ');const r=[''];for(const q of t.split(' ')){const o=(r.at(-1)+' '+q).trim();if(sir(o,v-(H>1500?0:2),500)<=W-2*X)r[r.length-1]=o;else r.push(q)}const n=H>1500?5:2;r.slice(0,n).forEach((q,i)=>tekst(q,X,(H>1500?1604:1296)+i*23,v-(H>1500?0:2),S,500))}}};
const izabrane=()=>sve.filter(t=>!bez.has(t.s));
const mali=document.createElement('canvas');
const crtaj=()=>{const l=izabrane();kut.querySelector('.prazna').hidden=l.length>0;kut.querySelector('.dugmad').hidden=!l.length;c.hidden=!l.length;if(!l.length)return;
 for(const b of kut.querySelectorAll('[data-nacrt]')){nacrtaj(b.dataset.nacrt,mali);const m=b.querySelector('canvas');m.width=270;m.height=H/4;const g=m.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(mali,0,0,m.width,m.height);b.setAttribute('aria-pressed',b.dataset.nacrt===koji)}
 nacrtaj(koji,c);a.dataset.url=`${location.origin}${location.pathname}#plan=${l.map(t=>t.s).join(',')}`;a.dataset.prenesi=`${location.origin}${location.pathname}?dodaj=${sve.map(t=>t.s).join(',')}`;
 clearTimeout(red);fajl=null;red=setTimeout(()=>c.toBlob(b=>{if(!b)return;fajl=new File([b],a.download,{type:'image/jpeg'});URL.revokeObjectURL(adr);a.href=adr=URL.createObjectURL(b)},'image/jpeg',.9),80)};
a.zivo=()=>fajl;
const ucitaj=()=>{for(const t of izabrane().slice(0,8))if(!(t.s in slike)&&t.slika){slike[t.s]=null;const i=new Image();i.onload=()=>{slike[t.s]=i;crtaj()};i.onerror=()=>{const j=new Image();j.onload=()=>{slike[t.s]=j;crtaj()};j.src=t.slika};i.src=t.slika.replace('/male/','/')}};
const osvezi=()=>{const p=sez.pred||[];kut.hidden=!p.length;const k=p.map(([s])=>s).join();if(k===zadnje)return;zadnje=k;sve=p.map(([s,t])=>({s,...t,...(sez.trke?.[s]||{})}));
 izb.replaceChildren(...sve.map(t=>{const l=document.createElement('label'),i=document.createElement('input');i.type='checkbox';i.checked=!bez.has(t.s);i.addEventListener('change',()=>{i.checked?bez.delete(t.s):bez.add(t.s);ucitaj();crtaj()});l.append(i,' '+t.ime);return l}));ucitaj();crtaj()};
for(const b of kut.querySelectorAll('[data-nacrt]'))b.addEventListener('click',()=>{koji=b.dataset.nacrt;crtaj()});
for(const b of kut.querySelectorAll('[data-oblik]'))b.addEventListener('click',()=>{H=+b.dataset.oblik;for(const q of kut.querySelectorAll('[data-oblik]'))q.setAttribute('aria-pressed',q===b);crtaj()});
f.ime.addEventListener('input',crtaj);f.addEventListener('submit',e=>e.preventDefault());sez.addEventListener('nacrtano',osvezi);osvezi();
Promise.all([document.fonts.load(fn(100),'Čđ1'),document.fonts.load(fn(40,500),'Čđ1')]).then(crtaj)}

{
const k=document.querySelector('#destinacije'),kar=[...k.querySelectorAll('.kartica')],EN=document.documentElement.lang==='en',cisto=s=>s.toLowerCase().replace(/đ/g,'dj').normalize('NFD').replace(/[\u0300-\u036f]/g,'');
const q=k.querySelector('#dest-trazi'),jos=k.querySelector('#dest-jos'),del=[...k.querySelectorAll('[data-dest]')];let deo='',vidi=24;for(const e of kar)e.t=cisto(e.dataset.tekst);
const crtaj=()=>{const r=cisto(q.value).split(/\s+/).filter(Boolean);let n=0;for(const e of kar){const da=(!deo||e.dataset.deo===deo)&&r.every(x=>e.t.includes(x));n+=da;e.hidden=!da||n>vidi}
 k.querySelector('#dest-broj').textContent=(EN?'Destinations: ':'Broj destinacija: ')+n;k.querySelector('#dest-prazno').hidden=n>0;jos.hidden=n<=vidi;zapamti(kl,{t:q.value,deo,vidi})};const zapamti=(k,x)=>{try{sessionStorage.setItem(k,JSON.stringify(x))}catch{}},seti=k=>{try{return JSON.parse(sessionStorage.getItem(k))}catch{return null}},kl='dest:'+location.pathname,st=seti(kl);
q.addEventListener('input',()=>{vidi=24;crtaj()});for(const b of del)b.addEventListener('click',()=>{deo=b.dataset.dest;vidi=24;for(const x of del)x.setAttribute('aria-pressed',x===b);crtaj()});
jos.addEventListener('click',()=>{const prvi=kar.filter(e=>!e.hidden).length;vidi+=24;crtaj();kar.filter(e=>!e.hidden)[prvi]?.focus({preventScroll:true})});
if(st){q.value=st.t||'';deo=st.deo||'';vidi=st.vidi||24;for(const x of del)x.setAttribute('aria-pressed',x.dataset.dest===deo)}crtaj();
const y=seti(kl+':y');addEventListener('pagehide',()=>zapamti(kl+':y',Math.round(scrollY)));if(y&&performance.getEntriesByType('navigation')[0]?.type==='back_forward')addEventListener('load',()=>{scrollTo(0,y);requestAnimationFrame(()=>scrollTo(0,y))});
}

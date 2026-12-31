{
const k=document.querySelector('#destinacije'),kar=[...k.querySelectorAll('.kartica')],EN=document.documentElement.lang==='en',cisto=s=>s.toLowerCase().replace(/đ/g,'dj').normalize('NFD').replace(/[\u0300-\u036f]/g,'');
const q=k.querySelector('#dest-trazi'),jos=k.querySelector('#dest-jos'),del=[...k.querySelectorAll('[data-dest]')];let deo='',vidi=24;for(const e of kar)e.t=cisto(e.dataset.tekst);
const crtaj=()=>{const r=cisto(q.value).split(/\s+/).filter(Boolean);let n=0;for(const e of kar){const da=(!deo||e.dataset.deo===deo)&&r.every(x=>e.t.includes(x));n+=da;e.hidden=!da||n>vidi}
 k.querySelector('#dest-broj').textContent=(EN?'Destinations: ':'Broj destinacija: ')+n;k.querySelector('#dest-prazno').hidden=n>0;jos.hidden=n<=vidi};
q.addEventListener('input',()=>{vidi=24;crtaj()});for(const b of del)b.addEventListener('click',()=>{deo=b.dataset.dest;vidi=24;for(const x of del)x.setAttribute('aria-pressed',x===b);crtaj()});
jos.addEventListener('click',()=>{const prvi=kar.filter(e=>!e.hidden).length;vidi+=24;crtaj();kar.filter(e=>!e.hidden)[prvi]?.focus({preventScroll:true})});crtaj();
}

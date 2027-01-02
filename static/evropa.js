// Mapa na strani „Trka u svakoj zemlji Evrope“: klik ili dodir na zemlju pokaže njene podatke ispod mape.
(()=>{const s=document.querySelector('.ev-karta svg'),info=document.getElementById('ev-info'),pod=document.getElementById('ev-podaci');if(!s||!info||!pod)return;
info.hidden=false;s.classList.add('zivo');const prva=s.querySelector('.mala');
const izaberi=k=>{const o=pod.querySelector(`[data-z="${k}"]`);if(!o)return;s.querySelectorAll('.izabrana').forEach(x=>x.classList.remove('izabrana'));
 s.querySelectorAll(`[data-kod="${k}"]`).forEach(x=>{x.classList.add('izabrana');if(!x.classList.contains('mala'))s.insertBefore(x,prva)});
 info.className='ev-info '+o.className;info.replaceChildren(...[...o.childNodes].map(x=>x.cloneNode(true)))};
s.addEventListener('click',e=>{let naj=null,d=14;s.querySelectorAll('.mala').forEach(c=>{const r=c.getBoundingClientRect(),x=Math.hypot(r.x+r.width/2-e.clientX,r.y+r.height/2-e.clientY);if(x<d){d=x;naj=c}});
 const z=naj||e.target.closest('.z');if(z)izaberi(z.dataset.kod)})})();

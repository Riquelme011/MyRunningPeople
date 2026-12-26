{
const $=s=>document.querySelector(s),por=$('.poruka');let loz='',svi=[],trke=[],kal=[],price=[];const TR='/api/trke-uprava',PR='/api/price-uprava';
const G={lozinka:'Lozinka nije tačna.','nema-lozinke':'Lozinka još nije podešena na Cloudflare-u, ili je kraća od 12 znakova.','nije-podeseno':'Skladište još nije napravljeno. Pokušaj ponovo za nekoliko minuta.',previse:'Previše pokušaja. Sačekaj minut.',ime:'Upiši ime i prezime.',mejl:'Mejl adresa nije ispravna.',saglasnost:'Potvrdi da je osoba pristala.',naziv:'Naziv trke je prekratak.',datum:'Datum nije ispravan ili je prošao.',grad:'Upiši grad.',drzava:'Država nije ispravna.',duzine:'Upiši bar jednu dužinu.',link:'Link nije ispravan.',naslov:'Naslov je prekratak.',tekst:'Tekst mora da ima od 300 do 8.000 znakova.',instagram:'Instagram ime nije ispravno.',fotke:'Nešto nije u redu sa slikama.',nema:'Toga više nema. Osveži stranu.'};
const zovi=async(m,x,put='/api/ljudi')=>{let r;try{r=await fetch(put,{method:m,headers:{authorization:'Bearer '+encodeURIComponent(loz),...(x?{'content-type':'application/json'}:{})},body:x?JSON.stringify(x):undefined})}catch{throw Error('Nema veze sa sajtom. Pokušaj ponovo.')}
 const o=await r.json().catch(()=>({}));if(!r.ok)throw Error(G[o.greska]||'Nešto nije u redu. Pokušaj ponovo.');return o};
const crtaj=()=>{const q=$('#trazi').value.toLowerCase(),t=$('tbody');t.replaceChildren();$('#broj').textContent=`Ukupno prijavljenih: ${svi.length}`;
 for(const l of svi.filter(l=>(l.ime+' '+l.mejl).toLowerCase().includes(q))){const r=t.insertRow();for(const x of[l.ime,l.mejl,(l.datum||'').split('-').reverse().join('.')+'.',l.izvor==='rucno'?'dodao si ti':'preko sajta'])r.insertCell().textContent=x;
  const b=document.createElement('button');b.type='button';b.className='ukloni';b.textContent='Obriši';b.setAttribute('aria-label','Obriši '+l.mejl);b.onclick=async()=>{if(!confirm(`Obrisati ${l.ime} (${l.mejl})?`))return;try{await zovi('DELETE',{mejl:l.mejl});svi=svi.filter(x=>x!==l);por.textContent='Obrisano.';crtaj()}catch(e){por.textContent=e.message}};r.insertCell().append(b)}};
$('#ulaz').onsubmit=async e=>{e.preventDefault();loz=e.target.lozinka.value;por.textContent='Otvaram…';try{svi=(await zovi('GET')).ljudi;trke=(await zovi('GET',null,TR)).trke;kal=Object.values(await fetch('/trke.json').then(r=>r.json()).catch(()=>({})));crtajTrke();price=(await zovi('GET',null,PR)).price;crtajPrice();e.target.reset();e.target.hidden=true;$('#spisak').hidden=false;por.textContent='';crtaj()}catch(x){loz='';por.textContent=x.message}};
$('#dodaj').onsubmit=async e=>{e.preventDefault();const f=e.target,l={ime:f.ime.value.trim(),mejl:f.mejl.value.trim().toLowerCase(),saglasnost:f.saglasnost.checked};try{const o=await zovi('POST',l);if(o.novo){const d=new Date().toISOString().slice(0,10);svi.unshift({...l,datum:d,izvor:'rucno'});f.reset();por.textContent='Dodato.'}else por.textContent='Ta adresa je već na spisku.';crtaj()}catch(x){por.textContent=x.message}};
$('#trazi').oninput=crtaj;
$('#csv').onclick=()=>{const c=x=>{x=String(x??'');if(/^[=+\-@\t\r]/.test(x))x="'"+x;return '"'+x.replace(/"/g,'""')+'"'};
 const t='\ufeff'+[['Ime i prezime','Mejl','Datum','Kako','Jezik'],...svi.map(l=>[l.ime,l.mejl,l.datum,l.izvor,l.jezik])].map(r=>r.map(c).join(';')).join('\r\n');
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([t],{type:'text/csv'}));a.download='prijavljeni.csv';a.click()};

// ---------- prijavljene trke
const DRZ={rs:'Srbija',hr:'Hrvatska',si:'Slovenija',ba:'Bosna i Hercegovina',me:'Crna Gora',mk:'Severna Makedonija',al:'Albanija',at:'Austrija',bg:'Bugarska',ch:'Švajcarska',cz:'Češka',de:'Nemačka',es:'Španija',fr:'Francuska',gb:'Velika Britanija',gr:'Grčka',hu:'Mađarska',it:'Italija',pl:'Poljska',pt:'Portugal',ro:'Rumunija',sk:'Slovačka',tr:'Turska'};
const el=(ime,o={},...d)=>{const e=document.createElement(ime);Object.assign(e,o);e.append(...d);return e};
function crtajTrke(){const c=trke.filter(t=>!t.odobreno).length,m=$('#trke');$('#trke-broj').textContent=trke.length?`Čeka odobrenje: ${c}. Odobreno: ${trke.length-c}.`:'Još nema prijavljenih trka.';m.replaceChildren();
 for(const t of[...trke].sort((a,b)=>a.odobreno-b.odobreno)){const f=el('form',{className:'obrazac',noValidate:true}),P={};
  const polje=(k,ime,o)=>{P[k]=el('input',{value:t[k]??'',...o});f.append(el('label',{},ime,P[k]))};
  polje('naziv','Naziv',{maxLength:100});polje('datum','Datum',{type:'date'});polje('vreme','Start',{type:'time'});polje('grad','Grad (kao u kalendaru, npr. Beograd)',{maxLength:60});
  P.drzava=el('select');for(const k in DRZ)P.drzava.append(el('option',{value:k,selected:k===t.drzava},DRZ[k]));f.append(el('label',{},'Država',P.drzava));
  polje('duzine','Dužine u km',{value:t.duzine.map(x=>String(x).replace('.',',')).join(' / ')});P.vrsta=el('select');for(const[k,n]of[['ulica','Ulica'],['trail','Trail']])P.vrsta.append(el('option',{value:k,selected:k===t.vrsta},n));f.append(el('label',{},'Podloga',P.vrsta));polje('start','Mesto starta',{maxLength:100});polje('link','Link',{maxLength:300});
  const s=kal.filter(x=>x.datum===t.datum).map(x=>`${x.ime} (${x.mesto})`);if(s.length&&!t.odobreno)f.append(el('p',{className:'ceo'},el('strong',{},'Tog dana je već u kalendaru: '),s.join(', ')+'.'));
  if(t.mejl)f.append(el('p',{className:'ceo'},'Poslao: '+t.mejl));
  const da=el('button',{className:'dugme'},t.odobreno?'Sačuvaj izmene':'Odobri'),ne=el('button',{type:'button',className:'dugme obris'},'Obriši'),st=el('p',{className:'poruka'});st.setAttribute('role','status');
  const l=/^https?:\/\//i.test(t.link)?el('a',{href:t.link,target:'_blank',rel:'noopener noreferrer'},'Otvori link'):'';f.append(el('div',{className:'red-dugmadi'},da,ne,l,t.odobreno?'Odobreno':''),st);
  f.onsubmit=async e=>{e.preventDefault();da.disabled=true;try{const x={id:t.id};for(const k in P)x[k]=P[k].value;const o=await zovi('POST',x,TR);Object.assign(t,o.trka,{odobreno:true,mejl:''});por.textContent=`Odobreno: ${t.naziv}. U kalendaru je sledećeg jutra.`;crtajTrke()}catch(x){st.textContent=x.message;da.disabled=false}};
  ne.onclick=async()=>{if(!confirm(`Obrisati trku ${t.naziv}?`))return;try{await zovi('DELETE',{id:t.id},TR);trke=trke.filter(x=>x!==t);por.textContent='Obrisano.';crtajTrke()}catch(x){st.textContent=x.message}};
  m.append(el('div',{className:'prijavljena'},f))}}

// ---------- priče trkača
function crtajPrice(){const c=price.filter(t=>!t.odobreno).length,m=$('#price');$('#price-broj').textContent=price.length?`Čeka odobrenje: ${c}. Objavljeno: ${price.length-c}.`:'Još nema poslatih priča.';m.replaceChildren();
 for(const t of[...price].sort((a,b)=>a.odobreno-b.odobreno)){const f=el('form',{className:'obrazac',noValidate:true}),P={};let fotke=[...t.fotke];
  const polje=(k,ime,o,vrsta='input')=>{P[k]=el(vrsta,{value:t[k]??'',...o});f.append(el('label',{className:o.ceo?'ceo':''},ime,P[k]))};
  polje('naslov','Naslov',{maxLength:90,ceo:1});polje('ime','Potpis',{maxLength:60});polje('instagram','Instagram',{maxLength:40});polje('trka','Trka',{maxLength:80});polje('grad','Grad (kao u kalendaru)',{maxLength:60});polje('tekst','Tekst',{rows:12,maxLength:8000,ceo:1},'textarea');
  const s=el('div',{className:'ceo slike-izbor'});f.append(s);for(const id of t.fotke){const i=el('img',{alt:'Slika uz priču'}),b=el('button',{type:'button'},'Izbaci'),g=el('figure',{},i,b);b.onclick=()=>{fotke=fotke.filter(x=>x!==id);g.remove()};s.append(g);fetch(PR+'?slika='+id,{headers:{authorization:'Bearer '+encodeURIComponent(loz)}}).then(r=>r.ok?r.blob():0).then(b=>{if(b)i.src=URL.createObjectURL(b)}).catch(()=>{})}
  f.append(el('p',{className:'ceo'},`Poslao: ${t.mejl}, ${t.poslato.split('-').reverse().join('.')}.`));
  const da=el('button',{className:'dugme'},t.odobreno?'Sačuvaj izmene':'Odobri i objavi'),ne=el('button',{type:'button',className:'dugme obris'},'Obriši'),st=el('p',{className:'poruka'});st.setAttribute('role','status');f.append(el('div',{className:'red-dugmadi'},da,ne,t.odobreno?'Objavljeno':''),st);
  f.onsubmit=async e=>{e.preventDefault();da.disabled=true;try{const x={id:t.id,fotke};for(const k in P)x[k]=P[k].value;const o=await zovi('POST',x,PR);Object.assign(t,o.prica,{odobreno:true});por.textContent=`Odobreno: ${t.naslov}. Na sajtu je sledećeg jutra.`;crtajPrice()}catch(x){st.textContent=x.message;da.disabled=false}};
  ne.onclick=async()=>{if(!confirm(`Obrisati priču ${t.naslov}, zajedno sa slikama?`))return;try{await zovi('DELETE',{id:t.id},PR);price=price.filter(x=>x!==t);por.textContent='Obrisano. Ako je bila objavljena, sa sajta nestaje sledećeg jutra.';crtajPrice()}catch(x){st.textContent=x.message}};
  m.append(el('div',{className:'prijavljena'},f))}}
}

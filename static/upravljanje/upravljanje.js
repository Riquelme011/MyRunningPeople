{
const $=s=>document.querySelector(s),por=$('.poruka');let loz='',svi=[];
const G={lozinka:'Lozinka nije tačna.','nema-lozinke':'Lozinka još nije podešena na Cloudflare-u, ili je kraća od 12 znakova.','nije-podeseno':'Skladište još nije napravljeno. Pokušaj ponovo za nekoliko minuta.',previse:'Previše pokušaja. Sačekaj minut.',ime:'Upiši ime i prezime.',mejl:'Mejl adresa nije ispravna.',saglasnost:'Potvrdi da je osoba pristala.'};
const zovi=async(m,x)=>{let r;try{r=await fetch('/api/ljudi',{method:m,headers:{authorization:'Bearer '+encodeURIComponent(loz),...(x?{'content-type':'application/json'}:{})},body:x?JSON.stringify(x):undefined})}catch{throw Error('Nema veze sa sajtom. Pokušaj ponovo.')}
 const o=await r.json().catch(()=>({}));if(!r.ok)throw Error(G[o.greska]||'Nešto nije u redu. Pokušaj ponovo.');return o};
const crtaj=()=>{const q=$('#trazi').value.toLowerCase(),t=$('tbody');t.replaceChildren();$('#broj').textContent=`Ukupno prijavljenih: ${svi.length}`;
 for(const l of svi.filter(l=>(l.ime+' '+l.mejl).toLowerCase().includes(q))){const r=t.insertRow();for(const x of[l.ime,l.mejl,(l.datum||'').split('-').reverse().join('.')+'.',l.izvor==='rucno'?'dodao si ti':'preko sajta'])r.insertCell().textContent=x;
  const b=document.createElement('button');b.type='button';b.className='ukloni';b.textContent='Obriši';b.setAttribute('aria-label','Obriši '+l.mejl);b.onclick=async()=>{if(!confirm(`Obrisati ${l.ime} (${l.mejl})?`))return;try{await zovi('DELETE',{mejl:l.mejl});svi=svi.filter(x=>x!==l);por.textContent='Obrisano.';crtaj()}catch(e){por.textContent=e.message}};r.insertCell().append(b)}};
$('#ulaz').onsubmit=async e=>{e.preventDefault();loz=e.target.lozinka.value;por.textContent='Otvaram…';try{svi=(await zovi('GET')).ljudi;e.target.reset();e.target.hidden=true;$('#spisak').hidden=false;por.textContent='';crtaj()}catch(x){loz='';por.textContent=x.message}};
$('#dodaj').onsubmit=async e=>{e.preventDefault();const f=e.target,l={ime:f.ime.value.trim(),mejl:f.mejl.value.trim().toLowerCase(),saglasnost:f.saglasnost.checked};try{const o=await zovi('POST',l);if(o.novo){const d=new Date().toISOString().slice(0,10);svi.unshift({...l,datum:d,izvor:'rucno'});f.reset();por.textContent='Dodato.'}else por.textContent='Ta adresa je već na spisku.';crtaj()}catch(x){por.textContent=x.message}};
$('#trazi').oninput=crtaj;
$('#csv').onclick=()=>{const c=x=>{x=String(x??'');if(/^[=+\-@\t\r]/.test(x))x="'"+x;return '"'+x.replace(/"/g,'""')+'"'};
 const t='\ufeff'+[['Ime i prezime','Mejl','Datum','Kako','Jezik'],...svi.map(l=>[l.ime,l.mejl,l.datum,l.izvor,l.jezik])].map(r=>r.map(c).join(';')).join('\r\n');
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([t],{type:'text/csv'}));a.download='prijavljeni.csv';a.click()};
}

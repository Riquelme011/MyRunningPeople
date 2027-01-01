// Nedeljni mejl preko servisa Resend. Spisak u KV skladištu LJUDI je glavni: pred svako slanje Resend se uskladi sa njim, a ko se odjavi u mejlu briše se svuda.
import { J, telo, brana, sredi } from './prijava.js';
const OD = 'My Running People <info@myrunningpeople.com>', ODGOVOR = 'info@myrunningpeople.com', SAJT = 'https://myrunningpeople.com', IME = { sr: 'MRP srpski', en: 'MRP engleski' };
const NAJVISE = 28;      // besplatan Cloudflare dozvoljava 50 spoljnih poziva po pokretanju
const cekaj = ms => new Promise(r => setTimeout(r, ms));
const beograd = d => Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Belgrade', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', hourCycle: 'h23' }).formatToParts(d).map(x => [x.type, x.value]));
export const danUBeogradu = d => { const p = beograd(d); return `${p.year}-${p.month}-${p.day}`; };

async function resend(env, metod, put, x) {
  const r = await fetch((env.RESEND_ADRESA || 'https://api.resend.com') + put, { method: metod, headers: { authorization: 'Bearer ' + env.RESEND_KLJUC.trim(), 'content-type': 'application/json', 'user-agent': 'myrunningpeople.com' }, body: x ? JSON.stringify(x) : undefined });
  const o = await r.json().catch(() => ({}));
  if (!r.ok) { const e = Error(`Resend ${r.status}: ${o.message || o.name || 'nepoznata greška'}`); e.kod = r.status; throw e; }
  return o;
}
async function grupe(env) {
  const g = (await resend(env, 'GET', '/segments')).data || [], out = {};
  for (const j of ['sr', 'en']) { const n = g.find(x => x.name === IME[j]); out[j] = n?.id; }
  return out;
}
async function grupa(env, sve, j) { return sve[j] ||= (await resend(env, 'POST', '/segments', { name: IME[j] })).id; }

export async function spisak(env) {
  const out = new Map(); let cursor;
  do { const l = await env.LJUDI.list({ prefix: 'p:', cursor }); for (const k of l.keys) out.set(k.name.slice(2), k.metadata?.jezik === 'en' ? 'en' : 'sr'); cursor = l.list_complete ? null : l.cursor; } while (cursor);
  return out;
}
const brisi = (env, m) => resend(env, 'DELETE', '/contacts/' + encodeURIComponent(m)).catch(e => { if (e.kod !== 404) throw e; });

// Brisanja idu prva, da niko ko se odjavio ne dobije mejl. Vraća koliko promena je ostalo za sledeći put.
export async function uskladi(env) {
  const ljudi = await spisak(env), kod = []; let posle = '';
  for (;;) { const l = await resend(env, 'GET', '/contacts?limit=100' + (posle ? '&after=' + posle : '')); kod.push(...(l.data || [])); if (!l.has_more || !l.data?.length) break; posle = l.data.at(-1).id; }
  const van = [], tamo = new Set();
  for (const c of kod) { const m = c.email.toLowerCase(); if (c.unsubscribed) { await env.LJUDI.delete('p:' + m); ljudi.delete(m); van.push(m); } else if (!ljudi.has(m)) van.push(m); else tamo.add(m); }
  const novi = [...ljudi].filter(([m]) => !tamo.has(m)); let n = 0;
  for (const m of van) { if (n >= NAJVISE) break; await brisi(env, m); n++; await cekaj(120); }
  const g = novi.length ? await grupe(env) : {}; let dodato = 0;
  for (const [m, j] of novi) { if (n >= NAJVISE) break; await resend(env, 'POST', '/contacts', { email: m, unsubscribed: false, segments: [{ id: await grupa(env, g, j) }] }); n++; dodato++; await cekaj(120); }
  return { brisanja: Math.max(0, van.length - NAJVISE), novih: novi.length - dodato, ljudi };
}
// Zovu ih prijava i odjava, u pozadini. Ako ne uspe, isto uradi noćno usklađivanje.
export async function dodajKontakt(env, m, j) { if (!env.RESEND_KLJUC) return; try { await brisi(env, m); const g = await grupe(env); await resend(env, 'POST', '/contacts', { email: m, unsubscribed: false, segments: [{ id: await grupa(env, g, j) }] }); } catch (e) { console.error('resend dodavanje', e.message); } }
export async function skiniKontakt(env, m) { if (!env.RESEND_KLJUC) return; try { await brisi(env, m); } catch (e) { console.error('resend brisanje', e.message); } }

const cist = s => String(s ?? '').normalize('NFC').replace(/\r\n?/g, '\n').replace(/[\u0000-\u0009\u000b-\u001f\u007f]/g, ' ').trim().slice(0, 2000);
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/\{/g, '&#123;');
async function sastavi(env, j, uvod, zaSve) {
  const r = await env.ASSETS.fetch(new Request(`${SAJT}/mejl/${j}/`)); if (!r.ok) throw Error('Mejl nije sastavljen: ' + r.status);
  let h = await r.text(); const dan = /data-dan="(\d{4}-\d\d-\d\d)"/.exec(h)?.[1], tema = /<title>([^<]*)<\/title>/.exec(h)?.[1];
  if (!dan || !tema || Date.now() - Date.parse(dan) > 3 * 864e5) throw Error('Sajt se nije osvežio, pa bi mejl bio zastareo.');
  const u = uvod ? '<tr><td style="padding:28px 28px 0">' + uvod.split(/\n{2,}/).map(p => `<p style="margin:0 0 12px;font-family:Arial,Helvetica,sans-serif;font-size:17px;line-height:26px;color:#221512">${esc(p).replace(/\n/g, '<br>')}</p>`).join('') + '</td></tr>' : '';
  h = h.replace('<!--UVOD-->', () => u);
  if (zaSve) { const pre = h; h = h.replace(/href="[^"]*" data-odjava/, 'href="{{{RESEND_UNSUBSCRIBE_URL}}}"'); if (h === pre) throw Error('U mejlu nema linka za odjavu.'); }
  return { html: h, tema: tema.replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>') };
}
const stanje = async env => (await env.LJUDI.get('m:stanje', 'json')) || { ukljuceno: false, proba: '', poslato: '', broj: 0, greska: '' };
const upisi = (env, s) => env.LJUDI.put('m:stanje', JSON.stringify(s));

export async function posalji(env, sada = new Date()) {
  const s = await stanje(env), dan = danUBeogradu(sada);
  if (!s.ukljuceno || s.poslato === dan) return 'preskočeno';
  try {
    const u = await uskladi(env); if (u.brisanja) throw Error('Previše odjava odjednom, pokušaj ponovo.');
    const uvod = cist(await env.LJUDI.get('m:uvod')), g = await grupe(env), poslato = (s.delovi?.dan === dan && s.delovi.jezici) || []; let broj = 0;
    for (const j of ['sr', 'en']) {
      const n = [...u.ljudi.values()].filter(x => x === j).length; if (!n || !g[j] || poslato.includes(j)) continue;
      const m = await sastavi(env, j, j === 'sr' ? uvod : '', true);
      poslato.push(j); s.delovi = { dan, jezici: poslato }; await upisi(env, s);          // prvo zapisano, pa poslato: bolje da mejl izostane nego da stigne dvaput
      try { await resend(env, 'POST', '/broadcasts', { name: `Nedeljni mejl ${dan} ${j}`, segment_id: g[j], from: OD, reply_to: ODGOVOR, subject: m.tema, html: m.html, send: true }); } catch (e) { if (e.kod) poslato.pop(); throw e; }      // jasno odbijeno: sme ponovo za 20 minuta
      broj += n;
    }
    s.poslato = dan; s.broj = broj; s.greska = ''; delete s.delovi; await upisi(env, s); await env.LJUDI.delete('m:uvod'); return 'poslato ' + broj;
  } catch (e) { s.greska = `${dan}: ${e.message}`.slice(0, 300); await upisi(env, s); console.error('nedeljni mejl', e.message); return 'greška'; }
}
// Četvrtkom u 18 h po Beogradu, i leti i zimi: Cloudflare zna samo za UTC, pa se javlja u oba moguća sata. Ostalim danima samo usklađuje spisak.
export async function raspored(env, kad) {
  if (!env.RESEND_KLJUC || !env.LJUDI) return;
  if (new Date(kad).getUTCHours() === 11) return javiTrke(env);      // u podne: organizatorima čije su trke jutros izašle
  const d = new Date(kad), cet = new Intl.DateTimeFormat('en-US', { timeZone: 'Europe/Belgrade', weekday: 'short' }).format(d) === 'Thu';
  if (cet && d.getUTCHours() >= 16) return +beograd(d).hour === 18 ? posalji(env, d) : undefined;
  try { await uskladi(env); } catch (e) { console.error('resend usklađivanje', e.message); }
}
export async function mejlStanje(env) { const s = env.LJUDI ? await stanje(env) : {}; return J({ greska: !!s.greska }); }

export async function mejlUprava(request, env) {
  const ne = await brana(request, env); if (ne) return ne;
  const s = await stanje(env);
  if (request.method === 'GET') {
    let domen = ''; if (env.RESEND_KLJUC) try { domen = (await resend(env, 'GET', '/domains')).data?.find(x => x.name === 'myrunningpeople.com')?.status || 'nema'; } catch (e) { domen = e.message; }
    return J({ ...s, delovi: undefined, kljuc: !!env.RESEND_KLJUC, domen, uvod: (await env.LJUDI.get('m:uvod')) || '', ljudi: (await spisak(env)).size });
  }
  if (request.method !== 'POST') return J({ greska: 'metod' }, 405);
  const x = await telo(request, 4000); if (!x) return J({ greska: 'telo' }, 400);
  if (x.radnja === 'uvod') { const u = cist(x.uvod); if (u) await env.LJUDI.put('m:uvod', u); else await env.LJUDI.delete('m:uvod'); return J({ ok: true }); }
  if (x.radnja === 'iskljuci') { s.ukljuceno = false; await upisi(env, s); return J({ ok: true }); }
  if (!env.RESEND_KLJUC) return J({ greska: 'bez-kljuca' }, 503);
  if (x.radnja === 'proba') {
    const m = sredi(x.mejl).toLowerCase(); if (!/^\S+@\S+\.\S+$/.test(m) || m.length > 160) return J({ greska: 'mejl' }, 400);
    try { const t = await sastavi(env, x.jezik === 'en' ? 'en' : 'sr', x.jezik === 'en' ? '' : cist(await env.LJUDI.get('m:uvod')), false); await resend(env, 'POST', '/emails', { from: OD, reply_to: ODGOVOR, to: [m], subject: 'Proba: ' + t.tema, html: t.html }); }
    catch (e) { return J({ greska: 'resend', opis: e.message.slice(0, 200) }, 502); }
    s.proba = danUBeogradu(new Date()); await upisi(env, s); return J({ ok: true });
  }
  if (x.radnja === 'ukljuci') { if (!s.proba) return J({ greska: 'prvo-proba' }, 409); s.ukljuceno = true; s.greska = ''; await upisi(env, s); return J({ ok: true }); }
  return J({ greska: 'telo' }, 400);
}

// Autoru priče, jednom, kad je vlasnik odobri. Stiže sutradan u podne, kad je strana sigurno na sajtu.
const adresaPrice = p => { const s = p.naslov.toLowerCase().replace(/đ/g, 'dj').normalize('NFKD').replace(/[^\x00-\x7f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); return `${s.slice(0, 60).replace(/^-+|-+$/g, '') || 'prica'}-${p.id.slice(0, 4)}`; };
export async function javiAutoru(env, p, sada = new Date()) {
  if (!env.RESEND_KLJUC) return false;
  const s = adresaPrice(p), l = `https://myrunningpeople.com/blog/${s}/`, e = t => t.replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`), kad = new Date(Date.parse(danUBeogradu(sada) + 'T11:00:00Z') + 864e5);
  const dugme = (h, t) => `<p><a href="${h}" style="display:inline-block;padding:13px 20px;background:#ffd91a;color:#221512;font-weight:bold;text-decoration:none;border-radius:6px">${t}</a></p>`;
  const html = `<div style="font:17px/1.5 Arial,sans-serif;color:#221512;max-width:560px"><p>Zdravo,</p><p>tvoja priča „${e(p.naslov)}“ je na sajtu. Hvala ti, nekome će baš ona pomoći da se odluči za trku.</p>${dugme(l, 'Otvori svoju priču')}<p>Podeli je sa ekipom, ili stavi na Story sliku koju smo napravili za tebe:</p>${dugme(`https://myrunningpeople.com/slike/story/prica-${s}.jpg`, 'Slika za Story')}<p>Ako nas označiš, @myrunningpeople, delimo i mi tvoj Story.</p><p>Ako želiš nešto da izmeniš ili da priču skinemo, samo odgovori na ovaj mejl.</p><p>Rista, My Running People</p></div>`;
  try { await resend(env, 'POST', '/emails', { from: OD, reply_to: ODGOVOR, to: [p.mejl], subject: 'Tvoja priča je na sajtu', html, scheduled_at: kad.toISOString() }); return true; } catch (x) { console.error('mejl autoru', x.message); return false; }
}

// Onome ko je prijavio trku, jednom. Adresa čeka najviše 7 dana: poruka ide tek kad se trka pojavi u prijave-trka.json, dakle kad njena strana stvarno postoji.
export async function zakaziTrku(env, t) {
  if (!env.RESEND_KLJUC) return false;
  await env.LJUDI.put('jt:' + t.id, JSON.stringify(t), { expirationTtl: 7 * 86400 }); return true;
}
export function mejlTrka(t, slug) {
  const en = t.jezik === 'en', e = s => s.replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`), n = e(t.naziv), l = `${SAJT}/${en ? 'en/race' : 'trka'}/${slug}/`;
  const dugme = (h, x) => `<p><a href="${h}" style="display:inline-block;padding:13px 20px;background:#ffd91a;color:#221512;font-weight:bold;text-decoration:none;border-radius:6px">${x}</a></p>`;
  const telo = en
    ? `<p>Hi,</p><p>${n} is now in our calendar. Thank you for sending it.</p>${dugme(l, 'Open the race page')}<p>Feel free to share the page with your runners. It has everything for the trip: entry, places to stay, transport and things to see.</p><p>If something needs fixing, such as the date, distances or link, just reply to this email.</p>`
    : `<p>Zdravo,</p><p>trka „${n}“ je u našem kalendaru. Hvala na prijavi.</p>${dugme(l, 'Otvori stranu trke')}<p>Slobodno je podeli sa trkačima. Na njoj je sve za put: prijava, smeštaj, prevoz i šta da se obiđe. Napravili smo i sliku za Story:</p>${dugme(`${SAJT}/slike/story/${slug}.jpg`, 'Slika za Story')}<p>Ako nas označiš, @myrunningpeople, delimo i mi tvoj Story.</p><p>Ako treba nešto da se ispravi, datum, dužine ili link, samo odgovori na ovaj mejl.</p>`;
  return { subject: en ? 'Your race is on My Running People' : 'Tvoja trka je na sajtu', html: `<div style="font:17px/1.5 Arial,sans-serif;color:#221512;max-width:560px">${telo}<p>Rista, My Running People</p></div>` };
}
export async function javiTrke(env) {
  const k = (await env.LJUDI.list({ prefix: 'jt:' })).keys.slice(0, NAJVISE); if (!k.length) return 0;
  const r = await env.ASSETS.fetch(new Request(SAJT + '/prijave-trka.json')); if (!r.ok) return 0;
  const strane = await r.json(); let n = 0;
  for (const { name } of k) {
    const t = await env.LJUDI.get(name, 'json'), slug = t && strane[t.id]; if (!slug) continue;
    try { await resend(env, 'POST', '/emails', { from: OD, reply_to: ODGOVOR, to: [t.mejl], ...mejlTrka(t, slug) }); await env.LJUDI.delete(name); n++; } catch (x) { console.error('mejl organizatoru', x.message); }
  }
  return n;
}

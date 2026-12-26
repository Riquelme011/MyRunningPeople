// Zatvorene ekipe (/tim/): ko ima tajni link može da se prijavi, a sa linkom organizatora i da vodi ekipu.
// KV: z:<kod> je ekipa, c:<kod>:<id> je član. Podaci člana su u metadata, da jedan spisak pročita sve odjednom.
import { J, isti, telo, previse, sredi, brana } from './prijava.js';
import { danUBeogradu } from './mejl.js';
const NAJVISE = 300, GODINA = 366 * 86400, UUID = /^[0-9a-f-]{36}$/, SATI = [16, 17, 18, 19], VIKEND = [8, 9, 10, 17], DAN = /^\d{4}-\d\d-\d\d$/;
const tajna = () => { const b = crypto.getRandomValues(new Uint8Array(15)); return btoa(String.fromCharCode(...b)).replace(/\+/g, '-').replace(/\//g, '_'); };
const plus = (d, n) => new Date(Date.parse(d) + n * 864e5).toISOString().slice(0, 10);
export function sledeci(t, danas) {             // prvi datum koji nije prošao; jednokratni posle svog dana nestaje
  if (t.datum >= danas) return t.datum;
  return t.svake ? plus(t.datum, Math.ceil((Date.parse(danas) - Date.parse(t.datum)) / 6048e5) * 7) : null;
}
export function procitajClana(x, mesta) {
  const niz = (a, da) => [...new Set((Array.isArray(a) ? a : []).map(Number).filter(n => da.includes(n)))].sort((a, b) => a - b);
  const o = { i: sredi(x.ime).slice(0, 40), m: sredi(x.mesto).slice(0, 40), p: +x.puta, d: niz(x.dani, [1, 2, 3, 4, 5, 6, 7]), s: niz(x.sati, SATI), v: niz(x.vikend, VIKEND), n: +x.nivo };
  if (o.i.length < 2) return { greska: 'ime' };
  if (mesta.length ? !mesta.includes(o.m) : o.m) return { greska: 'mesto' };
  if (![1, 2, 3].includes(o.p)) return { greska: 'puta' };
  if (!o.d.length) return { greska: 'dani' };
  if (!o.d.some(d => d < 6)) o.s = []; else if (!o.s.length) return { greska: 'sati' };
  if (!o.d.some(d => d > 5)) o.v = []; else if (!o.v.length) return { greska: 'vikend' };
  if (![1, 2, 3, 4].includes(o.n)) return { greska: 'nivo' };
  return o;
}
async function clanovi(env, kod) {
  const v = new Map(); let cursor;
  do { const l = await env.LJUDI.list({ prefix: `c:${kod}:`, cursor }); for (const k of l.keys) if (k.metadata) v.set(k.name.slice(-36), k.metadata); cursor = l.list_complete ? null : l.cursor; } while (cursor);
  return v;
}
function slika(e, svi, id, vodja) {              // šta vidi onaj ko pita: brojevi za sve, imena samo za dolaske, ostalo samo organizator
  const danas = danUBeogradu(new Date()), mreza = {}, ja = id && svi.get(id);
  for (const c of svi.values()) for (const d of c.d) for (const s of d > 5 ? c.v || [] : c.s) { const m = mreza[c.m] ||= {}; m[d + '-' + s] = (m[d + '-' + s] || 0) + 1; }
  const termini = e.termini.map(t => ({ ...t, datum: sledeci(t, danas) })).filter(t => t.datum).sort((a, b) => (a.datum + a.vreme).localeCompare(b.datum + b.vreme))
    .map(t => { const k = t.id + '|' + t.datum; return { ...t, dolaze: [...svi.values()].filter(c => c.k?.includes(k)).map(c => c.i), ja: !!ja?.k?.includes(k) }; });
  const lep = c => ({ ime: c.i, mesto: c.m, puta: c.p, dani: c.d, sati: c.s, vikend: c.v || [], nivo: c.n });
  return J({ naziv: e.naziv, uvod: e.uvod, mesta: e.mesta, cilj: e.cilj, grupa: ja || vodja ? e.grupa : '', broj: svi.size, mreza, termini, ja: ja ? lep(ja) : null, id: ja ? id : null, vodja,
    clanovi: vodja ? [...svi].map(([k, c]) => ({ id: k, ...lep(c), datum: c.u })) : undefined });
}
export async function tim(request, env) {
  if (!env.LJUDI) return J({ greska: 'nije-podeseno' }, 503);
  if (request.method !== 'GET' && !isti(request)) return J({ greska: 'zabranjeno' }, 403);
  const [kod, kljuc] = (request.headers.get('x-tim') || '').split('.'), e = /^[\w-]{20}$/.test(kod) ? await env.LJUDI.get('z:' + kod, 'json') : null;
  // Ko ima pravi kod nije ograničen po IP adresi, jer cela kancelarija deli jednu.
  if (!e) return await previse(env, request, 'tim') ? J({ greska: 'previse' }, 429) : J({ greska: 'nema' }, 404);
  const vodja = !!kljuc && kljuc === e.vodja; if (kljuc && !vodja && await previse(env, request, 'tim')) return J({ greska: 'previse' }, 429);
  let id = request.headers.get('x-clan'); if (!UUID.test(id || '')) id = null;
  const put = i => `c:${kod}:${i}`, svi = await clanovi(env, kod);
  if (id) { const { value, metadata } = await env.LJUDI.getWithMetadata(put(id)); if (value !== null && metadata) svi.set(id, metadata); }    // spisak ume da kasni do minut
  const upisi = async (i, c) => { await env.LJUDI.put(put(i), '1', { metadata: c, expirationTtl: GODINA }); svi.set(i, c); };
  if (request.method === 'GET') return slika(e, svi, id, vodja);
  if (request.method !== 'POST') return J({ greska: 'metod' }, 405);
  const x = await telo(request, 3000), danas = danUBeogradu(new Date()); if (!x) return J({ greska: 'telo' }, 400);
  if (x.radnja === 'clan') {
    const c = procitajClana(x, e.mesta); if (c.greska) return J(c, 400);
    const pre = id && svi.get(id); if (!pre) { if (svi.size >= NAJVISE) return J({ greska: 'puno' }, 503); id = crypto.randomUUID(); }
    await upisi(id, { ...c, u: pre?.u || danas, k: pre?.k || [] }); return slika(e, svi, id, vodja);
  }
  if (x.radnja === 'izlazim') { if (id) { await env.LJUDI.delete(put(id)); svi.delete(id); } return slika(e, svi, null, vodja); }
  if (x.radnja === 'dolazim') {
    const c = id && svi.get(id), t = e.termini.find(t => t.id === x.termin), d = t && sledeci(t, danas); if (!c) return J({ greska: 'prvo-prijava' }, 409); if (!d) return J({ greska: 'termin' }, 404);
    const k = (c.k || []).filter(y => y.split('|')[1] >= danas && y !== t.id + '|' + d); if (x.da === true) k.push(t.id + '|' + d);
    await upisi(id, { ...c, k: k.slice(-10) }); return slika(e, svi, id, vodja);
  }
  if (!vodja) return J({ greska: 'zabranjeno' }, 403);
  if (x.radnja === 'ekipa') {
    e.uvod = sredi(x.uvod).slice(0, 400); e.cilj = Math.min(200, Math.max(2, Math.round(+x.cilj) || 10));
    const mesta = [...new Set(String(x.mesta ?? '').split(',').map(m => sredi(m).slice(0, 40)).filter(Boolean))].slice(0, 12); e.mesta = mesta.length > 1 ? mesta : [];
    const g = sredi(x.grupa).slice(0, 300); if (g) try { const u = new URL(/^https?:\/\//i.test(g) ? g : 'https://' + g); if (u.protocol !== 'https:' || !u.hostname.includes('.') || u.username) throw 0; e.grupa = u.href; } catch { return J({ greska: 'grupa' }, 400); } else e.grupa = '';
  } else if (x.radnja === 'termin') {
    const t = { id: tajna().slice(0, 6), datum: String(x.datum), vreme: String(x.vreme), mesto: sredi(x.mesto).slice(0, 120), svake: x.svake === true };
    if (!DAN.test(t.datum) || isNaN(Date.parse(t.datum)) || t.datum < danas || t.datum > plus(danas, 180)) return J({ greska: 'datum' }, 400);
    if (!/^([01]\d|2[0-3]):[0-5]\d$/.test(t.vreme)) return J({ greska: 'vreme' }, 400); if (t.mesto.length < 3) return J({ greska: 'start' }, 400);
    e.termini = e.termini.filter(t => sledeci(t, danas)); if (e.termini.length >= 12) return J({ greska: 'termini' }, 400); e.termini.push(t);
  } else if (x.radnja === 'termin-brisi') e.termini = e.termini.filter(t => t.id !== x.termin);
  else if (x.radnja === 'clan-brisi') { if (!UUID.test(x.clan)) return J({ greska: 'telo' }, 400); await env.LJUDI.delete(put(x.clan)); svi.delete(x.clan); return slika(e, svi, id, vodja); }
  else return J({ greska: 'telo' }, 400);
  await env.LJUDI.put('z:' + kod, JSON.stringify(e)); return slika(e, svi, id, vodja);
}
export async function timUprava(request, env) {
  const ne = await brana(request, env); if (ne) return ne;
  if (request.method === 'GET') {
    const l = await env.LJUDI.list({ prefix: 'z:' });
    return J({ timovi: (await Promise.all(l.keys.map(async k => { const e = await env.LJUDI.get(k.name, 'json'), kod = k.name.slice(2); return e && { kod, naziv: e.naziv, vodja: e.vodja, od: e.od, broj: (await clanovi(env, kod)).size }; }))).filter(Boolean) });
  }
  const x = await telo(request); if (!x) return J({ greska: 'telo' }, 400);
  if (request.method === 'POST' && !x.kod) {
    const naziv = sredi(x.naziv).slice(0, 70); if (naziv.length < 3) return J({ greska: 'naziv-tima' }, 400);
    if ((await env.LJUDI.list({ prefix: 'z:', limit: 30 })).keys.length >= 30) return J({ greska: 'puno' }, 503);
    const kod = tajna(), e = { naziv, uvod: '', mesta: [], cilj: 10, grupa: '', termini: [], vodja: tajna(), od: danUBeogradu(new Date()) };
    await env.LJUDI.put('z:' + kod, JSON.stringify(e)); return J({ ok: true, tim: { kod, naziv, vodja: e.vodja, od: e.od, broj: 0 } });
  }
  const e = /^[\w-]{20}$/.test(x.kod) && await env.LJUDI.get('z:' + x.kod, 'json'); if (!e) return J({ greska: 'nema' }, 404);
  if (request.method === 'POST') { e.vodja = tajna(); await env.LJUDI.put('z:' + x.kod, JSON.stringify(e)); return J({ ok: true, vodja: e.vodja }); }   // stari link organizatora prestaje da važi
  if (request.method === 'DELETE') { for (const id of (await clanovi(env, x.kod)).keys()) await env.LJUDI.delete(`c:${x.kod}:${id}`); await env.LJUDI.delete('z:' + x.kod); return J({ ok: true }); }
  return J({ greska: 'metod' }, 405);
}

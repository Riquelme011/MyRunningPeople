// Priče koje šalju trkači. Tekst i slike čekaju u KV skladištu dok ih vlasnik ne odobri na /upravljanje/.
import { DRZAVE } from './trke.js';
import { javiAutoru } from './mejl.js';
import { J, isti, telo, previse, sredi, brana } from './prijava.js';
const CEKA = 60 * 86400, NAJVISE = 150, UUID = /^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/;
const tekst = s => String(s ?? '').normalize('NFC').replace(/\r\n?/g, '\n').replace(/[\u0000-\u0009\u000b-\u001f\u007f]/g, ' ').replace(/[ \t]+/g, ' ').replace(/ ?\n ?/g, '\n').replace(/\n{3,}/g, '\n\n').trim();

// Link do trčanja na Stravi. Aplikacija uz link kopira i rečenicu, pa ga vadimo iz teksta. Prazno = nije upisan, null = nije link do trčanja.
export const strava = s => { s = sredi(s).slice(0, 400); if (!s) return ''; const a = /strava\.com\/activities\/(\d{5,20})(?!\d)/i.exec(s), k = /(?:^|[\s/])strava\.app\.link\/([A-Za-z0-9]{4,30})(?![A-Za-z0-9])/i.exec(s); return a ? 'https://www.strava.com/activities/' + a[1] : k ? 'https://strava.app.link/' + k[1] : null; };
const SAVETI = ['staza', 'start', 'smestaj', 'hrana', 'savet'];
// Kratki saveti i veza sa trkom. trka_k je ključ iz kalendara; nova znači da trke kod nas još nema.
function oTrci(x) {
  const s = {}; for (const k of SAVETI) { const v = sredi(x.saveti?.[k]).slice(0, 240); if (v.length > 2) s[k] = v; }
  const o = { trka_k: /^[a-z0-9-]{3,120}$/.test(x.trka_k) ? x.trka_k : '', kad: /^20\d\d(-(0[1-9]|1[0-2]))?$/.test(x.kad) ? x.kad : '', opet: x.opet === 'da' || x.opet === 'ne' ? x.opet : '', saveti: s, nova: null };
  if (!o.trka_k && x.nova && sredi(x.trka).length > 3) { let l = sredi(x.nova.link).slice(0, 300); if (l && !/^https?:\/\//i.test(l)) l = 'https://' + l; try { l = l && new URL(l).href; } catch { l = ''; } o.nova = { drzava: DRZAVE.includes(x.nova.drzava) ? x.nova.drzava : '', link: l }; }
  return o;
}
export function procitajPricu(x) {
  const ig = sredi(x.instagram).replace(/^https?:\/\/(www\.)?instagram\.com\//i, '').replace(/^@/, '').replace(/[/?].*$/, '');
  const o = { naslov: sredi(x.naslov).slice(0, 90), ime: sredi(x.ime).slice(0, 60), trka: sredi(x.trka).slice(0, 80), grad: sredi(x.grad).slice(0, 60), instagram: ig, strava: strava(x.strava), tekst: tekst(x.tekst), ...oTrci(x) };
  if (o.naslov.length < 5) return { greska: 'naslov' };
  if (o.ime.length < 2) return { greska: 'ime' };
  if (o.nova && (!o.nova.drzava || o.grad.length < 2)) return { greska: o.nova.drzava ? 'grad' : 'drzava' };
  if ((o.tekst.length < 300 && !(o.trka && Object.keys(o.saveti).length > 1)) || o.tekst.length > 8000) return { greska: 'tekst' };
  if (ig && !/^[A-Za-z0-9._]{1,30}$/.test(ig)) return { greska: 'instagram' };
  if (o.strava === null) return { greska: 'strava' };
  const f = Array.isArray(x.fotke) ? x.fotke : []; if (f.length > 4 || !f.every(i => UUID.test(i))) return { greska: 'fotke' };
  return { ...o, fotke: [...new Set(f)] };
}

// Pregledač smanji sliku i pošalje je kao JPEG. Dok priča nije odobrena, vidi je samo vlasnik.
export async function novaSlika(request, env) {
  if (!env.LJUDI) return J({ greska: 'nije-podeseno' }, 503);
  if (!isti(request)) return J({ greska: 'zabranjeno' }, 403);
  if (+request.headers.get('content-length') > 9e5) return J({ greska: 'velika' }, 413);
  if (await previse(env, request, 'slika')) return J({ greska: 'previse' }, 429);
  const b = await request.arrayBuffer(), z = new Uint8Array(b, 0, Math.min(3, b.byteLength));
  if (b.byteLength > 9e5) return J({ greska: 'velika' }, 413);
  if (b.byteLength < 500 || z[0] !== 0xff || z[1] !== 0xd8 || z[2] !== 0xff) return J({ greska: 'fotke' }, 400);
  const id = crypto.randomUUID(); await env.LJUDI.put('f:' + id, b, { metadata: { s: 'ceka' }, expirationTtl: CEKA }); return J({ id });
}

export async function novaPrica(request, env) {
  if (!env.LJUDI) return J({ greska: 'nije-podeseno' }, 503);
  if (!isti(request)) return J({ greska: 'zabranjeno' }, 403);
  if (await previse(env, request, 'prica')) return J({ greska: 'previse' }, 429);
  const x = await telo(request, 16000); if (!x) return J({ greska: 'telo' }, 400);
  if (x.sajt) return J({ ok: true });
  const o = procitajPricu(x); if (o.greska) return J(o, 400);
  const mejl = sredi(x.mejl).slice(0, 160); if (!/^\S+@\S+\.\S+$/.test(mejl)) return J({ greska: 'mejl' }, 400);
  if (x.saglasnost !== true) return J({ greska: 'saglasnost' }, 400);
  if ((await env.LJUDI.list({ prefix: 's:', limit: NAJVISE })).keys.length >= NAJVISE) return J({ greska: 'puno' }, 503);
  await env.LJUDI.put('s:' + crypto.randomUUID(), JSON.stringify({ ...o, mejl, poslato: new Date().toISOString().slice(0, 10) }), { metadata: { s: 'ceka' }, expirationTtl: CEKA });
  return J({ ok: true });
}

export async function svePrice(env, stanje) {
  const k = []; let cursor;
  do { const l = await env.LJUDI.list({ prefix: 's:', cursor }); k.push(...l.keys); cursor = l.list_complete ? null : l.cursor; } while (cursor);
  const v = await Promise.all(k.filter(x => !stanje || x.metadata?.s === stanje).map(async x => { const o = await env.LJUDI.get(x.name, 'json'); return o && { ...o, id: x.name.slice(2), odobreno: x.metadata?.s === 'da' }; }));
  return { price: v.filter(Boolean), ceka: k.filter(x => x.metadata?.s !== 'da').length };
}
// Javno: samo odobrene, bez mejla. Odavde ih čita sajt.py kad Cloudflare pravi sajt, pa ne ulaze u GitHub.
export async function odobrenePrice(env) {
  if (!env.LJUDI) return J({ greska: 'nije-podeseno' }, 503);
  const { price, ceka } = await svePrice(env, 'da'); return J({ price: price.map(({ mejl, odobreno, ...p }) => p), ceka });
}

export async function slikaPrice(p, env) {
  const id = p.slice(13, -4), { value, metadata } = UUID.test(id) && env.LJUDI ? await env.LJUDI.getWithMetadata('f:' + id, 'arrayBuffer') : {};
  if (!value || metadata?.s !== 'da') return new Response('Nema slike', { status: 404, headers: { 'cache-control': 'no-store' } });
  return new Response(value, { headers: { 'content-type': 'image/jpeg', 'cache-control': 'public, max-age=86400', 'x-content-type-options': 'nosniff' } });
}

export async function priceUprava(request, env) {
  const ne = await brana(request, env); if (ne) return ne;
  const slika = new URL(request.url).searchParams.get('slika');
  if (request.method === 'GET' && slika) { const b = UUID.test(slika) && await env.LJUDI.get('f:' + slika, 'arrayBuffer'); return b ? new Response(b, { headers: { 'content-type': 'image/jpeg', 'cache-control': 'no-store' } }) : J({ greska: 'nema' }, 404); }
  if (request.method === 'GET') return J(await svePrice(env));
  const x = await telo(request, 16000); if (!x || !UUID.test(x.id)) return J({ greska: 'telo' }, 400);
  const stara = await env.LJUDI.get('s:' + x.id, 'json'); if (!stara) return J({ greska: 'nema' }, 404);
  if (request.method === 'DELETE') { for (const f of stara.fotke) await env.LJUDI.delete('f:' + f); await env.LJUDI.delete('s:' + x.id); return J({ ok: true }); }
  if (request.method === 'POST') {
    const o = procitajPricu({ ...stara, ...x }); if (o.greska) return J(o, 400);
    if (!o.fotke.every(f => stara.fotke.includes(f))) return J({ greska: 'fotke' }, 400);
    const ostaju = [];
    for (const f of o.fotke) { const b = await env.LJUDI.get('f:' + f, 'arrayBuffer'); if (b) { await env.LJUDI.put('f:' + f, b, { metadata: { s: 'da' } }); ostaju.push(f); } }
    for (const f of stara.fotke) if (!ostaju.includes(f)) await env.LJUDI.delete('f:' + f);
    const nova = { ...o, fotke: ostaju, mejl: stara.mejl, poslato: stara.poslato, objavljeno: stara.objavljeno || new Date().toISOString().slice(0, 10) };   // mejl ostaje da bi autor mogao da traži brisanje
    await env.LJUDI.put('s:' + x.id, JSON.stringify(nova), { metadata: { s: 'da' } });
    const javljeno = x.javi === true && !stara.objavljeno ? await javiAutoru(env, { ...nova, id: x.id }) : null;
    return J({ ok: true, prica: nova, javljeno });
  }
  return J({ greska: 'metod' }, 405);
}

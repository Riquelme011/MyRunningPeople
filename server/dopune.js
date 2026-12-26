// Dopune podataka za trke koje su već u kalendaru. d:<uuid> čeka vlasnika, a:<slug> je odobreno i osvezi.py ga svake noći upisuje u podaci/dopune.json.
import { J, isti, telo, previse, sredi, brana } from './prijava.js';
import { duzine } from './trke.js';
import { danUBeogradu } from './mejl.js';
const SLUG = /^[a-z0-9-]{3,120}$/, NAJVISE = 200;
export function procitajDopunu(x, vlasnik) {
  const o = { duzine: duzine(x.duzine), vreme: sredi(x.vreme), start: sredi(x.start).slice(0, 100), link: sredi(x.link).slice(0, 300) };
  if (o.vreme && !/^([01]\d|2[0-3]):[0-5]\d$/.test(o.vreme)) return { greska: 'vreme' };
  if (sredi(x.duzine) && !o.duzine.length) return { greska: 'duzine' };
  if (o.link) { if (!/^https?:\/\//i.test(o.link)) o.link = 'https://' + o.link; try { const u = new URL(o.link); if (!/^https?:$/.test(u.protocol) || !u.hostname.includes('.') || u.username) throw 0; o.link = u.href; } catch { return { greska: 'link' }; } }
  if (vlasnik) {
    o.datum = sredi(x.datum); if (o.datum && (!/^\d{4}-\d\d-\d\d$/.test(o.datum) || isNaN(Date.parse(o.datum)) || new Date(o.datum).toISOString().slice(0, 10) !== o.datum || o.datum < danUBeogradu(new Date()))) return { greska: 'datum' };
    o.skloni = x.skloni === true;
  } else o.poruka = sredi(x.poruka).slice(0, 500);
  if (!o.duzine.length && !o.vreme && !o.start && !o.link && !o.poruka && !o.datum && !o.skloni) return { greska: 'prazno' };
  return o;
}
async function sve(env, prefiks) {
  const k = []; let cursor;
  do { const l = await env.LJUDI.list({ prefix: prefiks, cursor }); k.push(...l.keys); cursor = l.list_complete ? null : l.cursor; } while (cursor);
  return (await Promise.all(k.slice(0, 400).map(async x => { const o = await env.LJUDI.get(x.name, 'json'); return o && { ...o, id: x.name.slice(2) }; }))).filter(Boolean);
}
const trkaIz = async (env, url, slug) => { if (!SLUG.test(slug)) return null; const r = await env.ASSETS.fetch(new Request(new URL('/trke.json', url))); return r.ok ? (await r.json())[slug] : null; };
const istice = d => ({ expiration: Math.floor(Math.max(Date.parse(d), Date.now()) / 1000) + 5 * 86400 });
export async function novaDopuna(request, env) {
  if (!env.LJUDI) return J({ greska: 'nije-podeseno' }, 503);
  if (!isti(request)) return J({ greska: 'zabranjeno' }, 403);
  if (await previse(env, request, 'dopuna')) return J({ greska: 'previse' }, 429);
  const x = await telo(request, 3000); if (!x) return J({ greska: 'telo' }, 400);
  if (x.sajt) return J({ ok: true });
  const o = procitajDopunu(x, false); if (o.greska) return J(o, 400);
  const mejl = sredi(x.mejl).slice(0, 160); if (mejl && !/^\S+@\S+\.\S+$/.test(mejl)) return J({ greska: 'mejl' }, 400);
  const t = await trkaIz(env, request.url, String(x.trka)); if (!t) return J({ greska: 'nema' }, 404);
  if ((await env.LJUDI.list({ prefix: 'd:', limit: NAJVISE })).keys.length >= NAJVISE) return J({ greska: 'puno' }, 503);
  await env.LJUDI.put('d:' + crypto.randomUUID(), JSON.stringify({ ...o, mejl, trka: x.trka, ime: t.ime }), istice(t.kraj)); return J({ ok: true });
}
export async function odobreneDopune(env) {     // javno: samo podaci o trci, bez poruke i mejla
  if (!env.LJUDI) return J({ greska: 'nije-podeseno' }, 503);
  return J({ dopune: await sve(env, 'a:'), ceka: (await env.LJUDI.list({ prefix: 'd:' })).keys.length });
}
export async function dopuneUprava(request, env) {
  const ne = await brana(request, env); if (ne) return ne;
  if (request.method === 'GET') return J({ ceka: await sve(env, 'd:'), odobreno: await sve(env, 'a:') });
  const x = await telo(request, 3000); if (!x) return J({ greska: 'telo' }, 400);
  if (request.method === 'DELETE' && SLUG.test(x.trka || '')) { await env.LJUDI.delete('a:' + x.trka); return J({ ok: true }); }      // vraća trku kako je bila, i kad je sklonjena
  if (request.method === 'DELETE') { if (!/^[0-9a-f-]{36}$/.test(x.id)) return J({ greska: 'telo' }, 400); await env.LJUDI.delete('d:' + x.id); return J({ ok: true }); }
  if (request.method === 'POST') {
    const t = await trkaIz(env, request.url, String(x.trka)); if (!t) return J({ greska: 'nema' }, 404);
    const o = procitajDopunu(x, true); if (o.greska && o.greska !== 'prazno') return J(o, 400);
    if (o.greska) await env.LJUDI.delete('a:' + x.trka); else await env.LJUDI.put('a:' + x.trka, JSON.stringify(o), istice(o.datum > t.kraj ? o.datum : t.kraj));     // sve prazno = vrati kako je bilo
    if (/^[0-9a-f-]{36}$/.test(x.id)) await env.LJUDI.delete('d:' + x.id);
    return J({ ok: true, dopuna: o.greska ? null : { ...o, id: x.trka } });
  }
  return J({ greska: 'metod' }, 405);
}

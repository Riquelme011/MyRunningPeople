// Ekipe za trčanje koje se same prijave. Čekaju u KV skladištu dok ih vlasnik ne odobri na /upravljanje/.
import { J, isti, telo, previse, sredi, brana } from './prijava.js';
const DRZAVE = 'rs hr si ba me mk'.split(' '), NAJVISE = 150, CEKA = 90 * 86400;
export function procitajEkipu(x) {
  const o = { naziv: sredi(x.naziv).slice(0, 70), grad: sredi(x.grad).slice(0, 60), drzava: sredi(x.drzava), opis: sredi(x.opis).slice(0, 400), termini: sredi(x.termini).slice(0, 160), link: sredi(x.link).slice(0, 300) };
  if (o.naziv.length < 3) return { greska: 'naziv' };
  if (o.grad.length < 2) return { greska: 'grad' };
  if (!DRZAVE.includes(o.drzava)) return { greska: 'drzava' };
  if (o.opis.length < 20) return { greska: 'opis' };
  if (o.link && !/^https?:\/\//i.test(o.link)) o.link = 'https://' + o.link;
  try { const u = new URL(o.link); if (!/^https?:$/.test(u.protocol) || !u.hostname.includes('.') || u.username) throw 0; o.link = u.href; } catch { return { greska: 'link' }; }
  return o;
}
async function sve(env, stanje) {
  const k = []; let cursor;
  do { const l = await env.LJUDI.list({ prefix: 'e:', cursor }); k.push(...l.keys); cursor = l.list_complete ? null : l.cursor; } while (cursor);
  const v = await Promise.all(k.filter(x => !stanje || x.metadata?.s === stanje).map(async x => { const o = await env.LJUDI.get(x.name, 'json'); return o && { ...o, id: x.name.slice(2), odobreno: x.metadata?.s === 'da' }; }));
  return { ekipe: v.filter(Boolean), ceka: k.filter(x => x.metadata?.s !== 'da').length };
}
export async function novaEkipa(request, env) {
  if (!env.LJUDI) return J({ greska: 'nije-podeseno' }, 503);
  if (!isti(request)) return J({ greska: 'zabranjeno' }, 403);
  if (await previse(env, request, 'ekipa')) return J({ greska: 'previse' }, 429);
  const x = await telo(request, 3000); if (!x) return J({ greska: 'telo' }, 400);
  if (x.sajt) return J({ ok: true });
  const o = procitajEkipu(x); if (o.greska) return J(o, 400);
  const mejl = sredi(x.mejl).slice(0, 160); if (mejl && !/^\S+@\S+\.\S+$/.test(mejl)) return J({ greska: 'mejl' }, 400);
  if ((await env.LJUDI.list({ prefix: 'e:', limit: NAJVISE })).keys.length >= NAJVISE) return J({ greska: 'puno' }, 503);
  await env.LJUDI.put('e:' + crypto.randomUUID(), JSON.stringify({ ...o, mejl }), { metadata: { s: 'ceka' }, expirationTtl: CEKA }); return J({ ok: true });
}
export async function odobreneEkipe(env) {      // javno: samo odobrene, bez mejla
  if (!env.LJUDI) return J({ greska: 'nije-podeseno' }, 503);
  const { ekipe, ceka } = await sve(env, 'da'); return J({ ekipe: ekipe.map(({ mejl, odobreno, ...e }) => e), ceka });
}
export async function ekipeUprava(request, env) {
  const ne = await brana(request, env); if (ne) return ne;
  if (request.method === 'GET') return J(await sve(env));
  const x = await telo(request, 3000); if (!x || !/^[0-9a-f-]{36}$/.test(x.id)) return J({ greska: 'telo' }, 400);
  if (request.method === 'DELETE') { await env.LJUDI.delete('e:' + x.id); return J({ ok: true }); }
  if (request.method === 'POST') {
    if (await env.LJUDI.get('e:' + x.id) === null) return J({ greska: 'nema' }, 404);
    const o = procitajEkipu(x); if (o.greska) return J(o, 400);
    o.provereno = new Date().toISOString().slice(0, 10);
    await env.LJUDI.put('e:' + x.id, JSON.stringify(o), { metadata: { s: 'da' } }); return J({ ok: true, ekipa: o });      // mejl se ovde briše
  }
  return J({ greska: 'metod' }, 405);
}

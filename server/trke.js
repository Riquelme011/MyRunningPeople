// Trke koje prijave organizatori. Čekaju u KV skladištu dok ih vlasnik ne odobri na /upravljanje/.
import { J, isti, telo, previse, sredi, brana } from './prijava.js';
import { zakaziTrku } from './mejl.js';
export const DRZAVE = ('rs hr si ba me mk al at bg ch cz de es fr gb gr hu it pl pt ro sk tr ' +      // isti spisak kao u sajt.py i drzave.py
  'us ca mx pa cr jm cw aw ky cu gl br ar cl pe co ec py ve au nz za ma tn eg et ke tz rw bw zw mg ng sn mu ug jp kr cn hk tw th vn kh la my id sg ph in np lk bd mv ae qa sa om jo lb kw mn mo il kz uz tj dk no se fi is ie nl be ee lv lt mt am cy md ru fo ad az by ge li lu mc sm ua va').split(' ');
const NAJVISE = 200, DAN = 864e5;

export function duzine(s) {
  const out = new Set();
  for (const [x] of String(s ?? '').matchAll(/\d+(?:[.,]\d+)?/g)) {
    const [a, b] = x.split(',');                                  // "5,10" su dve dužine, a "7,5" i "21,0975" jedna
    for (const n of b?.length === 2 ? [a, b] : [x.replace(',', '.')]) { const k = Math.round(+n * 10) / 10; if (k > 0 && k <= 500) out.add(k); }
  }
  return [...out].sort((a, b) => a - b).slice(0, 8);
}

export function procitajTrku(x, sada = Date.now(), licno = false) {      // licno: upisao je vlasnik, pa dužina i link nisu obavezni
  const o = { naziv: sredi(x.naziv).slice(0, 100), datum: sredi(x.datum), vreme: sredi(x.vreme), grad: sredi(x.grad).slice(0, 60), drzava: sredi(x.drzava), duzine: duzine(x.duzine), vrsta: x.vrsta === 'trail' ? 'trail' : 'ulica', start: sredi(x.start).slice(0, 100), link: sredi(x.link).slice(0, 300) };
  if (o.naziv.length < 4) return { greska: 'naziv' };
  const t = /^\d{4}-\d\d-\d\d$/.test(o.datum) ? Date.parse(o.datum + 'T00:00:00Z') : NaN;
  if (!(t > sada - DAN && t < sada + 730 * DAN) || new Date(t).toISOString().slice(0, 10) !== o.datum) return { greska: 'datum' };
  if (!/^([01]\d|2[0-3]):[0-5]\d$/.test(o.vreme)) o.vreme = '';
  if (o.grad.length < 2) return { greska: 'grad' };
  if (!DRZAVE.includes(o.drzava)) return { greska: 'drzava' };
  if (licno) { o.licno = true; o.za = sredi(x.za).slice(0, 100); }                                      // za: naziv trke koja čeka datum
  if (!o.duzine.length && !licno) return { greska: 'duzine' };
  if (licno && !o.link) return o;
  if (o.link && !/^https?:\/\//i.test(o.link)) o.link = 'https://' + o.link;
  try { const u = new URL(o.link); if (!/^https?:$/.test(u.protocol) || !u.hostname.includes('.') || u.username) throw 0; o.link = u.href; } catch { return { greska: 'link' }; }
  return o;
}
const istice = d => ({ expiration: Math.floor(Date.parse(d + 'T00:00:00Z') / 1000) + 3 * 86400 });   // posle trke se samo briše

async function sve(env, stanje) {
  const k = []; let cursor;
  do { const l = await env.LJUDI.list({ prefix: 't:', cursor }); k.push(...l.keys); cursor = l.list_complete ? null : l.cursor; } while (cursor);
  const w = k.filter(x => !stanje || x.metadata?.s === stanje).slice(0, NAJVISE);
  const v = await Promise.all(w.map(async x => { const o = await env.LJUDI.get(x.name, 'json'); return o && { ...o, id: x.name.slice(2), odobreno: x.metadata?.s === 'da' }; }));
  return { trke: v.filter(Boolean).sort((a, b) => a.datum.localeCompare(b.datum)), ceka: k.filter(x => x.metadata?.s !== 'da').length };
}

export async function novaTrka(request, env) {
  if (!env.LJUDI) return J({ greska: 'nije-podeseno' }, 503);
  if (!isti(request)) return J({ greska: 'zabranjeno' }, 403);
  if (await previse(env, request, 'trka')) return J({ greska: 'previse' }, 429);
  const x = await telo(request); if (!x) return J({ greska: 'telo' }, 400);
  if (x.sajt) return J({ ok: true });
  const o = procitajTrku(x); if (o.greska) return J(o, 400);
  const mejl = sredi(x.mejl).slice(0, 160); if (mejl && !/^\S+@\S+\.\S+$/.test(mejl)) return J({ greska: 'mejl' }, 400);
  if ((await env.LJUDI.list({ prefix: 't:', limit: NAJVISE })).keys.length >= NAJVISE) return J({ greska: 'puno' }, 503);
  await env.LJUDI.put('t:' + crypto.randomUUID(), JSON.stringify({ ...o, mejl, jezik: x.jezik === 'en' ? 'en' : 'sr' }), { metadata: { s: 'ceka' }, ...istice(o.datum) });
  return J({ ok: true });
}

// Javno: samo odobrene trke, bez mejla. Odavde ih svake noći čita osvezi.py.
export async function odobrene(env) {
  if (!env.LJUDI) return J({ greska: 'nije-podeseno' }, 503);
  const { trke, ceka } = await sve(env, 'da');
  return J({ trke: trke.map(({ mejl, jezik, odobreno, ...t }) => t), ceka });
}

export async function trkeUprava(request, env) {
  const ne = await brana(request, env); if (ne) return ne;
  if (request.method === 'GET') return J(await sve(env));
  const x = await telo(request); if (!x) return J({ greska: 'telo' }, 400);
  if (request.method === 'POST' && !x.id) {                       // vlasnik sam dodaje trku, odmah je odobrena
    const o = procitajTrku(x, Date.now(), true), id = crypto.randomUUID(); if (o.greska) return J(o, 400);
    await env.LJUDI.put('t:' + id, JSON.stringify(o), { metadata: { s: 'da' }, ...istice(o.datum) }); return J({ ok: true, trka: { ...o, id, odobreno: true } });
  }
  if (!/^[0-9a-f-]{36}$/.test(x.id)) return J({ greska: 'telo' }, 400);
  if (request.method === 'DELETE') { await env.LJUDI.delete('t:' + x.id); await env.LJUDI.delete('jt:' + x.id); return J({ ok: true }); }
  if (request.method === 'POST') {
    const pre = await env.LJUDI.get('t:' + x.id, 'json'); if (!pre) return J({ greska: 'nema' }, 404);
    const o = procitajTrku({ ...x, za: pre.za }, Date.now(), !!pre.licno); if (o.greska) return J(o, 400);
    await env.LJUDI.put('t:' + x.id, JSON.stringify(o), { metadata: { s: 'da' }, ...istice(o.datum) });     // mejl se ovde briše
    const javljeno = x.javi === true && !pre.licno && !!pre.mejl && await zakaziTrku(env, { id: x.id, naziv: o.naziv, mejl: pre.mejl, jezik: pre.jezik });      // vlasnikove trke nemaju kome da jave
    return J({ ok: true, trka: o, javljeno });
  }
  return J({ greska: 'metod' }, 405);
}

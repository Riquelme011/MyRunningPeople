// Cloudflare sam šalje strane iz foldera dist; ovde stiže samo ono što nije strana.
import { onRequestGet } from '../functions/api/mesta.js';
import { prijava, odjava, ljudi, knjiga, rezervacija } from './prijava.js';
import { novaSlika, novaPrica, odobrenePrice, slikaPrice, priceUprava } from './price.js';
import { novaTrka, odobrene, trkeUprava } from './trke.js';
import { novaEkipa, odobreneEkipe, ekipeUprava } from './ekipe.js';
import { novaDopuna, odobreneDopune, dopuneUprava } from './dopune.js';
import { proveraTrke } from './provera.js';
import { izvestaj } from './statistika.js';
import { tim, timUprava } from './tim.js';
import { raspored, mejlUprava, mejlStanje } from './mejl.js';
import VELICINE from '../dist/velicine.json';   // pravi ga sajt.py: skladište ne kaže koliko je snimak velik
const STARE = ['myrunningpeople.riquelme011.workers.dev', 'www.myrunningpeople.com'];
// iPhone pušta snimak samo ako server ume da pošalje traženi deo (Range), a skladište za sajt šalje samo ceo fajl.
async function snimak(request, env) {
  const r = await env.ASSETS.fetch(new Request(request.url, { method: 'GET' }));
  const opseg = /^bytes=(\d*)-(\d*)$/.exec(request.headers.get('range') || ''), z = new Headers(r.headers); z.set('accept-ranges', 'bytes');
  const n = VELICINE[new URL(request.url).pathname];
  if (!r.ok || !n || !opseg || (!opseg[1] && !opseg[2])) return new Response(request.method === 'HEAD' ? null : r.body, { status: r.status, headers: z });
  let od = opseg[1] ? +opseg[1] : Math.max(0, n - +opseg[2]), kraj = opseg[1] && opseg[2] ? Math.min(+opseg[2], n - 1) : n - 1;
  if (od >= n || od > kraj) { await r.body.cancel(); return new Response(null, { status: 416, headers: { 'content-range': `bytes */${n}` } }); }
  z.set('content-range', `bytes ${od}-${kraj}/${n}`); z.set('content-length', String(kraj - od + 1));
  if (request.method === 'HEAD') { await r.body.cancel(); return new Response(null, { status: 206, headers: z }); }
  const { readable, writable } = new FixedLengthStream(kraj - od + 1);
  (async () => {
    const c = r.body.getReader(), w = writable.getWriter(); let p = 0;
    try {
      while (p <= kraj) { const { done, value } = await c.read(); if (done) break; const a = Math.max(0, od - p), b = Math.min(value.length, kraj + 1 - p); if (b > a) await w.write(value.subarray(a, b)); p += value.length; }
      await w.close(); await c.cancel();
    } catch { c.cancel().catch(() => {}); w.abort().catch(() => {}); }   // posetilac je zatvorio ili premotao snimak
  })();
  return new Response(readable, { status: 206, headers: z });
}

export default {
  async scheduled(dogadjaj, env, ctx) { ctx.waitUntil(raspored(env, dogadjaj.scheduledTime)); },
  async fetch(request, env, ctx) {
    const url = new URL(request.url), p = url.pathname, m = request.method;
    if (STARE.includes(url.hostname) && (m === 'GET' || m === 'HEAD')) return Response.redirect('https://myrunningpeople.com' + p + url.search, 301);
    if (p === '/api/mesta' && m === 'GET') return onRequestGet({ request, env });
    try {
      if (p === '/api/prijava' && m === 'POST') return await prijava(request, env, ctx);
      if (p === '/api/odjava' && m === 'POST') return await odjava(request, env, ctx);
      if (p === '/api/knjiga') return await knjiga(request, env);
      if (p === '/api/rezervacija') return await rezervacija(request, env);
      if (p === '/api/ljudi') return await ljudi(request, env, ctx);
      if (p === '/api/trka' && m === 'POST') return await novaTrka(request, env);
      if (p === '/api/odobrene' && m === 'GET') return await odobrene(env);
      if (p === '/api/prica-slika' && m === 'POST') return await novaSlika(request, env);
      if (p === '/api/prica' && m === 'POST') return await novaPrica(request, env);
      if (p === '/api/price' && m === 'GET') return await odobrenePrice(env);
      if (p === '/api/price-uprava') return await priceUprava(request, env);
      if (p.startsWith('/prica-slika/') && p.endsWith('.jpg')) return await slikaPrice(p, env);
      if (p === '/api/ekipa' && m === 'POST') return await novaEkipa(request, env);
      if (p === '/api/ekipe' && m === 'GET') return await odobreneEkipe(env);
      if (p === '/api/ekipe-uprava') return await ekipeUprava(request, env);
      if (p === '/api/dopuna' && m === 'POST') return await novaDopuna(request, env);
      if (p === '/api/dopune' && m === 'GET') return await odobreneDopune(env);
      if (p === '/api/dopune-uprava') return await dopuneUprava(request, env);
      if (p.startsWith('/izvestaj/') && m === 'GET') return await izvestaj(p, request, env);
      if (p === '/api/tim') return await tim(request, env);
      if (p === '/api/tim-uprava') return await timUprava(request, env);
      if (p === '/api/mejl-uprava') return await mejlUprava(request, env);
      if (p === '/api/mejl-stanje' && m === 'GET') return await mejlStanje(env);
      if (p === '/api/trka-provera' && m === 'POST') return await proveraTrke(request, env);
      if (p === '/api/trke-uprava') return await trkeUprava(request, env);
    } catch (e) { console.error(p, e?.message); return new Response('{"greska":"server"}', { status: 500, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } }); }
    if (p.endsWith('.mp4') && (m === 'GET' || m === 'HEAD')) return snimak(request, env);
    return env.ASSETS.fetch(request);
  },
};

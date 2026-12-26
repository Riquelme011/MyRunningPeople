// Cloudflare sam šalje strane iz foldera dist; ovde stiže samo ono što nije strana.
import { onRequestGet } from '../functions/api/mesta.js';
import { prijava, odjava, ljudi } from './prijava.js';
import { novaSlika, novaPrica, odobrenePrice, slikaPrice, priceUprava } from './price.js';
import { novaTrka, odobrene, trkeUprava } from './trke.js';
const STARE = ['myrunningpeople.riquelme011.workers.dev', 'www.myrunningpeople.com'];
export default {
  async fetch(request, env) {
    const url = new URL(request.url), p = url.pathname, m = request.method;
    if (STARE.includes(url.hostname) && (m === 'GET' || m === 'HEAD')) return Response.redirect('https://myrunningpeople.com' + p + url.search, 301);
    if (p === '/api/mesta' && m === 'GET') return onRequestGet({ request, env });
    try {
      if (p === '/api/prijava' && m === 'POST') return await prijava(request, env);
      if (p === '/api/odjava' && m === 'POST') return await odjava(request, env);
      if (p === '/api/ljudi') return await ljudi(request, env);
      if (p === '/api/trka' && m === 'POST') return await novaTrka(request, env);
      if (p === '/api/odobrene' && m === 'GET') return await odobrene(env);
      if (p === '/api/prica-slika' && m === 'POST') return await novaSlika(request, env);
      if (p === '/api/prica' && m === 'POST') return await novaPrica(request, env);
      if (p === '/api/price' && m === 'GET') return await odobrenePrice(env);
      if (p === '/api/price-uprava') return await priceUprava(request, env);
      if (p.startsWith('/prica-slika/') && p.endsWith('.jpg')) return await slikaPrice(p, env);
      if (p === '/api/trke-uprava') return await trkeUprava(request, env);
    } catch (e) { console.error(p, e?.message); return new Response('{"greska":"server"}', { status: 500, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } }); }
    return env.ASSETS.fetch(request);
  },
};

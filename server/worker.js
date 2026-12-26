// Cloudflare sam šalje strane iz foldera dist; ovde stiže samo ono što nije strana.
import { onRequestGet } from '../functions/api/mesta.js';
import { prijava, odjava, ljudi } from './prijava.js';
import { novaTrka, odobrene, trkeUprava } from './trke.js';
export default {
  async fetch(request, env) {
    const p = new URL(request.url).pathname, m = request.method;
    if (p === '/api/mesta' && m === 'GET') return onRequestGet({ request, env });
    try {
      if (p === '/api/prijava' && m === 'POST') return await prijava(request, env);
      if (p === '/api/odjava' && m === 'POST') return await odjava(request, env);
      if (p === '/api/ljudi') return await ljudi(request, env);
      if (p === '/api/trka' && m === 'POST') return await novaTrka(request, env);
      if (p === '/api/odobrene' && m === 'GET') return await odobrene(env);
      if (p === '/api/trke-uprava') return await trkeUprava(request, env);
    } catch (e) { console.error(p, e?.message); return new Response('{"greska":"server"}', { status: 500, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } }); }
    return env.ASSETS.fetch(request);
  },
};

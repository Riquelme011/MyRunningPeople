// Cloudflare sam šalje strane iz foldera dist; ovde stiže samo ono što nije strana.
import { onRequestGet } from '../functions/api/mesta.js';
export default {
  fetch(request, env) {
    if (new URL(request.url).pathname === '/api/mesta' && request.method === 'GET') return onRequestGet({ request, env });
    return env.ASSETS.fetch(request);
  },
};

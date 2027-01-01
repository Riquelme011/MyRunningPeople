// Prijave za nedeljni pregled. Spisak je u Cloudflare KV skladištu LJUDI, na nalogu vlasnika sajta, nikad u javnom repozitorijumu.
import { dodajKontakt, skiniKontakt } from './mejl.js';
export const J = (x, status = 200) => new Response(JSON.stringify(x), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex' } });
const MEJL = /^[^\s@"<>(),;:\\]{1,64}@(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,24}$/;
export const sredi = s => String(s ?? '').normalize('NFC').replace(/[\u0000-\u001f\u007f<>]/g, ' ').replace(/\s+/g, ' ').trim();
const kljuc = m => 'p:' + m;

function procitaj(x) {
  const ime = sredi(x.ime).slice(0, 80), mejl = sredi(x.mejl).toLowerCase();
  if (ime.length < 2) return { greska: 'ime' };
  if (mejl.length > 160 || !MEJL.test(mejl)) return { greska: 'mejl' };
  if (x.saglasnost !== true) return { greska: 'saglasnost' };
  return { ime, mejl };
}
export const isti = r => { const o = r.headers.get('origin'); return o ? o === new URL(r.url).origin : r.headers.get('sec-fetch-site') === 'same-origin'; };
export const telo = async (r, najvise = 2000) => {
  if (!(r.headers.get('content-type') || '').startsWith('application/json')) return null;
  const t = await r.text(); if (t.length > najvise) return null;
  try { const x = JSON.parse(t); return x && typeof x === 'object' ? x : null; } catch { return null; }
};
export const previse = async (env, r, sta) => env.OGRANICENJE ? !(await env.OGRANICENJE.limit({ key: sta + ':' + (r.headers.get('cf-connecting-ip') || '-') })).success : false;

async function upisi(env, { ime, mejl }, izvor, jezik) {
  if (await env.LJUDI.get(kljuc(mejl)) !== null) return false;
  await env.LJUDI.put(kljuc(mejl), '1', { metadata: { ime, datum: new Date().toISOString().slice(0, 10), izvor, jezik } });
  return true;
}

export async function prijava(request, env, ctx) {
  if (!env.LJUDI) return J({ greska: 'nije-podeseno' }, 503);
  if (!isti(request)) return J({ greska: 'zabranjeno' }, 403);
  if (await previse(env, request, 'prijava')) return J({ greska: 'previse' }, 429);
  const x = await telo(request); if (!x) return J({ greska: 'telo' }, 400);
  if (x.sajt) return J({ ok: true });                       // skriveno polje popunjavaju samo roboti
  const o = procitaj(x); if (o.greska) return J(o, 400);
  const jezik = x.jezik === 'en' ? 'en' : 'sr'; if (await upisi(env, o, 'sajt', jezik)) ctx.waitUntil(dodajKontakt(env, o.mejl, jezik));
  return J({ ok: true });                                   // isti odgovor i kad je adresa već upisana
}

export async function odjava(request, env, ctx) {
  if (!env.LJUDI) return J({ greska: 'nije-podeseno' }, 503);
  if (!isti(request)) return J({ greska: 'zabranjeno' }, 403);
  if (await previse(env, request, 'odjava')) return J({ greska: 'previse' }, 429);
  const x = await telo(request), m = sredi(x?.mejl).toLowerCase();
  if (!MEJL.test(m)) return J({ greska: 'mejl' }, 400);
  await env.LJUDI.delete(kljuc(m)); await env.LJUDI.delete('knj:' + m); await env.LJUDI.delete('rez:' + m); ctx.waitUntil(skiniKontakt(env, m)); return J({ ok: true });
}

// „Javi mi kad izađe knjiga“: poseban spisak, samo mejl i jezik. Nije prijava na nedeljni mejl, a briše se sam posle dve godine.
export async function knjiga(request, env) {
  if (request.method === 'GET') {
    const ne = await brana(request, env); if (ne) return ne;
    const out = []; let cursor;
    do { const l = await env.LJUDI.list({ prefix: 'knj:', cursor }); for (const k of l.keys) out.push({ mejl: k.name.slice(4), ...k.metadata }); cursor = l.list_complete ? null : l.cursor; } while (cursor);
    return J({ knjiga: out });
  }
  if (request.method !== 'POST') return J({ greska: 'metod' }, 405);
  if (!env.LJUDI) return J({ greska: 'nije-podeseno' }, 503);
  if (!isti(request)) return J({ greska: 'zabranjeno' }, 403);
  if (await previse(env, request, 'knjiga')) return J({ greska: 'previse' }, 429);
  const x = await telo(request); if (!x) return J({ greska: 'telo' }, 400);
  if (x.sajt) return J({ ok: true });
  const m = sredi(x.mejl).toLowerCase(); if (m.length > 160 || !MEJL.test(m)) return J({ greska: 'mejl' }, 400);
  await env.LJUDI.put('knj:' + m, '1', { expirationTtl: 730 * 86400, metadata: { datum: new Date().toISOString().slice(0, 10), jezik: x.jezik === 'en' ? 'en' : 'sr' } });
  return J({ ok: true });
}

// Rezervacije za „Lagano, a jako“: poseban spisak od „40 za 40“. Čuva se i jezik knjige, da se vidi koji prevod ima smisla raditi.
const KNJIGA_JEZICI = ['sr', 'en', 'ru'];
export async function rezervacija(request, env) {
  if (request.method === 'GET') {
    const ne = await brana(request, env); if (ne) return ne;
    const out = []; let cursor;
    do { const l = await env.LJUDI.list({ prefix: 'rez:', cursor }); for (const k of l.keys) out.push({ mejl: k.name.slice(4), ...k.metadata }); cursor = l.list_complete ? null : l.cursor; } while (cursor);
    return J({ rezervacije: out });
  }
  if (request.method !== 'POST') return J({ greska: 'metod' }, 405);
  if (!env.LJUDI) return J({ greska: 'nije-podeseno' }, 503);
  if (!isti(request)) return J({ greska: 'zabranjeno' }, 403);
  if (await previse(env, request, 'rezervacija')) return J({ greska: 'previse' }, 429);
  const x = await telo(request); if (!x) return J({ greska: 'telo' }, 400);
  if (x.sajt) return J({ ok: true });
  const m = sredi(x.mejl).toLowerCase(); if (m.length > 160 || !MEJL.test(m)) return J({ greska: 'mejl' }, 400);
  if (!KNJIGA_JEZICI.includes(x.knjiga)) return J({ greska: 'knjiga' }, 400);
  await env.LJUDI.put('rez:' + m, '1', { expirationTtl: 730 * 86400, metadata: { datum: new Date().toISOString().slice(0, 10), knjiga: x.knjiga } });
  return J({ ok: true });
}

export async function vlasnik(request, env) {
  const h = async s => new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)));
  const [a, b] = await Promise.all([h((request.headers.get('authorization') || '').replace(/^Bearer /, '')), h(encodeURIComponent(env.ADMIN_LOZINKA))]);
  let r = 0; for (let i = 0; i < a.length; i++) r |= a[i] ^ b[i]; return r === 0;
}

// null = prošao je; inače odgovor sa greškom
export async function brana(request, env) {
  if (!env.LJUDI) return J({ greska: 'nije-podeseno' }, 503);
  if (!env.ADMIN_LOZINKA || env.ADMIN_LOZINKA.length < 12) return J({ greska: 'nema-lozinke' }, 503);
  if (!isti(request)) return J({ greska: 'zabranjeno' }, 403);
  if (!await vlasnik(request, env)) { if (await previse(env, request, 'lozinka')) return J({ greska: 'previse' }, 429); return J({ greska: 'lozinka' }, 401); }
  return null;
}

export async function ljudi(request, env, ctx) {
  const ne = await brana(request, env); if (ne) return ne;
  if (request.method === 'GET') {
    const out = []; let cursor;
    do { const l = await env.LJUDI.list({ prefix: 'p:', cursor }); for (const k of l.keys) out.push({ mejl: k.name.slice(2), ...k.metadata }); cursor = l.list_complete ? null : l.cursor; } while (cursor);
    return J({ ljudi: out.sort((a, b) => (b.datum || '').localeCompare(a.datum || '') || a.mejl.localeCompare(b.mejl)) });
  }
  const x = await telo(request); if (!x) return J({ greska: 'telo' }, 400);
  if (request.method === 'POST') { const o = procitaj(x); if (o.greska) return J(o, 400); const jezik = x.jezik === 'en' ? 'en' : 'sr', novo = await upisi(env, o, 'rucno', jezik); if (novo) ctx.waitUntil(dodajKontakt(env, o.mejl, jezik)); return J({ ok: true, novo }); }
  if (request.method === 'DELETE') { const m = sredi(x.mejl).toLowerCase(); await env.LJUDI.delete(kljuc(m)); ctx.waitUntil(skiniKontakt(env, m)); return J({ ok: true }); }
  return J({ greska: 'metod' }, 405);
}

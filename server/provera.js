// Pomoć vlasniku na /upravljanje/: otvori link koji je stigao uz prijavu i pogleda da li na strani piše isti datum. Odluku uvek donosi on.
import { J, telo, brana, sredi } from './prijava.js';
const MESECI = ['jan|sij|gen|ene', 'feb|velj|fev', 'mar|ozuj', 'apr|trav|abr|avr', 'maj|may|svib|mai|mag', 'jun|lip|giu|jui?n', 'jul|srp|lug|juil', 'avg|aug|kolov|ago|aou', 'sep|ruj|set', 'okt|oct|listop|ott|out', 'nov|stud', 'dec|prosin|dez|dic'];
const CIR = { а: 'a', б: 'b', в: 'v', г: 'g', д: 'd', ђ: 'dj', е: 'e', ж: 'z', з: 'z', и: 'i', ј: 'j', к: 'k', л: 'l', љ: 'lj', м: 'm', н: 'n', њ: 'nj', о: 'o', п: 'p', р: 'r', с: 's', т: 't', ћ: 'c', у: 'u', ф: 'f', х: 'h', ц: 'c', ч: 'c', џ: 'dz', ш: 's' };
const MAX = 350000, CEKA = 8000;

export const ravno = s => s.toLowerCase().replace(/[а-џ]/g, c => CIR[c] ?? c).replace(/đ/g, 'dj').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/&nbsp;|&#160;|\u00a0/g, ' ').replace(/&ndash;|&#8211;|[–—]/g, '-');

export function imaDatum(strana, datum) {
  const [g, m, d] = datum.split('-').map(Number), t = strana.replace(/<[^>]{0,2000}>/g, ' ').replace(/\s+/g, ' '), M = `(?:${MESECI[m - 1]})[a-z]*\\.?`, n = x => `0?${x}`;
  const opseg = '(?:\\s?\\.?\\s?-\\s?\\d{1,2})?';                                   // „8-10 Jan“
  if (strana.includes(datum)) return true;
  if (new RegExp(`(?<!\\d)${n(d)}${opseg}\\s?[./-]\\s?${n(m)}\\s?[./-]\\s?(?:${g}|${g % 100})(?!\\d)`).test(t)) return true;
  if (new RegExp(`(?<!\\d)${n(m)}/${n(d)}/${g}(?!\\d)`).test(t)) return true;      // američki zapis
  if (!new RegExp(`(?<!\\d)${g}(?!\\d)`).test(t)) return false;
  return new RegExp(`(?<!\\d)${n(d)}(?:st|nd|rd|th)?\\s?\\.?${opseg}\\.?\\s?(?:de |of )?${M}`).test(t) || new RegExp(`(?<![a-z])${M}\\s?${n(d)}(?:st|nd|rd|th)?(?!\\d)`).test(t);
}
const imaNaziv = (strana, naziv) => { const r = ravno(naziv).split(/[^a-z0-9]+/).filter(x => x.length > 3 && !/^\d+$/.test(x) && !/^(trka|race|maraton|marathon|polumaraton|half|trail|run)$/.test(x)); return !r.length || r.some(x => strana.includes(x)); };

async function procitaj(r) {
  const c = r.body?.getReader(); if (!c) return ''; const d = new TextDecoder(); let s = '';
  while (s.length < MAX) { const { done, value } = await c.read(); if (done) break; s += d.decode(value, { stream: true }); }
  c.cancel().catch(() => {}); return s.slice(0, MAX);
}

export async function pogledaj(link, datum, naziv) {
  let u; try { u = new URL(link); } catch { return { stanje: 'ne-radi' }; }
  if (!/^https?:$/.test(u.protocol) || u.username || u.port || !/[a-z]$/i.test(u.hostname) || !u.hostname.includes('.')) return { stanje: 'ne-radi' };
  let r, s; try {
    r = await fetch(u.href, { redirect: 'follow', signal: AbortSignal.timeout(CEKA), headers: { 'user-agent': 'Mozilla/5.0 (compatible; MyRunningPeople/1.0; +https://myrunningpeople.com)', accept: 'text/html,*/*;q=0.5' } });
    if ([401, 403, 406, 429, 503].includes(r.status)) return { stanje: 'ne-da' };
    if (!r.ok) return { stanje: 'ne-radi', kod: r.status };
    if (!/html|json|text/i.test(r.headers.get('content-type') || 'text/html')) return { stanje: 'ne-cita' };
    s = ravno(await procitaj(r));
  } catch { return { stanje: 'ne-radi' }; }
  return { stanje: imaDatum(s, datum) ? 'datum' : 'bez-datuma', naziv: imaNaziv(s, naziv) };
}

export async function proveraTrke(request, env) {
  const ne = await brana(request, env); if (ne) return ne;
  const x = await telo(request); if (!x || !/^\d{4}-\d\d-\d\d$/.test(x.datum)) return J({ greska: 'telo' }, 400);
  return J(await pogledaj(sredi(x.link).slice(0, 300), x.datum, sredi(x.naziv).slice(0, 100)));
}

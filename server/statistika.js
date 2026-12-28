// Zbirni brojevi za jutarnji dashboard: /izvestaj/<ključ>. Vraća samo brojeve, nikad imena ni mejlove. Ovde stoji otisak ključa, a sam ključ zna samo zakazani zadatak.
// Posete čita iz Cloudflare Web Analytics; za to na Cloudflare-u treba tajna STATISTIKA_KLJUC (samo čitanje) i promenljiva NALOG u wrangler.jsonc.
import { J, previse } from './prijava.js';
import { danUBeogradu } from './mejl.js';
const OTISAK = 'cf9ce796ef50cc9b1180300b1e8b409a5813ec3c5f03d74efabac8dd16a9b7d4', SAJT = 'myrunningpeople.com', OD = '2026-12-27';   // pre toga su posete uglavnom iz pravljenja sajta
const pomeri = (d, n) => new Date(Date.parse(d) + n * 864e5).toISOString().slice(0, 10);
const otisak = async s => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))].map(b => b.toString(16).padStart(2, '0')).join('');
const G = 'rumPageloadEventsAdaptiveGroups', P = 'count sum { visits }';
const deo = (ime, od, dok, sta, n) => `${ime}: ${G}(limit: ${n}, filter: { date_geq: "${od}", date_leq: "${dok}", requestHost: "${SAJT}", bot: 0, AND: [{ requestPath_neq: "/upravljanje/" }, { requestPath_neq: "/tim/" }] }, orderBy: [${sta === 'date' ? 'date_ASC' : 'count_DESC'}]) { ${P} dimensions { ${sta} } }`;
export function vrsta(p) {
  const d = p.replace(/^\/en(?=\/)/, '').split('/')[1];
  return !d ? 'Početna' : { trka: 'Strana trke', race: 'Strana trke', grad: 'Vodič kroz grad', city: 'Vodič kroz grad', trke: 'Spisak trka', races: 'Spisak trka', ideje: 'Ideje', ideas: 'Ideje', blog: 'Priče', 'prosle-trke': 'Prošle trke', 'past-races': 'Prošle trke', oprema: 'Oprema', gear: 'Oprema', prijava: 'Prijava na mejl', newsletter: 'Prijava na mejl' }[d] || 'Ostalo';
}
export async function posete(env, danas, idanas) {
  if (!env.STATISTIKA_KLJUC || !env.NALOG) return { stanje: 'nije-povezano', fali: ['STATISTIKA_KLJUC', 'NALOG'].filter(k => !env[k]), slicno: Object.keys(env).filter(k => /stat|klju|analit/i.test(k)) };   // samo imena, nikad vrednosti
  const juce = pomeri(danas, -1), n = [pomeri(danas, -7), juce < OD ? juce : OD].sort()[1], p1 = pomeri(danas, -14), p2 = pomeri(danas, -8), delovi = [deo('dani', pomeri(danas, -30), juce, 'date', 40), deo('daniPre', p1, p2, 'date', 10), deo('dani7', n, juce, 'date', 10)];   // za duži period Cloudflare zaokružuje, pa se poslednje dve nedelje čitaju posebno
  for (const [ime, sta, k] of [['strane', 'requestPath', 60], ['izvori', 'refererHost', 25], ['zemlje', 'countryName', 15], ['uredjaji', 'deviceType', 6]])
    delovi.push(deo(ime + 'Juce', juce, juce, sta, k), deo(ime + '7', n, juce, sta, k), deo(ime + 'Pre', p1, p2, sta, k));
  if (idanas) for (const [ime, sta, k] of [['ukupno', 'date', 1], ['strane', 'requestPath', 25], ['izvori', 'refererHost', 15], ['zemlje', 'countryName', 15], ['uredjaji', 'deviceType', 6]]) delovi.push(deo(ime + 'Danas', danas, danas, sta, k));   // /izvestaj/<ključ>?danas=1: i dan koji još traje
  const r = await fetch((env.STATISTIKA_ADRESA || 'https://api.cloudflare.com') + '/client/v4/graphql', { method: 'POST', headers: { authorization: 'Bearer ' + env.STATISTIKA_KLJUC.trim(), 'content-type': 'application/json' }, body: JSON.stringify({ query: `query { viewer { accounts(filter: { accountTag: "${env.NALOG}" }) { ${delovi.join('\n')} } } }` }) });
  const o = await r.json().catch(() => ({})), a = o.data?.viewer?.accounts?.[0];
  if (!r.ok || o.errors?.length || !a) return { stanje: 'greska', poruka: String(o.errors?.[0]?.message || 'Cloudflare ' + r.status).slice(0, 300) };
  const poDanu = Object.fromEntries([...a.dani.filter(x => x.dimensions.date < p1), ...a.daniPre, ...a.dani7].map(x => [x.dimensions.date, x])), dani = [];
  for (let i = 30; i >= 1; i--) { const d = pomeri(danas, -i), x = poDanu[d]; dani.push([d, x?.count || 0, x?.sum.visits || 0]); }
  // red: [ime, pregledi juče, pregledi 7 dana, posete 7 dana, pregledi prethodnih 7 dana]
  const spoji = (ime, k, najvise, preimenuj) => {
    const z = {}, uzmi = (l, f) => { for (const x of l) { const v = preimenuj ? preimenuj(x.dimensions[k]) : x.dimensions[k] || '(direktno)'; f(z[v] ||= [v, 0, 0, 0, 0], x); } };
    uzmi(a[ime + 'Juce'], (r, x) => { r[1] += x.count; }); uzmi(a[ime + '7'], (r, x) => { r[2] += x.count; r[3] += x.sum.visits; }); uzmi(a[ime + 'Pre'], (r, x) => { r[4] += x.count; });
    return Object.values(z).sort((x, y) => y[2] - x[2] || y[4] - x[4]).slice(0, najvise);
  };
  const d1 = (ime, k) => a[ime + 'Danas'].map(x => [x.dimensions[k] || '(direktno)', x.count, x.sum.visits]);   // [ime, pregledi, posete]
  return { ...(idanas ? { danas: { ukupno: d1('ukupno', 'date'), strane: d1('strane', 'requestPath'), izvori: d1('izvori', 'refererHost'), zemlje: d1('zemlje', 'countryName'), uredjaji: d1('uredjaji', 'deviceType') } } : {}), stanje: 'ok', dani, strane: spoji('strane', 'requestPath', 15), izvori: spoji('izvori', 'refererHost', 10), zemlje: spoji('zemlje', 'countryName', 8), uredjaji: spoji('uredjaji', 'deviceType', 4), delovi: spoji('strane', 'requestPath', 12, vrsta) };
}
async function kljucevi(env, prefiks) { const k = []; let cursor; do { const l = await env.LJUDI.list({ prefix: prefiks, cursor }); k.push(...l.keys); cursor = l.list_complete ? null : l.cursor; } while (cursor); return k; }
export async function izvestaj(put, request, env) {
  if (await otisak(put.slice(10).replace(/\/$/, '')) !== OTISAK) return await previse(env, request, 'izvestaj') ? J({ greska: 'previse' }, 429) : J({ greska: 'nema' }, 404);
  const danas = danUBeogradu(new Date()), ljudi = await kljucevi(env, 'p:'), po = {}, ceka = {};
  for (const k of ljudi) { const d = k.metadata?.datum || 'ranije'; po[d] = (po[d] || 0) + 1; }
  for (const [ime, pre] of [['trke', 't:'], ['price', 's:'], ['ekipe', 'e:']]) ceka[ime] = (await kljucevi(env, pre)).filter(k => k.metadata?.s !== 'da').length;
  ceka.dopune = (await kljucevi(env, 'd:')).length;
  const m = await env.LJUDI.get('m:stanje', 'json');
  const o = { danas, mejl: { ukupno: ljudi.length, engleski: ljudi.filter(k => k.metadata?.jezik === 'en').length, poDanu: Object.entries(po).filter(([d]) => d >= pomeri(danas, -30)).sort(), slanjeUkljuceno: !!m?.ukljuceno }, ceka, posete: await posete(env, danas, new URL(request.url).searchParams.has('danas')).catch(e => ({ stanje: 'greska', poruka: e.message })) };
  return J({ ...o, kontrola: (await otisak(JSON.stringify(o))).slice(0, 12) });   // po ovome izveštaj proverava da je sve dobro prepisano
}

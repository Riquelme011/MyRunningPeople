// Cloudflare funkcija: uživo traži mesta na Google mapama. Ništa se ne čuva, jer to Google pravila ne dozvoljavaju.
const OBROCI = { dorucak: 'breakfast', rucak: 'lunch restaurant', vecera: 'dinner restaurant' };
const odgovor = (x, status = 200) => new Response(JSON.stringify(x), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url), upit = OBROCI[url.searchParams.get('obrok')];
  if (!env.GOOGLE_MAPS_KEY) return odgovor({ greska: 'Nije podešeno' }, 503);
  if (request.headers.get('sec-fetch-site') !== 'same-origin') return odgovor({ greska: 'Zabranjeno' }, 403);
  const gradovi = await (await env.ASSETS.fetch(new URL('/gradovi.json', url))).json();
  const kljuc = url.searchParams.get('grad'), g = Object.hasOwn(gradovi, kljuc) ? gradovi[kljuc] : null;
  if (!g || !upit) return odgovor({ greska: 'Nepoznat grad ili obrok' }, 400);
  const telo = { textQuery: `${upit} in ${g.en}, ${g.drzava}`, languageCode: url.searchParams.get('jezik') === 'en' ? 'en' : 'sr-Latn', minRating: 4, pageSize: 20 };
  if (g.lat) telo.locationBias = { circle: { center: { latitude: g.lat, longitude: g.lon }, radius: 4000 } };
  const r = await fetch('https://places.googleapis.com/v1/places:searchText', {
    method: 'POST', body: JSON.stringify(telo),
    headers: { 'content-type': 'application/json', 'X-Goog-Api-Key': env.GOOGLE_MAPS_KEY,
      'X-Goog-FieldMask': 'places.displayName,places.rating,places.userRatingCount,places.googleMapsUri,places.shortFormattedAddress' } });
  if (!r.ok) return odgovor({ greska: 'Google nije odgovorio' }, 502);
  return odgovor({ mesta: rangiraj((await r.json()).places || []) });
}

// Ocena 4,7 sa 3.000 glasova vredi više od 5,0 sa 4 glasa.
export function rangiraj(mesta) {
  const s = m => (m.rating * m.userRatingCount + 4.2 * 150) / (m.userRatingCount + 150);
  return mesta.filter(m => m.rating && m.userRatingCount >= 20).sort((a, b) => s(b) - s(a)).slice(0, 6)
    .map(m => ({ naziv: m.displayName.text, ocena: m.rating, broj: m.userRatingCount, adresa: m.shortFormattedAddress || '', mapa: m.googleMapsUri }));
}

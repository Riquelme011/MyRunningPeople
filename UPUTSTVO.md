# Uputstvo

Sajt se sam osvežava svake noći. Ti dodaješ samo blogove, epizode podkasta i svoje tekstove o opremi.

## 1. Stavi projekat na GitHub
1. Na github.com napravi nalog, pa **New repository**. Nazovi ga `trke-sajt` i ostavi ga kao *Private*.
2. Raspakuj zip. U repozitorijumu klikni **uploading an existing file** i prevuci *sadržaj* foldera `trke-sajt`.
3. Proveri da li se vide `.github` i `.pages.yml`. To su skriveni fajlovi: na Macu ih prikazuje Cmd+Shift+tačka, a na Windowsu View > Show > Hidden items.
4. **Settings > Actions > General > Workflow permissions**: izaberi *Read and write permissions* i sačuvaj.

## 2. Objavi na Cloudflare
1. Na dash.cloudflare.com napravi besplatan nalog, pa **Workers & Pages > Create > Pages > Connect to Git** i izaberi `trke-sajt`.
2. Upiši:
   - Build command: `pip install -r requirements.txt && python sajt.py`
   - Build output directory: `dist`
   - Environment variable: `PYTHON_VERSION` = `3.12`
3. Dobijaš adresu oblika `ime.pages.dev`. Upiši je u `podesavanja.yml` u red `adresa`.

## 3. Prvo osvežavanje
Na GitHubu otvori **Actions > Noćno osvežavanje > Run workflow**. Posle toga radi samo, svake noći oko 3-5 h.
Ako nešto stane, otvara se poruka „Sajt traži pažnju“ u kartici Issues i GitHub ti šalje mejl. Stari podaci ostaju na sajtu.

## 4. Pisanje blogova
1. Prijavi se na app.pagescms.org GitHub nalogom i izaberi `trke-sajt`.
2. **Blog > Add an entry**: naslov, autor, datum, slika, tekst. Sačuvaj i objavljeno je za par minuta.
3. U polje *Grad trke* upiši grad isto kao u kalendaru (npr. `Beograd`). Priča se tada pojavljuje na svim trkama u tom gradu.

**Podkast** radi isto: **Podkast > Add an entry**, pa zalepi YouTube ili Spotify link i sajt sam napravi plejer. Epizodu prvo objavi na YouTube-u ili Spotify-u, jer sajt ne čuva snimke. Datoteku `sadrzaj/podkast/primer-epizode.md` možeš da obrišeš; označena je kao skica i ne vidi se na sajtu.

**Oprema i istraživanja**: svoje testove i vesti dodaješ kroz **Oprema i istraživanja > Add an entry**. Ispod njih se svake noći sami osvežavaju:
- naslovi sa RoadTrailRun i Believe in the Run (samo naslov i link, bez kopiranja teksta)
- novi naučni radovi o opremi i ishrani iz baze PubMed

Izvore dodaješ ili brišeš u `podesavanja.yml` pod `vesti`. Naslovi su na engleskom, jer su takvi izvori.

**Engleski**: ceo sajt ima englesku verziju na `/en/`. Za svoj tekst popuni polja *Naslov na engleskom*, *Opis na engleskom* i *Tekst na engleskom*. Ako ih ostaviš prazna, tekst se na engleskom delu vidi sa oznakom „In Serbian“ i vodi na srpsku stranu. Trka dodata ručno može da ima `naziv_en` i `napomena_en`.

Može i bez uređivača: dodaj `.md` fajl u `sadrzaj/blog` po uzoru na postojeći.

## 5. Dodavanje trke ručno
Kopiraj jedan red u `podaci/trke.yml` i promeni podatke. Nov grad na našem području sajt sam nađe na mapi. Za drugi strani grad dodaj red i u `podaci/gradovi.json`.

## 6. Zarada
Otvori nalog u partnerskoj mreži, napravi partnerski link i zalepi ga u `podesavanja.yml` pod `partneri`, a na mesto ciljne adrese stavi `{url_kodiran}`. Primer oblika:
`https://partnerska-mreza.com/klik?id=TVOJ_BROJ&url={url_kodiran}`
Sajt tada sam dodaje obaveštenje da su linkovi partnerski.

## 7. Restorani sa ocenama na samom sajtu
Bez ovoga dugmad otvaraju Google mape, što je besplatno.
1. Na console.cloud.google.com uključi **Places API (New)** i napravi API ključ ograničen samo na taj API. Traži karticu.
2. **Obavezno** u *Quotas* spusti dnevni broj zahteva za Text Search na **30**. Tako ostaješ ispod 1.000 besplatnih mesečno.
3. Ključ upiši samo u Cloudflare: **Settings > Variables and Secrets**, ime `GOOGLE_MAPS_KEY`, tip *Secret*. Nikad ga ne stavljaj na GitHub.
4. U `podesavanja.yml` stavi `google_restorani: true`.

## 8. Više domaćih trka
Trčanje.rs zabranjuje automatsko preuzimanje bez dozvole, a Trka.rs blokira automatske programe. Zato ih sajt ne čita, ni kad link vodi ka organizatoru, jer se pravilo odnosi na preuzimanje spiska.
Finishers i Ahotu takođe nisu uključeni kao automatski izvor: to su komercijalne baze, a njihove uslove treba proveriti pre redovnog preuzimanja.
Automatski se čitaju RunTrace i Utrka.com, čije strane to ne zabranjuju. Ako ti se neko od njih javi sa primedbom, isključi izvor u `podesavanja.yml`.

Pošalji ovo na kontakt@trcanje.rs, a istu poruku možeš i ostalima:

> Zdravo,
>
> pravim sajt za trkače koji putuju na trke: uz svaki datum stoje smeštaj, prevoz i šta obići u gradu. Voleo bih da u njemu budu i trke iz vašeg kalendara, sa vidljivim linkom ka vašoj strani za svaku trku.
>
> Preuzimao bih samo naziv, datum, mesto i dužine, jednom dnevno. Da li se slažete i da li imate kalendar u iCal ili nekom drugom formatu? Sajt će imati partnerske linkove za smeštaj i želim da to znate unapred.
>
> Hvala vam,

Kad dobiješ iCal adresu, dodaj je u `podesavanja.yml` pod `ical`. Za drugi format treba dopuniti `osvezi.py`.

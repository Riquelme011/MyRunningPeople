# Uputstvo

Sajt se sam osvežava svake noći. Ti dodaješ samo blogove, epizode podkasta i svoje tekstove o opremi.

## 1. Stavi projekat na GitHub
1. Na github.com napravi nalog, pa **New repository**. Nazovi ga `trke-sajt` i ostavi ga kao *Private*.
2. Raspakuj zip. U repozitorijumu klikni **uploading an existing file** i prevuci *sadržaj* foldera `trke-sajt`.
3. Proveri da li se vide `.github` i `.pages.yml`. To su skriveni fajlovi: na Macu ih prikazuje Cmd+Shift+tačka, a na Windowsu View > Show > Hidden items.
4. **Settings > Actions > General > Workflow permissions**: izaberi *Read and write permissions* i sačuvaj.

## 2. Objavi na Cloudflare
1. Na dash.cloudflare.com otvori **Workers & Pages > Create application > From Git repository > GitHub** i izaberi projekat.
2. Upiši:
   - Project name: `myrunningpeople`
   - Build command: `pip install -r requirements.txt && python sajt.py`
   - Deploy command: `npx wrangler deploy`
3. Dobijenu adresu upiši u `podesavanja.yml` u red `adresa`.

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

**Gde trčati**: vodiči za staze i parkove su u `sadrzaj/gde-trcati`. Pišu se unapred, uz datum kad izlazi objava „Gde trčati“ na Instagramu.

**Zakazivanje**: svaki tekst sa budućim datumom čeka svoj dan i tada se sam objavi, u noći pre jutra tog datuma.

## 5. Dodavanje trke ručno
Kopiraj jedan red u `podaci/trke.yml` i promeni podatke. Nov grad na našem području sajt sam nađe na mapi. Za strani grad upiši i `drzava:` (kod zemlje, npr. `ma`), pa ga sajt sam nađe na mapi. Zemlja koje još nema u `drzave.py` traži jedan nov red tamo.

## 6. Zarada
Otvori nalog u partnerskoj mreži, napravi partnerski link i zalepi ga u `podesavanja.yml` pod `partneri`, a na mesto ciljne adrese stavi `{url_kodiran}`. Primer oblika:
`https://partnerska-mreza.com/klik?id=TVOJ_BROJ&url={url_kodiran}`
Sajt tada sam dodaje obaveštenje da su linkovi partnerski.

Polja: `smestaj` (Booking), `letovi`, `prevoz` (autobus i voz) i `automobil` (iznajmljivanje). `prtljag` je Radical Storage i vidi se samo u gradovima iz `podaci/partneri.yml`, gde su i spiskovi za `transfer` (Welcome Pickups), `internet` (Airalo) i `automobil` (Localrent). `kiwi` je gotov link za Kiwi.com: vodi na početnu stranu, pa pored dugmeta piše koji grad i datume treba upisati. Dugme „Iznajmi auto“ se pojavljuje tek kad popuniš `automobil`. Gradovi iz kojih se bira polazak su u `sajt.py`, u spisku `POLASCI`.

### Moja trkačka priča
`/moja-prica/` je jedan link za svih devet epizoda, sa svojom slikom za Viber, WhatsApp i Story (`moja_prica` u `podeli.py`).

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

## Tvoje objave na početnoj

Prikazuje se šest poslednjih. Kad ista objava istog dana ode i na Instagram i na TikTok, na sajtu je jedna kartica sa dva linka. Da bi se osvežavale same, treba jedan ključ:

1. Otvori https://publish.buffer.com/settings/api, kartica **Personal Access**, pa **+ New Key**.
2. Ostavi štiklirano samo **postsRead**, a za trajanje izaberi 1 godinu. Napravi ključ i kopiraj ga.
3. Otvori https://github.com/Riquelme011/MyRunningPeople/settings/secrets/actions/new. U Name upiši `BUFFER_KLJUC`, u Secret nalepi ključ i klikni **Add secret**.

Ključ je kao lozinka: ne šalji ga nikome i ne upisuj ga u fajlove. Kad istekne, stiže upozorenje „Sajt traži pažnju“. Ako ne želiš objave na sajtu, u `podesavanja.yml` stavi `objave: false`.

## Serijal „Moja trkačka priča“

Epizode su u `sadrzaj/blog/` (imena sa `moja-trkacka-prica`), a snimci u `sadrzaj/slike/moja-trkacka-prica/`. Jedan snimak sme da ima najviše 25 MB. Za novu epizodu pošalji snimak Claudeu.

## Priče trkača

Trkači šalju priče i slike na `/napisi-pricu/`. Čekaju te na `/upravljanje/`. Ispraviš šta treba, izbaciš sliku koja ne valja i klikneš **Odobri i objavi** ili **Obriši**. Objavljena priča je sledećeg jutra na blogu. Tekst i slike stoje samo u Cloudflare skladištu, ne na GitHubu, pa brisanje stvarno briše. Ako ti autor piše da skineš priču, samo klikni **Obriši**.

## Ideje za trku, ekipe i najavljene patike

- **Ideje za trku** sajt piše sam iz kalendara, svake noći. Pravila su u `ideje.py`.
- **Ekipe za trčanje**: ekipa se prijavi na `/prijavi-ekipu/`, a ti je odobriš na `/upravljanje/`. One koje smo mi upisali su u `podaci/ekipe.yml`.
- **Patike koje tek izlaze** su u `podaci/najave.yml`. Upisuje se samo ono što je brend javno objavio. Model sam nestaje kad mu prođe mesec izlaska.

## Cene, dužine i uspon

`podaci/dodaci.yml` dopunjava svaku trku, i ručnu i automatsku: dužine, uspon, cene prijave po rokovima i popunjena mesta. Ključ je kraj adrese trke. Cene se upisuju samo sa zvaničnog sajta, uz datum provere. Trke koje poskupljuju u naredne tri nedelje same izlaze na početnu stranu. Dužine trka sa RunTrace i Utrka.com noćno osvežavanje čita samo.

## Statistika i jutarnji dashboard

Posete broji Cloudflare Web Analytics (kod je u `podesavanja.yml`, polje `statistika`). Zbirne brojeve za jutarnji dashboard daje `server/statistika.js` na tajnoj adresi. Za posete treba tajna `STATISTIKA_KLJUC` na Cloudflare-u (dozvola Account Analytics, samo čitanje) i broj naloga `NALOG` u `wrangler.jsonc`.

Dashboard se osvežava tri puta dnevno. Ujutru stižu ceo jučerašnji dan, zaključci i predlozi, a oko 13 h i 21:30 samo brojevi. „Danas do sada“ (adresa sa dodatkom `?danas=1`) je dan koji još traje, pa ne ulazi u zbirove za 7 dana.

## Zatvorene ekipe

Na `/upravljanje/` napraviš ekipu i dobiješ dva linka. **Link za kolege** služi za prijavu, a **link organizatora** za vođenje: uvod, termini, link do grupe, spisak. Link organizatora ne šalji u grupu. Kad neko drugi preuzima ekipu, klikni „Novi link organizatora“ i pošalji mu ga: stari prestaje da važi. Podaci su u Cloudflare skladištu, nikad na GitHubu.

## Nedeljni mejl

Sajt svake noći sam sastavi sledeći mejl (`/mejl/sr/` i `/mejl/en/`), a šalje ga četvrtkom u 18 h preko servisa Resend. Na `/upravljanje/` pišeš uvod, šalješ sebi probu i uključuješ ili isključuješ slanje. Ako slanje ne uspe, stiže prijava „Sajt traži pažnju“. Ključ za Resend stoji na Cloudflare-u pod imenom `RESEND_KLJUC`.

## MRP shop

Pozadine i stikeri su u `static/shop/`, a pravi ih `alat/shop.py`. Novi natpis za stiker dodaje se u spisak `STIKERI` u tom fajlu i u spisak u `sajt.py`.

## Kad znaš datum trke pre organizatora

Na `/upravljanje/`, u delu „Dodaj trku ili datum“, stoje sve trke koje čekaju datum. Klikni **Upiši datum**, proveri podatke i dodaj. Istim obrascem dodaješ i potpuno novu trku. Link nije obavezan, a može da bude i objava na Instagramu. Trka je u kalendaru sledećeg jutra i tada nestaje sa spiska „Čekamo datum“.

## Dopuna podataka o trci

Na strani svake trke postoji obrazac „Dopuni podatke“. Ono što ljudi pošalju čeka te na `/upravljanje/`, u delu **Dopuni podatke o trci**. Tu je i spisak trka kojima nešto fali, a pretragom nađeš bilo koju trku da joj promeniš datum, dužine, vreme, start ili link, ili da je skloniš ako je otkazana. Promene su na sajtu sledećeg jutra. Odobrene dopune noćno osvežavanje upisuje u `podaci/dopune.json`.

**Slike za deljenje i za Story** pravi `kartice.py` za svaku trku, sa imenom autora fotografije.

## Prijavljene trke

Organizatori šalju trke na `/prijavi-trku/`. Čekaju te na `/upravljanje/`, ispod iste lozinke kao spisak za mejl. Tu ispraviš šta treba i klikneš **Odobri** ili **Obriši**. Uz svaku trku koja čeka sajt sam otvori link i napiše da li na strani piše isti datum. To je samo pomoć, neki sajtovi datum pišu na slici ili ne dozvoljavaju čitanje. Odobrene prijave se posle proveravaju kod organizatora 1. i 15. u mesecu. Ako je trku poslao neko drugi i ostavio mejl, uz nju stoji kvačica „Javi na mejl“: poruka sa linkom i slikom za Story ide u podne, tek kad strana trke izađe. Trke koje sam dodaš nemaju tu kvačicu. Odobrena trka ulazi u kalendar sledeće noći, a kad je obrišeš, sledeće noći i nestaje. Kad neka trka čeka, stiže poruka „Sajt traži pažnju“.

## Putovanja (Run Away Travels i Active Traveling)

Ponuda je u `podaci/putovanja.yml`. Prošla putovanja se sama sklanjaju, a posle 21 dan stiže podsetnik da proveriš cene. Kad se putovanje popuni, dodaj `rasprodato: true`. Celu sekciju gasiš sa `putovanja: false` u `podesavanja.yml`.

Ako obe agencije vode na istu trku, sajt prikazuje samo onu koja je u fajlu upisana prva, a to je Run Away Travels.

Run Away „rasprodato“ prikazuje samo kao pečat na slici, pa to ne može pouzdano da se čita automatski. Zamoli ih za spisak (tabela ili kalendar) koji sami osvežavaju.

## Nedeljni mejl sa trkama

**Prijava.** Ljudi se prijavljuju na `/prijava/` (i na početnoj). Spisak je u Cloudflare skladištu na tvom nalogu, nikad na GitHubu, jer je repozitorijum javan.

**Tvoja strana sa spiskom.** `https://myrunningpeople.com/upravljanje/`. Tu vidiš prijavljene, dodaješ ljude ručno, brišeš i preuzimaš tabelu za Excel. Prvo podesi lozinku:

1. Cloudflare → Workers & Pages → `myrunningpeople` → Settings → Variables and Secrets → Add.
2. Type: **Secret**. Name: `ADMIN_LOZINKA`. Value: lozinka od bar 12 znakova, koju ne koristiš nigde drugde.
3. Klikni Deploy.

Ručno dodaj samo ljude koji su ti rekli da žele mejlove.

**Slanje.** Radi preko servisa Resend, vidi „Nedeljni mejl“.

## Šta se još samo pravi

Strane po zemlji, mesecu i dužini, vodiči kroz gradove i vreme na dan trke prave se od kalendara. Kad dodaš trku, dobijaš ih bez dodatnog posla. Mapa (`static/mapa.svg`) se ne menja; pravi je `alati/napravi_mapu.py`.

## Trke van našeg područja: odakle datumi
- Glavni izvor je kalendar udruženja AIMS (https://aims-worldrunning.org/calendar.html, strane trka /races/BROJ.html). Datumi „tbc“ se ne upisuju. Putanju /events pravila tog sajta zabranjuju, pa se ne čita.
- **ahotu.com se ne čita automatski**: njihov robots.txt zabranjuje AI čitače na celom sajtu. Trka koju vlasnik sam tamo nađe upisuje se tek kad se datum potvrdi kod organizatora.
- Datum samo iz jednog izvora: `potvrdjeno: false`. Nova zemlja: red u `drzave.py`.
- Trke dalje od 3000 km ne ulaze u nedeljni mejl ni na naslovnu, osim najvećih (`MAJORI` u `ideje.py`).
- Trka za koju znamo da postoji, a nema datuma ili sigurnog izvora, ide u `podaci/kandidati.yml`. Nije u kalendaru; vlasnik je vidi na `/upravljanje/`, nađe podatke i doda je. Pri svakom osvežavanju na dve nedelje dopuni taj spisak novim trkama i izbaci one koje su u međuvremenu ušle u kalendar.

## Iskustva trkača
Uz priču trkač bira trku iz kalendara i popuni kratke savete (staza, do starta, gde spavati, gde jesti, savet). Od toga sajt sam pravi:
stranu „Iskustva trkača“ u Idejama (čim trka ima dva saveta), izvod na strani trke i vodič za sledeću prijavu ispod priče.
Trka koje nemamo ulazi u „Čekamo datum“ kad vlasnik odobri priču, ako je autor upisao mesec.

Pri osvežavanju na dve nedelje: pročitaj odobrene priče (https://myrunningpeople.com/api/price i sadrzaj/blog/). Ako u tekstu priče ima korisnih saveta kojih nema u kratkim poljima, izdvoji ih u `podaci/iskustva.yml` po pravilima na vrhu tog fajla, i dodaj engleski prevod saveta koje je trkač sam upisao. Samo ono što u priči zaista piše. Mejlove, telefone i podatke o trećim licima ne prenosi.

## Prošle trke
Kad trka prođe, njena strana ostaje na istoj adresi godinu dana, sa pozivom da trkači dopišu iskustvo i procenom sledećeg datuma. Sve su na `/prosle-trke/`. Zato se održane trke **ne brišu** iz `podaci/trke.yml` ni iz `podaci/automatski.json`. Novo izdanje se upisuje kao nov red; ako je naziv isti (bez rednog broja i godine), stara strana sama vodi na novu.

## Srpski naslovi u Opremi
Vesti i naučni radovi stižu na engleskom. Srpski naslovi su u `podaci/prevodi-vesti.yml`, a šta još čeka prevod ispisuje `python3 alat/neprevedeno.py`. Na srpskoj strani se vidi samo ono što je prevedeno. Prevode svakog jutra dopunjava zakazani zadatak „MyRunningPeople: Oprema na srpskom“.

Kad vest ispadne sa Opreme, prelazi na `/jos-vesti/`, podeljeno po temama. Patike, odeća, satovi, ishrana i trening tu ostaju godinu dana, a „Priče i trke“ 30 dana. Rokovi su u `osvezi.py` (`starije_vesti`).

## Slike za Story na strani Podeli sajt
Dve se menjaju same svakog ponedeljka: poruka nedelje (`podaci/story-poruke.yml`, nova se dodaje na kraj spiska) i „Ovog vikenda se trči“ iz kalendara. Tri su stalne. Crta ih `podeli.py`.

## Slika od izabranih trka

Na strani „Moja sezona“ posetilac bira trke, jedan od tri izgleda (Spisak, Gradovi, Startni broj) i oblik (Story ili Objava). Crta je `static/slika-sezone.js` u njegovom telefonu, ništa se ne šalje. Uz fotografije gradova uvek ide ime autora, jer to traži licenca.

## Grad polaska

Spisak je u `sajt.py` (`POLASCI`, `POLASCI_EVROPA`, `POLASCI_SVET`). Početni grad pogađa `static/alati.js` po vremenskoj zoni uređaja, bez pitanja za lokaciju. Izabrani grad ima prednost i pamti se na uređaju. Windows u regionu ume da prijavi Budimpeštu ili Varšavu, pa tada odlučuje jezik, a inače ostaje Beograd.

## Lični pečat
- `podaci/rista.yml`: „Trčao sam ovde“ na strani trke (godine sa linkom ka Stravi, jedna rečenica iz njegovih tekstova, priča). Kad istrči trku, dodaj godinu ili red.
- „Idem i ja. Vidimo se na startu!“ pravi se sam iz spiska `sledece` u `podaci/moje-trke.yml`.
- `glas:` u zaglavlju priče = kratak snimak njegovog glasa (AAC u .mp4, u `sadrzaj/slike/`, do pola minuta). Objavljuje se tek kad ga on presluša i odobri.
- Pravo ime ne sme da se pojavi na sajtu, zato Stravu nikad ne ugrađuj, samo link.
- Crtež staze uz priču: `python3 alat/staza.py fajl.gpx slug-priče km`. GPX se ne čuva u repou (javan je, a u njemu su puls i tačno vreme), ostaje samo `podaci/staze/<slug>.json`.

## Dodaj na telefon
Sajt može da se doda na početni ekran i otvara se kao aplikacija. Naziv, boja i ikonice su u `static/app.webmanifest` (srpski) i `static/app-en.webmanifest` (engleski), a uputstvo za posetioce u `sabloni/dodaj-na-telefon.html`.

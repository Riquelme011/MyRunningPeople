"""Ideje za trku: tekstovi koje sajt sam piše i osvežava iz podataka kalendara. Nova ideja = novi red u IDEJE."""
from datetime import timedelta
MORE = {"Maslenica", "Pula", "Rovinj", "Rijeka", "Šibenik", "Split", "Zadar", "Dubrovnik", "Tivat", "Kotor", "Budva", "Bar", "Barselona", "Nica", "Valensija", "Alikante", "Malta", "Ibica", "Lisabon", "Atina", "Solun", "Venecija", "Kopenhagen", "Kejptaun", "Rio de Žaneiro", "Sidnej", "Istanbul", "Opatija", "Umag", "Poreč", "Makarska", "Hvar", "Portorož", "Kopar", "Burgas", "Varna", "Konstanca", "Drač"}
MAJORI = {"Tokio", "Boston", "London", "Berlin", "Čikago", "Njujork", "Sidnej"}
from drzave import EXYU, VAN_EVROPE
from iskustva import kljuc
SUPERHALF = {"polumaraton-u-" + x for x in ("lisabonu", "pragu", "berlinu", "kopenhagenu", "kardifu", "valensiji")}
nadohvat = lambda t: t["km"] is None or t["km"] <= 3000 or t["grad"] in MAJORI      # za mejl, naslovnu i nedeljni pregled: Evropa i okolina, a iz sveta samo najveće
ulica = lambda t: t["vrsta"] == "ulica"
evropa = lambda t: t["g"]["drzava"] and t["g"]["drzava"] not in VAN_EVROPE and t["g"]["drzava"] not in EXYU
def prijatno(t):
    k = (t.get("klima") or {}).get("klima"); return k and 10 <= k["maks"] <= 19 and k["kisa"] <= 35

# put, engleski put, naslov, engleski naslov, uvod, engleski uvod, savet, engleski savet, uslov
LED = {"maraton-polarne-noci", "maraton-na-zaledjenom-moru-luleo", "mongol-100-preko-zaledjenog-jezera", "maraton-na-zaledjenom-jezeru", "arkticki-maraton-rovaniemi", "maraton-na-polarnom-krugu-grenland", "ledeni-maraton-na-antarktiku"}
IDEJE = [
 ("beg-iz-beograda", "day-trips-from-belgrade", "Beg iz grada: trke blizu Beograda", "Getaways: races near Belgrade",
  "Ustaneš rano, istrčiš i još uveče spavaš u svom krevetu. Ovo su trke do 160 km od Beograda, vazdušnom linijom.",
  "Get up early, run, and sleep in your own bed that night. These races are within 160 km of Belgrade as the crow flies.",
  "Kreni bar dva i po sata pre starta. Parking oko starta se puni prvi, a broj treba i da podigneš.",
  "Leave at least two and a half hours before the start. Parking near the start fills up first, and you still have to collect your bib.",
  lambda t: t["km"] is not None and 15 <= t["km"] <= 160),
 ("city-break-polumaraton", "city-break-half-marathons", "City break sa polumaratonom", "City breaks with a half marathon",
  "Polumaraton je prava mera za put: istrčiš ga pre podne, a ostatak dana ti ostaje za grad i dobar ručak.",
  "A half marathon is the right size for a trip: you run it in the morning and still have the day for the city and a good lunch.",
  "Dođi u petak, a kući idi u ponedeljak. Grad obiđi posle trke, a dan pre toga čuvaj noge.",
  "Arrive on Friday and go home on Monday. See the city after the race, and save your legs the day before.",
  lambda t: ulica(t) and "polu" in t["duz"] and evropa(t)),
 ("wings-for-life", "wings-for-life", "Wings for Life World Run: ceo svet kreće u isto vreme", "Wings for Life World Run: the whole world starts together",
  "Nedelja, 9. maj 2027, u 13 h po našem vremenu. Nema cilja: pola sata posle starta kreće auto, i kad te stigne, tvoja trka je gotova. Ceo iznos prijava ide za istraživanje povreda kičmene moždine.",
  "Sunday 9 May 2027, at 11:00 UTC. There is no finish line: a car sets off half an hour after the start, and when it catches you, your race is over. All entry fees go to spinal cord injury research.",
  "Dobra je i za prvu trku. Ako prosečno trčiš 7:12 po kilometru, auto te stiže tek oko desetog kilometra, a za 15 km ti treba oko 6:07.",
  "It works as a first race too. At an average of 7:12 per km the car catches you at around 10 km, and for 15 km you need about 6:07.", lambda t: t["slug"].startswith("wings-for-life")),
 ("trke-na-ledu", "ice-and-snow-races", "Trke na ledu i snegu", "Races on ice and snow",
  "Zaleđeno more, jezero od 160 km, večni led i Antarktik. Ovo su trke zbog kojih se patike sa šiljcima uopšte kupuju.",
  "A frozen sea, a lake 160 km long, the ice cap and Antarctica. These are the races people buy studded shoes for.",
  "Na ledu zaboravi na lični rekord. Korak je kraći, a staza se svake godine prilagođava ledu, pa datum i dužinu proveri pre nego što kupiš kartu.",
  "Forget about a personal best on ice. Your stride gets shorter and the course follows the ice each year, so check the date and distance before you buy a ticket.", lambda t: kljuc(t["slug"]) in LED),
 ("prva-trka", "first-race", "Prva trka: 5 ili 10 km blizu kuće", "Your first race: 5 or 10 km close to home",
  "Za prvu trku ti ne treba avion. Ovo su kraće ulične trke u regionu, do 300 km od Beograda.",
  "You do not need a plane for your first race. These are shorter road races in the region, within 300 km of Belgrade.",
  "Kreni sporije nego što misliš da treba. Prvi kilometar uvek prevari.",
  "Start slower than you think you should. The first kilometre always fools you.",
  lambda t: ulica(t) and "do10" in t["duz"] and t["g"]["drzava"] in EXYU and t["km"] is not None and t["km"] <= 300),
 ("prvi-polumaraton", "first-half-marathon", "Prvi polumaraton u regionu", "Your first half marathon in the region",
  "Ulični polumaratoni u zemljama bivše Jugoslavije: kratak put, poznat jezik i uvek neko poznat na startu.",
  "Road half marathons across the former Yugoslavia: a short trip, a familiar language and always someone you know at the start.",
  "Ako već trčiš 10 km bez stajanja, računaj na 10 do 12 nedelja priprema. Zato gledaj trke koje su bar toliko daleko.",
  "If you already run 10 km without stopping, plan 10 to 12 weeks of training. So look at races at least that far away.",
  lambda t: ulica(t) and "polu" in t["duz"] and t["g"]["drzava"] in EXYU),
 ("maratoni-u-evropi", "marathons-in-europe", "Maratoni u Evropi", "Marathons in Europe",
  "Od Barselone do Rige: maratoni na koje se ide na produženi vikend.", "From Barcelona to Riga: marathons you can do on a long weekend.",
  "Za maraton planiraj 16 do 20 nedelja priprema. Startnine za najveće trke nestaju mesecima ranije.",
  "Plan 16 to 20 weeks of training for a marathon. Entries for the biggest races go months ahead.",
  lambda t: ulica(t) and "maraton" in t["duz"] and evropa(t)),
 ("trke-na-moru", "races-by-the-sea", "Trke na moru", "Races by the sea", "Trka i more u istom vikendu. Van sezone je smeštaj često povoljniji, a obala tvoja.",
  "A race and the sea in one weekend. Out of season, rooms often cost less and the coast is yours.",
  "Na obali računaj na vetar. Ako staza ide tamo i nazad, jedan deo ćeš trčati uz njega.",
  "Expect wind on the coast. On an out-and-back course you will run one part of it into the wind.", lambda t: t["grad"] in MORE),
 ("planinski-vikend", "mountain-weekend", "Planinski vikend: trail trke u regionu", "Mountain weekends: trail races in the region",
  "Umesto asfalta šuma, usponi i pogled. Ovo su trail trke u zemljama bivše Jugoslavije.", "Forest, climbs and views instead of tarmac. These are trail races across the former Yugoslavia.",
  "Na stazi zaboravi tempo sa asfalta. Pogledaj visinsku razliku i obaveznu opremu kod organizatora.",
  "Forget your road pace on the trail. Check the climb and the mandatory kit with the organiser.", lambda t: t["vrsta"] == "trail" and t["g"]["drzava"] in EXYU),
 ("prijatno-vreme", "good-weather-races", "Trke po prijatnom vremenu", "Races in pleasant weather",
  "Mesta i datumi kad je tokom dana obično između 10 i 19 stepeni i retko pada kiša. Ujutru, na startu, ume da bude hladnije.",
  "Places and dates when the daytime high is usually between 10 and 19 degrees, with little rain. It can be colder at the start in the morning.",
  "Prosek nije prognoza. Pravu prognozu za dan trke naći ćeš na strani trke kad se datum približi.",
  "An average is not a forecast. The real forecast appears on the race page as the date gets close.", lambda t: ulica(t) and {"polu", "maraton"} & set(t["duz"]) and prijatno(t)),
 ("superhalf", "superhalfs", "SuperHalf: šest polumaratona, jedna velika medalja", "SuperHalfs: six half marathons, one big medal",
  "Lisabon, Prag, Berlin, Kopenhagen, Kardif i Valensija. Istrčiš svih šest i dobiješ još jednu medalju.",
  "Lisbon, Prague, Berlin, Copenhagen, Cardiff and Valencia. Run all six and you get one more medal.",
  "Ove trke se rasprodaju brzo. Kreni od one za koju prvo dobiješ startninu, a ostale slaži oko nje.",
  "These races sell out fast. Start with the one you get into first and plan the rest around it.", lambda t: kljuc(t["slug"]) in SUPERHALF),
 ("svetski-majori", "world-marathon-majors", "Svetski majori", "World Marathon Majors",
  "Sedam najpoznatijih maratona na svetu: Tokio, Boston, London, Sidnej, Berlin, Čikago i Njujork. Ovde su oni koje imamo u kalendaru.",
  "The seven best-known marathons in the world: Tokyo, Boston, London, Sydney, Berlin, Chicago and New York. Here are the ones in our calendar.",
  "Do startnine se stiže žrebom, normom, humanitarnom prijavom ili preko agencije. Preko agencije obično platiš ceo put, ali startninu dobijaš uz njega.",
  "You get in by ballot, qualifying time, charity entry or through an agency. With an agency you usually pay for the whole trip, but the entry comes with it.", lambda t: t["grad"] in MAJORI and "maraton" in t["duz"]),
]
# ideje kod kojih uz svaku trku piše i njena napomena, jer je ona tu najvažnija
SA_NAPOMENOM = {"trke-na-ledu"}
WFL = "https://www.wingsforlifeworldrun.com/en/locations"
# ideja -> delovi na kraju strane: (naslov, naslov na engleskom, tekst, tekst na engleskom); tekst je HTML koji pišemo samo mi
DODATAK = {"trke-na-ledu": [
 ("Koju da izabereš", "Which one to pick",
  '<ul><li><strong>Prvi put na ledu:</strong> Luleo u Švedskoj. Ima i 5 i 10 km, a polumaraton je oko 50 evra.</li><li><strong>Produženi vikend:</strong> Gol u Norveškoj, oko 190 km od Osla. Polumaraton je oko 1.500 kruna.</li><li><strong>Sneg, a ne led:</strong> Rovaniemi u Laponiji ili polarna noć u Tromseu.</li><li><strong>Put koji se pamti:</strong> Grenland. Ide se u paketu preko Kopenhagena.</li><li><strong>Jednom u životu:</strong> Mongolija, 160 km za četiri dana, ili Antarktik, od 23.400 dolara.</li></ul>',
  '<ul><li><strong>First time on ice:</strong> Luleå in Sweden. There is a 5 km and a 10 km too, and the half costs about €50.</li><li><strong>A long weekend:</strong> Gol in Norway, about 190 km from Oslo. The half costs about NOK 1,500.</li><li><strong>Snow rather than ice:</strong> Rovaniemi in Lapland, or the polar night in Tromsø.</li><li><strong>A trip to remember:</strong> Greenland. You go on a package through Copenhagen.</li><li><strong>Once in a lifetime:</strong> Mongolia, 160 km in four days, or Antarctica, from $23,400.</li></ul>'),
 ("Šta obuti i obući", "What to wear",
  '<p>Najvažnije su patike sa metalnim šiljcima, ili šiljci za trčanje koji se navlače preko tvojih patika. Teški nastavci za planinarenje klimaju se kad trčiš. Isprobaj ih pre puta, makar na utabanom snegu.</p><p>Obuci tri tanka sloja, a spoljni neka štiti od vetra. Pamuk ostavi kod kuće: kad se oznoji, hladi te. Ponesi kapu koja pokriva uši, rukavice, nešto za vrat i naočare za sunce.</p><p>Za Grenland, Mongoliju i Antarktik proveri obaveznu opremu i osiguranje kod organizatora, a pre prijave popričaj sa lekarom.</p>',
  '<p>What matters most is shoes with metal studs, or running spikes that pull on over your own shoes. Heavy hiking crampons wobble when you run. Try them before the trip, at least on packed snow.</p><p>Wear three thin layers, with a windproof one on the outside. Leave cotton at home: once it is wet with sweat, it chills you. Bring a hat that covers your ears, gloves, something for your neck and sunglasses.</p><p>For Greenland, Mongolia and Antarctica, check the mandatory kit and insurance with the organiser, and talk to your doctor before you enter.</p>')],
 "wings-for-life": [
 ("Nema je u tvom gradu? Trči odakle hoćeš", "Not in your city? Run from anywhere",
  f'<p>Možeš iz svog kraja, sa mora ili sa službenog puta. Prijaviš se, skineš zvaničnu aplikaciju i kreneš u 13 h, kad i svi ostali. Auto je tada virtuelan: aplikacija ti govori koliko je daleko i kad te je stigao.</p><p><a class="dugme" href="{WFL}/app" target="_blank" rel="noopener">Prijavi se za trčanje preko aplikacije</a></p>',
  f'<p>Run in your neighbourhood, by the sea or on a work trip. Sign up, install the official app and start at 11:00 UTC, together with everyone else. The car is then virtual: the app tells you how far away it is and when it has caught you.</p><p><a class="dugme" href="{WFL}/app" target="_blank" rel="noopener">Sign up for the App Run</a></p>'),
 ("Gde još u regionu", "Elsewhere in the region",
  f'<p>U manjim mestima ljudi trče zajedno, uz aplikaciju. Za 2027. su već objavljeni <a href="{WFL}/prelog" target="_blank" rel="noopener">Prelog</a> i <a href="{WFL}/krapina" target="_blank" rel="noopener">Krapina</a> u Hrvatskoj. Nova mesta se stalno dodaju, pa pogledaj <a href="{WFL}" target="_blank" rel="noopener">zvaničnu mapu</a>.</p>',
  f'<p>In smaller places people run together with the app. For 2027, <a href="{WFL}/prelog" target="_blank" rel="noopener">Prelog</a> and <a href="{WFL}/krapina" target="_blank" rel="noopener">Krapina</a> in Croatia are already announced. More are added all the time, so check the <a href="{WFL}" target="_blank" rel="noopener">official map</a>.</p>')]}
DVE = ("dve-trke-jedan-put", "two-races-one-trip", "Dve trke, jedan put", "Two races, one trip",
  "Uzmeš nedelju odmora i spojiš dva vikenda: istrčiš jednu trku, pređeš u drugi grad i istrčiš još jednu. Sajt sam traži parove koji se uklapaju.",
  "Take a week off and join two weekends: run one race, move to another city and run one more. The site finds the pairs that fit.",
  "Između dve trke samo šetaj ili istrči nekoliko lakih kilometara. Jednu trči jače, a drugu za uživanje.",
  "Between the two races just walk or jog a few easy kilometres. Push one of them and enjoy the other.")

def km(a, b):
    from math import radians, sin, cos, asin, sqrt
    x, y, u, v = map(radians, (a["lat"], a["lon"], b["lat"], b["lon"])); return round(12742 * asin(sqrt(sin((u - x) / 2) ** 2 + cos(x) * cos(u) * sin((v - y) / 2) ** 2)) / 10) * 10

def parovi(trke, danas):
    """Dve ulične trke od 5 do 9 dana razmaka, u različitim gradovima do 900 km jedan od drugog, obe bar 250 km od Beograda."""
    k = [t for t in trke if ulica(t) and {"polu", "maraton"} & set(t["duz"]) and (t["km"] or 0) >= 250 and t["g"].get("lat") is not None and t["g"]["drzava"] not in VAN_EVROPE and (t["datum"] - danas).days >= 21]
    svi = sorted((km(a["g"], b["g"]), a["datum"], a["slug"], b["slug"], a, b) for a in k for b in k if 5 <= (b["kraj"] - a["kraj"]).days <= 9 and a["grad"] != b["grad"] and km(a["g"], b["g"]) <= 900)
    out, puta = [], {}
    for r, _, _, _, a, b in svi:                      # najbliži parovi prvi, a ista trka najviše dvaput
        if puta.get(a["slug"], 0) < 2 and puta.get(b["slug"], 0) < 2: out.append(dict(a=a, b=b, km=r, dana=(b["kraj"] - a["kraj"]).days)); puta[a["slug"]] = puta.get(a["slug"], 0) + 1; puta[b["slug"]] = puta.get(b["slug"], 0) + 1
    return sorted(out[:10], key=lambda p: p["a"]["datum"])

def napravi(trke, danas, en=False, najvise=12):
    """Trke su već na traženom jeziku i sa klimom. Ideja se objavljuje samo dok ima bar tri trke (majori i parovi bar dve)."""
    out = []; dalje = [t for t in trke if t["datum"] > danas + timedelta(3)]
    for s, se, n, ne, u, ue, sav, save, uslov in IDEJE:
        l = [t for t in dalje if uslov(t)]
        if s == "wings-for-life": l.sort(key=lambda t: (t["km"] is None, t["km"] or 0))      # svi su istog dana, pa redom od najbližeg
        if len(l) < (2 if s == "svetski-majori" else 3): continue
        out.append(dict(put=f"ideje/{s}/", put_en=f"en/ideas/{se}/", naslov=ne if en else n, uvod=ue if en else u, savet=save if en else sav, trke=l[:najvise], ukupno=len(l), parovi=None, napomene=s in SA_NAPOMENOM, dodatak=[(y if en else x, v if en else z) for x, y, z, v in DODATAK.get(s, [])]))
    p = parovi(dalje, danas); s, se, n, ne, u, ue, sav, save = DVE
    if len(p) >= 2: out.insert(2, dict(put=f"ideje/{s}/", put_en=f"en/ideas/{se}/", naslov=ne if en else n, uvod=ue if en else u, savet=save if en else sav, trke=[x["a"] for x in p], ukupno=len(p), parovi=p, napomene=False, dodatak=[]))
    zauzeto = set()
    for i in out:                                     # svaka ideja dobija drugu fotografiju
        t = next((t for t in i["trke"] if t["foto"] and t["grad"] not in zauzeto), None) or next((t for t in i["trke"] if t["foto"]), None)
        i["foto"] = t and t["foto"]; i["foto_mesto"] = t and t["mesto"]; zauzeto.add(t and t["grad"])
    return out

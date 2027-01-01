# Vodič „Trči i putuj 2027“ i naslovna za „40 za 40“ (argument b). Ristine fotografije (ams, bg, lug, kop, ist, lez .jpg) nisu u javnom repou: stavi ih u W.
import base64,re,io
from PIL import Image
from playwright.sync_api import sync_playwright
R='/home/claude/myrunningpeople/'
exec(open(R+'alat/vodic/pregled.py').read().split('class H(')[0].replace('from playwright.sync_api import sync_playwright as P',''))
def sl(f,box=None,w=1000):
    i=Image.open(f).convert('RGB'); i=i.crop(box) if box else i
    if i.width>w: i=i.resize((w,i.height*w//i.width),Image.LANCZOS)
    b=io.BytesIO(); i.save(b,'JPEG',quality=84); return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
import json
G=json.load(open(R+'podaci/gradovi.json')); KRED=[]
def grad(f):
    fo=next((x['foto'] for x in G.values() if (x.get('foto') or {}).get('fajl')==f),{}); a='korisnik Sunrise, Vikipedija' if 'krusevac' in f else fo.get('autor',''); KRED.append((next(t[1] for t in T if t[0]==f),a,'javno vlasništvo' if 'krusevac' in f else fo.get('licenca',''),fo.get('izvor','')))
    if f=='kopaonik-leto.webp': KRED[-1]=('Kopaonik','DjordjeMarkovic','CC BY-SA 4.0','https://commons.wikimedia.org/wiki/File:Brda_Kopaonika.jpg')
    return sl(R+('alat/vodic/' if f=='kopaonik-leto.webp' else 'podaci/slike/')+f)
S='https://myrunningpeople.com/'
T=[
('malta.webp','Malta','28. februar','bio','Trčao 2023.','5, 21 i 42 km',
 ['Prva trka od koje smo Branka i ja napravili odmor. Igor i ja smo se prijavili u jednoj pivnici u Podgorici, u deset ujutro.',
  'Trči se kroz mala mesta, pored pivare, pa uz more. Cilj je u Sliemi, a naš smeštaj je bio na sto metara od njega. Tamo me je čekala Branka, prvi put na cilju polumaratona.'],
 'Smesti se u Sliemu. Na start te dovezu sat vremena ranije, a jutra su hladna, pa nađi kafić i izađi kad krene odbrojavanje.',
 '15 do 20 °C kad sam ja bio, ponesi šuškavac','Valeta, Gornji Barakini vrtovi, Mdina','sa agencijom 379 € sa avionom, 199 € bez prevoza','trka/maraton-na-malti-2027/'),
('krusevac.webp','Kruševac','14. mart','bio','Trčao 2019. i 2023.','5, 10 i 21 km',
 ['Trka za koju sam rekao da ću joj se uvek vraćati. Odeš ujutru, vratiš se uveče, a imaš utisak da si bio na odmoru.',
  'Poslednji put smo posle trke otišli na bazen koji je bio skoro samo naš, pa na ručak i u muzej. Bilja je ušla u vodu, rekla „hladno“, izašla i čitala knjigu.'],
 'Ponesi kupaći i ostani ceo dan. Ako ti je ovo prva trka van tvog grada, bolju nećeš naći.',
 '2 do 13 °C','Lazarev grad, crkva Lazarica, muzej','startnina i gorivo, bez noćenja','trka/12-krusevacki-polumaraton-2027/'),
('varsava.webp','Varšava','14. mart','idem','Idem 2027.','21 km',
 ['Varšava mi je dugo na spisku gradova koje hoću da obiđem, a nikad nisam bio. Zato moja 2027. počinje baš tu: osam polumaratona za nešto više od tri meseca, a ovo je prvi.',
  'Mart je tamo još hladan. Znam sebe: na startu ću se smrzavati, a čim krenem biće mi vruće. Ne jurim vreme, hoću da vidim grad i gde sam posle zime.'],
 'Stari dugi rukav, koji ti nije žao da ostaviš, reši problem sa čekanjem na startu.',
 '-1 do 8 °C','Stari grad, Kraljevski dvorac, park Lazjenki','startnina 80 € do 31. januara, posle 105 €. Sa agencijom od 249 €','trka/polumaraton-u-varsavi-2027/'),
('temisvar.webp','Temišvar','21. mart','bio','Trčao 2023.','2,5, 5, 10 i 21 km',
 ['Trka na koju umalo nisam otišao. Gužva na poslu, laptop u rancu i koleginica koja mi kaže da moram da idem. Bila je u pravu.',
  'Išao sam autobusom sa agencijom, a pola autobusa su bili trkači. Sa nekima sam se kasnije sretao na gomili trka. Ako nemaš sa kim da ideš, kreni ovako.'],
 'Ponesi strpljenje za granicu. Posle trke bašta, burger sa pačetinom i lokalno pivo.',
 '1 do 13 °C','Trg Ujedinjenja, Trg Pobede, Park ruža','sa agencijom 109 € autobusom, 69 € bez prevoza','trka/polumaraton-u-temisvaru-2027/'),
('bratislava.webp','Bratislava','10. i 11. april','idem','Idem 2027.','10, 21 i 42 km',
 ['Ovo je nastalo kao ideja da povežem dve trke: 11. aprila Bratislava, a 18. aprila Beč, koji je odmah pored. Dva vikenda, dve zemlje u kojima još nisam trčao.',
  'Startnine za Beč na 21 i 42 km su već rasprodate. Ako si hteo tamo pa nisi stigao, Bratislava je tvoja prilika: isti kraj Evrope, nedelju dana ranije.'],
 'Desetka je u subotu po podne, a polumaraton i maraton u nedelju u 9. Za deset kilometara dođi u subotu, pa ti cela nedelja ostaje za grad.',
 '5 do 17 °C','Bratislavski grad, Katedrala svetog Martina, Devin','startninu proveri na sajtu trke','trka/maraton-u-bratislavi-2027/'),
('beograd.webp','Beograd','17. i 18. april','bio','Moj prvi polumaraton, 2019.','10, 21 i 42 km',
 ['Možda sam bio spreman i ranije, ali sam čekao ovu trku. Imao sam 36 godina i hteo sam da prvi polumaraton istrčim u svom gradu.',
  'Tri godine kasnije sam baš ovde probio barijeru u glavi. Od 14. kilometra sam brojao unazad: nisam na petnaestom, nego imam još šest. Glupo, a radi. Ove godine je uz trku i Evropsko prvenstvo u trčanju.'],
 'Ako spremaš prvi polumaraton, neka bude kući. Navijaće ljudi koje znaš.',
 '7 do 19 °C','Kalemegdan, Skadarlija, Zemun i Gardoš','21 km: 70 € do 28. februara, 80 € u martu, 90 € na sajmu','trka/40-beogradski-maraton-i-evropsko-prvenstvo-u-trcanju-2027/'),
('riga.webp','Riga i Vilnjus','16. i 22. maj','idem','Idem 2027.','Riga: 6, 10, 21 i 42 km. Vilnjus: 5, 10 i 21 km',
 ['Riga mi je u planu poslednje dve godine, ali sam još tada odlučio da ću je trčati 2027. Vilnjus sam dodao kasnije, jer može lepo da se poveže.',
  'Dva odvojena vikenda bila bi četiri leta. Ovako je let manje, a cela nedelja za dve zemlje. Na poslu se bavim planiranjem, pa bi bilo čudno da to ne radim i privatno.'],
 'Riga pravi medalje koje se spajaju kroz četiri godine. Ako skupljaš, sad je vreme da kreneš.',
 '8 do 16 °C u Rigi','Riga: Kuća Crnoglavih, Ulica Alberta. Vilnjus: stari grad, Užupis','Riga, 21 km: 46 € do 28. februara, 56 € u martu i aprilu','trka/maraton-u-rigi-2027/'),
('tromse.webp','Helsinki i Tromse','12. i 19. jun','idem','Idem 2027.','Helsinki: 21 km. Tromse: više dužina',
 ['Tromse mi je odavno na spisku, ali se svake godine preklapao sa nekom drugom trkom. Ove godine konačno idem. Tamo sunce u junu uopšte ne zalazi, pa se trka zove Midnight Sun.',
  'Kad sam već na severu, nedelju dana ranije trčim i u Helsinkiju. Moj veliki cilj je trka u svakoj evropskoj zemlji, a ovde su dve odjednom.'],
 'Sever nije jeftin. Smeštaj uzmi čim se prijaviš, i to onaj koji može da se otkaže.',
 'Helsinki 11 do 18 °C, Tromse 7 do 14 °C','Tromse: Arktička katedrala, žičara Fjellheisen. Helsinki: tvrđava Suomenlina','startnine i dužine proveri na sajtovima trka','trka/midnight-sun-maraton-2027/'),
('kopaonik-leto.webp','Kopaonik','31. jul','bio','Trčao 2019. i 2026.','7, 16 i 24 km, trail',
 ['Prvi put sam ga trčao 2019, kad smo se nas par iz firme organizovali da obiđemo što više zanimljivih trka. Bio mi je među najgotivnijima te godine, pa sam se 2026. vratio.',
  'Krajem jula je u gradu pakao, a ovde je dvadesetak stepeni. Trči se kroz šumu i preko planine, a start je u Dolini sportova.'],
 'Za prvi trail uzmi 7 km, a 16 km ako ovde dolaziš drugi put. I obavezno produži vikend, da istražiš planinu. Na dan trke nema prijave.',
 '8 do 21 °C','Semeteško jezero, vodopad Jelovarnik, Metođe','startninu proveri na sajtu trke','trka/trail-trka-kopaonik-2027/'),
('kopenhagen.webp','Kopenhagen','19. septembar','bio','Trčao 2024, za SuperHalf','21 km',
 ['Prvi put sam trebao da ga trčim 2023. Mesec dana sam ubeđivao drugare da idu sa mnom. Onda me je zvao brat: zakazao je svadbu. Isti dan.',
  'Moje prvo pitanje je bilo može li to da se pomeri. Nije moglo. Drugari su već sve platili i otišli bez mene, a Kopenhagen me je sačekao za neki drugi septembar.'],
 'Pre nego što platiš startninu, proveri porodični kalendar. I prijavi se čim se otvori, jer se brzo rasproda.',
 '12 do 18 °C','Nyhavn, Tivoli, Zamak Rozenborg','startninu proveri na sajtu trke','trka/polumaraton-u-kopenhagenu-2027/'),
('ljubljana.webp','Ljubljana','16. i 17. oktobar','bio','Bio 2019. sa ekipom','10, 21 i 42 km',
 ['Te godine nas je iz firme krenulo dvadesetoro. Prava ekskurzija. Tada sam shvatio da je trka samo razlog da negde budeš, a datum znaš unapred.',
  'Grad je baš po meri za vikend: istrčiš, prošetaš od Zmajevog mosta do Tivolija i stigneš na dobar ručak.'],
 'Ovo je trka za ekipu. Skupi društvo, uzmite kola ili kombi, i uplatite rano, jer cena stalno raste.',
 '8 do 18 °C','Ljubljanski grad, Tromostovje, Metelkova','21 km: 59 € do 31. marta, a na kraju 85 €','trka/ljubljanski-maraton-2027/'),
('valensija.webp','Valensija','24. oktobar','bio','Trčao 2023.','21 km',
 ['Ovde je počeo moj SuperHalf: šest polumaratona u šest gradova, za jednu veliku medalju. Završio sam ga za manje od 24 meseca.',
  'Prijavio sam se dok još nije bilo pomame za startninama. Danas je drugačije, pa ovu trku planiraj prvu, a ostale oko nje.'],
 'Budi spreman kad se prijave otvore. Ako ne uspeš, pitaj agencije, često imaju startninu uz aranžman.',
 '15 do 25 °C','Grad umetnosti i nauke, vrtovi Turia, plaža Malvarosa','startninu proveri na sajtu trke','trka/polumaraton-u-valensiji-2027/'),
('kotor.webp','Boka','decembar','bio','Trčao 2022, 2023. i 2026.','5, 10, 21 i 42 km',
 ['Ovo je trka na kojoj nikad ne jurim vreme, nego zabavu. Svaki put se osećam kao na ekskurziji.',
  'Trči se uz zaliv, od Tivta do Starog grada u Kotoru. Spavam u apartmanu Popović, usred Starog grada, a posle trke tu svrate i mnogi moji prijatelji na pivo i rakiju.'],
 'Roštilj Tanjga u Kotoru. Ozbiljna preporuka. A prevoz do starta reši unapred, jer cilj nije u istom gradu.',
 'more, sunce ili kiša, spremi se za sve','Stari grad u Kotoru, Perast, tvrđava San Đovani','datum za 2027. još nije objavljen, prati ga na sajtu','blog/bokeski-polumaraton-2026/'),
]
ST=[]
def st(k,h): ST.append(f'<section class="s {k}">{h}</section>')
W='/tmp/w/vodic/'
AMS=sl(W+'ams.jpg',(30,0,1170,1600),1200);BG=sl(W+'bg.jpg',(0,0,1512,2016),1300)
MALE=[sl(W+'bg.jpg',(200,455,1190,1323),620),sl(W+'lug.jpg',(520,530,1290,1108),620),sl(W+'kop.jpg',(330,560,1130,1160),620),sl(W+'ist.jpg',(440,1480,1680,2570),620)]
import sys
if len(sys.argv)>1:
    st('kor2',f'<div class="ksl2" style="background-image:url({BG})"></div><div class="kt2"><p class="mrp">Jedna godina, 40 trka</p><h1>40 <span>za</span> 40</h1><p class="aut">Rista MajPipl · My Running People</p></div>')
else:
    st('kor1',f'<div class="ksl1" style="background-image:url({AMS})"></div><div class="kt1"><h1>Trči<br>i putuj</h1><p class="god27">2027</p></div><div class="kd"><div class="niz">{"".join(f"<i style=\'background-image:url({m})\'></i>" for m in MALE)}</div><p class="pod">12 vikenda koje bih preporučio drugaru</p><p class="aut">Rista MajPipl <span>My Running People</span></p></div>')
st('txt sf','<div class="fg" style="background-image:url('+sl(W+'bg.jpg',(0,452,1512,1147),1300)+')"></div>'+'''<h2>Zdravo, ja sam Rista</h2><p class="v">2018. sam istrčao 800 metara i rekao: gotovo, umirem.</p>
<p>Danas imam 35 polumaratona u 20 zemalja i jedan maraton. Nisam trener ni turistički vodič, a nisam ni brz. Ja sam onaj što na svakoj okrepi stane, popije vodu i pojede voće.</p>
<p>Ono što umem je da od trke napravim put. Od 2023. moja žena Branka i ja nemamo nijedno putovanje u inostranstvo koje nije ili letnji odmor ili trka. Te godine sam za 40. rođendan istrčao 40 trka, u sedam zemalja.</p>
<p>U ovom vodiču je 12 vikenda za 2027. Na nekima sam već bio, pa znam gde se jede i gde se greši. Neke gradove još nikad nisam video i idem prvi put ove godine, zbog mog velikog cilja: trka u svakoj zemlji Evrope. Na te možemo i zajedno.</p>
<p>Nema ocena i zvezdica. Samo ono što bih ti rekao da sedimo posle trke.</p><p class="potpis">Rista</p>''')
P35=[(2019,'Beograd, Tuzla, Zagreb, Ljubljana, Beograd'),(2022,'Split, Dubrovnik, Beograd, Podgorica, Boka'),(2023,'Malta, Madrid, Bukurešt, Ohrid, Marbelja, Valensija, Boka'),(2024,'Sevilja, Barselona, Lisabon, Prag, Dubrovnik, Kopenhagen, Skoplje, Beograd'),(2025,'Marakeš, Berlin, Budimpešta, Kardif'),(2026,'Pariz, Sofija, Beograd, Stokholm, Amsterdam, Boka')]
assert sum(len(b.split(', ')) for a,b in P35)==35
st('txt','<h2>Gde sam sve trčao</h2><div class="br35"><p><b>35</b>polumaratona</p><p><b>20</b>zemalja</p><p><b>1</b>maraton</p></div><table class="p35">'+''.join(f'<tr><td><b>{a}</b></td><td>{b}</td><td><i>{len(b.split(", "))}</i></td></tr>' for a,b in P35)+'</table><p>Maraton je bio u Atini 2025. Kraće trke sam trčao i u Italiji, Švajcarskoj, Turskoj i na Kipru.</p><p class="v">Ukupno 24 zemlje Evrope, i Maroko. Cilj je trka u svakoj zemlji Evrope.</p><p>U 2027. na redu je sedam novih: Poljska, Slovačka, Austrija, Letonija, Litvanija, Finska i Norveška. Idem i u Milano, 21. marta. Mapa je na <a href="https://myrunningpeople.com/gde-sam-trcao/">myrunningpeople.com/gde-sam-trcao</a>.</p>')
st('txt','''<h2>Kako ja biram trku</h2><ol class="prav">
<li><b>Polumaraton je prava mera.</b> Istrčiš ga za dva, dva i po sata, a ostane ti dan za grad i dobar ručak.</li>
<li><b>Prvo grad, pa trka.</b> Svejedno je da li ćeš Madrid obići u aprilu ili u junu. Onda idi kad je trka.</li>
<li><b>Uplati rano.</b> Startnina, tri noći za dvoje i dve karte za Maltu koštale su nas 2023. ukupno oko 220 evra, jer smo rezervisali tri meseca ranije.</li>
<li><b>Povedi nekog ko ne trči.</b> Ti si zauzet par sati, a ostatak puta je zajednički. I neko te čeka na cilju.</li>
<li><b>Spoji dva vikenda.</b> Dve zemlje, a let manje.</li>
<li><b>Ne juri vreme.</b> Ako hoćeš rekord, trči kući. Ovde gledaj gde si.</li></ol>''')
red=''.join(f'<tr><td>{d}</td><td><b>{n}</b></td><td><i class="{k}">{"bio sam" if k=="bio" else "idem 2027"}</i></td></tr>' for f,n,d,k,*_ in T)
st('txt',f'<h2>Moja godina na jednoj strani</h2><table class="god">{red}</table><p class="sit">Datumi, cene i ponude agencija provereni su krajem decembra 2026. Pre nego što platiš, pogledaj sajt trke. Sve na jednom mestu: <a href="{S}">myrunningpeople.com</a></p>')
ISTI={'Kruševac':'Varšava','Varšava':'Kruševac'}      # isti vikend, dva izbora: dele broj
for i,(f,n,d,k,o,du,tx,sav,vr,ob,ce,l) in enumerate(T,1):
    i-=i>2
    st('trka',f'''<div class="fs" style="background-image:url({grad(f)})"><span class="br">{i}</span><i class="{k}">{o}</i></div><div class="tt"><p class="dat">{d}{", isti vikend kao "+ISTI[n] if n in ISTI else ""}</p><h2>{n}</h2>{"".join(f"<p>{x}</p>" for x in tx)}<div class="sav"><b>Moj savet</b>{sav}</div><dl><div><dt>Dužine</dt><dd>{du}</dd></div><div><dt>Vreme</dt><dd>{vr}</dd></div><div><dt>Obiđi</dt><dd>{ob}</dd></div><div><dt>Koliko košta</dt><dd>{ce}</dd></div></dl><p class="lnk"><a href="{S}{l}">Prijava, put i smeštaj na sajtu</a></p></div>''')
st('txt sf','<div class="fg n" style="background-image:url('+sl(W+'lez.jpg',(0,780,1932,1537),1300)+')"></div>'+'''<h2>Greške koje sam već napravio, da ne moraš ti</h2><ul class="gr">
<li><b>Nisam proverio porodični kalendar.</b> Trka i bratova svadba istog dana.</li>
<li><b>Merio sam kofere dan pred put.</b> Oba su bila veća od dozvoljenog, pa smo sve prepakovali u torbu i ranac.</li>
<li><b>Stigao sam pet minuta pred start.</b> Presvlačio sam se na štandu sa patikama, a stvari ostavio kod prijatelja.</li>
<li><b>Pratio sam ljude, a ne oznake.</b> Trka od devet kilometara postala je dvanaest.</li>
<li><b>Računao sam da ću lako kroz granicu.</b> Uvek fali jedan papir.</li>
<li><b>Mislio sam da ću sve stići sâm.</b> Bez Branke, ekipe i kolega ne bi bilo ničega od ovoga.</li></ul>''')
st('txt','''<h2>Spisak pre nego što platiš</h2><ul class="ck">
<li>Datum je potvrđen na sajtu trke</li><li>Startnina je plaćena pre avionske karte</li><li>Smeštaj može da se otkaže</li><li>Pasoš važi, a za neke zemlje (na primer Vels) treba i viza</li><li>Putno osiguranje pokriva i trku</li><li>Mere kofera su proverene kod avio-kompanije</li><li>Porodični kalendar je čist</li></ul>
<h3>Veče pred trku</h3><ul class="ck"><li>Startni broj je na majici</li><li>Znaš kako stižeš na start i kako se vraćaš</li><li>Stara majica za čekanje na startu</li><li>Ništa novo na nogama</li><li>Dogovor gde se nalazite posle cilja</li></ul>''')
st('txt zut sf','<div class="fg n" style="background-image:url('+sl(W+'lug.jpg',(0,548,1536,1150),1300)+')"></div>'+'''<h2>Hajde sa mnom</h2><p class="v">Ako si se pronašao u nekom od ovih vikenda, piši mi na Instagramu.</p>
<p><b>Ideš na istu trku?</b> Javi se, pa se nađemo na startu. Trčim lagano i pričam sve vreme. Samo reci.</p>
<p><b>Ne znaš koju da izabereš?</b> Pošalji mi kad možeš, koliko trčiš i koliko bi da potrošiš. Reći ću ti gde bih ja išao na tvom mestu.</p>
<p><b>Bio si negde gde ja nisam?</b> Napiši svoju priču za sajt. Dovoljna su i dva saveta.</p>
<p class="kon"><a href="https://www.instagram.com/myrunningpeople">Instagram: @myrunningpeople</a><br><a href="https://www.tiktok.com/@ristamajpipl">TikTok: @ristamajpipl</a><br><a href="https://www.strava.com/clubs/myrunningpeople">Strava klub My Running People</a></p>
<p>Sve trke su na <a href="https://myrunningpeople.com">myrunningpeople.com</a>, a priču o 40 trka u jednoj godini čitaj na <a href="https://myrunningpeople.com/40-za-40/">myrunningpeople.com/40-za-40</a>.</p><p class="potpis">Vidimo se na startu. Rista</p>''')
kr=''.join(f'<li>{a}: {b}, {c}</li>' for a,b,c,_ in KRED)
st('txt','<h2>O ovom vodiču</h2><p>Tekst: Rista MajPipl. Izdaje: My Running People, prvo izdanje, januar 2027. Vodič je besplatan. Slobodno ga pošalji drugaru.</p><p>Ako ti je pomogao, časti me kafom: <a href="https://ko-fi.com/myrunningpeople">ko-fi.com/myrunningpeople</a></p><p>Temperature su proseci za taj deo godine u poslednjih deset godina (NASA POWER), osim za Maltu. Cene agencija su ponude Run Away Travels.</p><h3>Fotografije gradova</h3><ul class="kred">'+kr+'</ul><p class="sit">Fotografije su sa Wikimedia Commons i isečene su za ovaj format. Fotografije na kojima je Rista su iz njegove arhive.</p>')
C=css+'''@page{size:148mm 210mm;margin:0}*{box-sizing:border-box;margin:0}body{font:400 12.4pt/1.5 Barlow;color:#221512}a{color:inherit}
.s{width:148mm;height:210mm;page-break-after:always;position:relative;overflow:hidden;background:#fff}h1,h2,h3{font-family:"Barlow Condensed";font-weight:700;line-height:1.04}h2{font-size:29pt;margin-bottom:5mm}h3{font-size:17pt;margin:6mm 0 3mm}
.txt{padding:16mm 14mm}.txt p{margin-bottom:3.4mm}.v{font:700 17pt/1.2 "Barlow Condensed"}.potpis{font:700 19pt "Barlow Condensed";margin-top:6mm}.sit{font-size:10pt;color:#6b5c56}
.kor{background:#221512;color:#fff}.ksl{height:128mm;background-size:cover;background-position:50% 22%}.kt{padding:9mm 13mm}.mrp{display:inline-block;background:#ffd91a;color:#221512;font:700 15pt/1 "Barlow Condensed";padding:2mm 3mm;border-radius:1.5mm;margin-bottom:4mm}h1{font-size:49pt;color:#ffd91a}.pod{font-size:15pt;margin:3mm 0 6mm}.aut{font-weight:600}
.prav{padding:0;list-style:none;counter-reset:a}.prav li{counter-increment:a;padding-left:13mm;position:relative;margin-bottom:4.4mm}.prav li:before{content:counter(a);position:absolute;left:0;top:0;width:9mm;height:9mm;background:#ffd91a;border-radius:1.5mm;font:700 16pt/9mm "Barlow Condensed";text-align:center}.prav b,.gr b{display:block;font:700 14.5pt/1.2 "Barlow Condensed"}
.god{width:100%;border-collapse:collapse;margin-bottom:6mm}.god td{padding:2.5mm 0;border-bottom:.3mm solid #ddd3cc}.god b{font:700 15pt/1 "Barlow Condensed"}.god td:last-child{text-align:right}
i.bio,i.idem{font-style:normal;font-weight:600;font-size:9.5pt;padding:1mm 2.6mm;border-radius:1.2mm;background:#221512;color:#fff;white-space:nowrap}i.idem{background:#ffd91a;color:#221512}
.fs{height:66mm;background-size:cover;background-position:center;position:relative}.br{position:absolute;left:12mm;bottom:-6mm;width:15mm;height:15mm;background:#ffd91a;border-radius:2mm;font:700 26pt/15mm "Barlow Condensed";text-align:center}.fs i{position:absolute;right:12mm;bottom:4mm}
.tt{padding:8.5mm 12mm 0}.tt h2{font-size:27pt;margin:0 0 3mm}.dat{font-weight:600;color:#6b5c56}.tt>p:not(.dat){margin-bottom:2.4mm;font-size:11.9pt;line-height:1.43}
.sav{border-left:1.4mm solid #ffd91a;background:#fbf6e2;padding:2.4mm 4mm;font-size:11.6pt;line-height:1.4;margin:3.4mm 0}.sav b{display:block;font:700 13pt "Barlow Condensed"}dl div{display:flex;gap:4mm;padding:1.3mm 0;border-top:.25mm solid #ddd3cc;font-size:10.7pt;line-height:1.35}dt{flex:0 0 24mm;color:#6b5c56}dd{font-weight:500}.lnk{margin-top:2mm;font-weight:600}
.gr,.ck{padding:0;list-style:none}.gr li{margin-bottom:4.6mm;padding-left:5mm;border-left:1.2mm solid #ffd91a}.ck li{padding:1.5mm 0 1.5mm 8mm;position:relative}.ck li:before{content:"";position:absolute;left:0;top:2.4mm;width:4mm;height:4mm;border:.5mm solid #221512;border-radius:.8mm}
.zut{background:#ffd91a}
.sf{padding-top:78mm}.fg{position:absolute;left:0;top:0;width:100%;height:68mm;background-size:cover;background-position:center}.sf .fg.n{height:58mm}.sf:has(.n){padding-top:66mm}.sf h2{margin-bottom:3.4mm;font-size:26pt}.sf p{margin-bottom:2.6mm;font-size:11.6pt;line-height:1.42}.sf .v{font-size:15.5pt;line-height:1.15}.sf .potpis{margin-top:3mm;font-size:16pt}.sf .gr li{margin-bottom:2.7mm;font-size:11pt;line-height:1.35}.sf .kon{font-size:14pt}
.br35{display:flex;gap:4mm;margin-bottom:6mm}.br35 p{flex:1;background:#ffd91a;border-radius:2mm;padding:3mm 4mm;margin:0;font-size:11pt;line-height:1.2}.br35 b{display:block;font:700 38pt/1 "Barlow Condensed"}.p35{width:100%;border-collapse:collapse;margin-bottom:6mm}.p35 td{padding:2.6mm 0;border-bottom:.3mm solid #ddd3cc;vertical-align:top;font-size:11.5pt;line-height:1.35}.p35 td:first-child{width:17mm}.p35 b{font:700 16pt/1 "Barlow Condensed"}.p35 td:last-child{text-align:right;width:9mm}.p35 i{font:700 14pt/1 "Barlow Condensed"}
.kor1,.kor2{background:#221512;color:#fff}.ksl1{position:absolute;inset:0 0 42mm;background-size:cover;background-position:50% 0}.kt1{position:absolute;left:11mm;top:9mm;right:11mm}.kt1 h1{font-size:74pt;line-height:.86;color:#221512}.god27{position:absolute;right:0;top:3mm;background:#ffd91a;color:#221512;font:700 34pt/1 "Barlow Condensed";padding:2.4mm 4mm;border-radius:2mm}
.kd{position:absolute;left:0;right:0;bottom:0;background:#221512;padding:0 11mm 8mm}.niz{display:flex;gap:2.5mm;margin-top:-13mm}.niz i{flex:1;height:26mm;background-size:cover;background-position:center;border:1mm solid #ffd91a;border-radius:1.6mm}.kd .pod{font:700 19pt/1.1 "Barlow Condensed";color:#ffd91a;margin:5mm 0 1.6mm}.kd .aut span{float:right;font-weight:400}
.ksl2{position:absolute;inset:0 0 52mm;background-size:cover;background-position:50% 60%}.kt2{position:absolute;left:0;right:0;bottom:0;height:66mm;background:#221512;padding:8mm 11mm;clip-path:polygon(0 12mm,100% 0,100% 100%,0 100%);padding-top:17mm}.kt2 h1{font-size:50pt;color:#ffd91a}.kt2 h1 span{color:#fff}.kt2 .mrp{font-size:13pt;margin-bottom:3mm}.kt2 .aut{margin-top:3mm}.kon{font:700 16pt/1.4 "Barlow Condensed"}.kred{font-size:10pt;line-height:1.6;padding-left:4mm;margin-bottom:4mm}'''
h=f'<!DOCTYPE html><html lang="sr-Latn"><head><meta charset="utf-8"><title>Trči i putuj 2027</title><style>{C}</style></head><body>{"".join(ST)}</body></html>'
open('/tmp/w/vodic/v.html','w').write(h)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');g=b.new_page();g.goto('file:///tmp/w/vodic/v.html');g.wait_for_timeout(700)
    print(g.evaluate("[...document.querySelectorAll('.s')].map((s,i)=>[i+1,Math.round((Math.max(...[...s.querySelectorAll('p,li,dl,table')].map(e=>e.getBoundingClientRect().bottom))-s.getBoundingClientRect().bottom)/3.78)]).filter(x=>x[1]>-4)"))
    g.pdf(path='/tmp/w/vodic/B.pdf' if len(sys.argv)>1 else '/mnt/user-data/outputs/Trci i putuj 2027.pdf',prefer_css_page_size=True,print_background=True,tagged=True,outline=True);b.close()

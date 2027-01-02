"""Zemlje van osnovnog spiska: kod -> (srpski, engleski, „u zemlji“, deo sveta). Nova zemlja = novi red; koriste ga sajt.py, osvezi.py i ideje.py."""
SVET = {
    "us": ("SAD", "USA", "u SAD", "severna"), "ca": ("Kanada", "Canada", "u Kanadi", "severna"), "mx": ("Meksiko", "Mexico", "u Meksiku", "severna"), "pa": ("Panama", "Panama", "u Panami", "severna"),
    "cr": ("Kostarika", "Costa Rica", "u Kostariki", "severna"), "jm": ("Jamajka", "Jamaica", "na Jamajci", "severna"), "cw": ("Kurasao", "Curaçao", "na Kurasau", "severna"), "aw": ("Aruba", "Aruba", "na Arubi", "severna"), "ky": ("Kajmanska Ostrva", "Cayman Islands", "na Kajmanskim Ostrvima", "severna"),
    "cu": ("Kuba", "Cuba", "na Kubi", "severna"), "gl": ("Grenland", "Greenland", "na Grenlandu", "severna"),
    "br": ("Brazil", "Brazil", "u Brazilu", "juzna"), "ar": ("Argentina", "Argentina", "u Argentini", "juzna"), "cl": ("Čile", "Chile", "u Čileu", "juzna"), "pe": ("Peru", "Peru", "u Peruu", "juzna"), "co": ("Kolumbija", "Colombia", "u Kolumbiji", "juzna"),
    "ec": ("Ekvador", "Ecuador", "u Ekvadoru", "juzna"), "py": ("Paragvaj", "Paraguay", "u Paragvaju", "juzna"), "ve": ("Venecuela", "Venezuela", "u Venecueli", "juzna"),
    "au": ("Australija", "Australia", "u Australiji", "okeanija"), "nz": ("Novi Zeland", "New Zealand", "na Novom Zelandu", "okeanija"),
    "za": ("Južna Afrika", "South Africa", "u Južnoj Africi", "afrika"), "ma": ("Maroko", "Morocco", "u Maroku", "afrika"), "tn": ("Tunis", "Tunisia", "u Tunisu", "afrika"), "eg": ("Egipat", "Egypt", "u Egiptu", "afrika"), "et": ("Etiopija", "Ethiopia", "u Etiopiji", "afrika"),
    "ke": ("Kenija", "Kenya", "u Keniji", "afrika"), "tz": ("Tanzanija", "Tanzania", "u Tanzaniji", "afrika"), "rw": ("Ruanda", "Rwanda", "u Ruandi", "afrika"), "bw": ("Bocvana", "Botswana", "u Bocvani", "afrika"), "zw": ("Zimbabve", "Zimbabwe", "u Zimbabveu", "afrika"),
    "mg": ("Madagaskar", "Madagascar", "na Madagaskaru", "afrika"), "ng": ("Nigerija", "Nigeria", "u Nigeriji", "afrika"), "sn": ("Senegal", "Senegal", "u Senegalu", "afrika"), "mu": ("Mauricijus", "Mauritius", "na Mauricijusu", "afrika"), "ug": ("Uganda", "Uganda", "u Ugandi", "afrika"),
    "jp": ("Japan", "Japan", "u Japanu", "azija"), "kr": ("Južna Koreja", "South Korea", "u Južnoj Koreji", "azija"), "cn": ("Kina", "China", "u Kini", "azija"), "hk": ("Hongkong", "Hong Kong", "u Hongkongu", "azija"), "tw": ("Tajvan", "Taiwan", "na Tajvanu", "azija"),
    "th": ("Tajland", "Thailand", "u Tajlandu", "azija"), "vn": ("Vijetnam", "Vietnam", "u Vijetnamu", "azija"), "kh": ("Kambodža", "Cambodia", "u Kambodži", "azija"), "la": ("Laos", "Laos", "u Laosu", "azija"), "my": ("Malezija", "Malaysia", "u Maleziji", "azija"),
    "id": ("Indonezija", "Indonesia", "u Indoneziji", "azija"), "sg": ("Singapur", "Singapore", "u Singapuru", "azija"), "ph": ("Filipini", "Philippines", "na Filipinima", "azija"), "in": ("Indija", "India", "u Indiji", "azija"), "np": ("Nepal", "Nepal", "u Nepalu", "azija"),
    "lk": ("Šri Lanka", "Sri Lanka", "na Šri Lanki", "azija"), "bd": ("Bangladeš", "Bangladesh", "u Bangladešu", "azija"), "mv": ("Maldivi", "Maldives", "na Maldivima", "azija"), "ae": ("Ujedinjeni Arapski Emirati", "United Arab Emirates", "u Emiratima", "azija"),
    "qa": ("Katar", "Qatar", "u Kataru", "azija"), "sa": ("Saudijska Arabija", "Saudi Arabia", "u Saudijskoj Arabiji", "azija"), "om": ("Oman", "Oman", "u Omanu", "azija"), "jo": ("Jordan", "Jordan", "u Jordanu", "azija"), "lb": ("Liban", "Lebanon", "u Libanu", "azija"),
    "kw": ("Kuvajt", "Kuwait", "u Kuvajtu", "azija"), "mn": ("Mongolija", "Mongolia", "u Mongoliji", "azija"), "mo": ("Makao", "Macao", "u Makau", "azija"),
    "il": ("Izrael", "Israel", "u Izraelu", "azija"), "kz": ("Kazahstan", "Kazakhstan", "u Kazahstanu", "azija"), "uz": ("Uzbekistan", "Uzbekistan", "u Uzbekistanu", "azija"), "tj": ("Tadžikistan", "Tajikistan", "u Tadžikistanu", "azija"),
}
# evropske zemlje koje nisu u spisku za prijavu trke
EVROPA = {
    "dk": ("Danska", "Denmark", "u Danskoj"), "no": ("Norveška", "Norway", "u Norveškoj"), "se": ("Švedska", "Sweden", "u Švedskoj"), "fi": ("Finska", "Finland", "u Finskoj"), "is": ("Island", "Iceland", "na Islandu"), "ie": ("Irska", "Ireland", "u Irskoj"),
    "nl": ("Holandija", "Netherlands", "u Holandiji"), "be": ("Belgija", "Belgium", "u Belgiji"), "ee": ("Estonija", "Estonia", "u Estoniji"), "lv": ("Letonija", "Latvia", "u Letoniji"), "lt": ("Litvanija", "Lithuania", "u Litvaniji"), "mt": ("Malta", "Malta", "na Malti"),
    "am": ("Jermenija", "Armenia", "u Jermeniji"), "cy": ("Kipar", "Cyprus", "na Kipru"), "md": ("Moldavija", "Moldova", "u Moldaviji"), "ru": ("Rusija", "Russia", "u Rusiji"), "fo": ("Farska Ostrva", "Faroe Islands", "na Farskim Ostrvima"),
    "ad": ("Andora", "Andorra", "u Andori"), "az": ("Azerbejdžan", "Azerbaijan", "u Azerbejdžanu"), "by": ("Belorusija", "Belarus", "u Belorusiji"), "ge": ("Gruzija", "Georgia", "u Gruziji"), "li": ("Lihtenštajn", "Liechtenstein", "u Lihtenštajnu"), "lu": ("Luksemburg", "Luxembourg", "u Luksemburgu"), "mc": ("Monako", "Monaco", "u Monaku"), "sm": ("San Marino", "San Marino", "u San Marinu"), "ua": ("Ukrajina", "Ukraine", "u Ukrajini"), "va": ("Vatikan", "Vatican City", "u Vatikanu"),
}
SVE = SVET | EVROPA
IMENA = {k: v[0] for k, v in SVE.items()}
ENGLESKI = {v[0]: v[1] for v in SVE.values()}
U_ZEMLJI = {v[0]: v[2] for v in SVE.values()}
VAN_EVROPE = {v[0] for v in SVET.values()}
EXYU = {"Srbija", "Hrvatska", "Slovenija", "Bosna i Hercegovina", "Crna Gora", "Severna Makedonija"}
DEO = {v[0]: v[3] for v in SVET.values()}
DELOVI = [("srbija", "Srbija"), ("region", "Region"), ("evropa", "Evropa"), ("azija", "Azija"), ("afrika", "Afrika"), ("severna", "Severna Amerika"), ("juzna", "Južna Amerika"), ("okeanija", "Australija i Okeanija"), ("", "Ceo svet")]
def deo_sveta(zemlja): return "srbija" if zemlja == "Srbija" else "region" if zemlja in EXYU else DEO.get(zemlja, "evropa") if zemlja else ""

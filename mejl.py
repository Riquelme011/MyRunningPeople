"""Nedeljni mejl. Sajt ga svake noći sam sastavi iz kalendara i tekstova; uvod piše Rista na /upravljanje/, a šalje ga server/mejl.js."""
import ideje
from datetime import timedelta
from html import escape as e
TXT = {False: dict(ovaj="Ovog vikenda", sled="Sledećeg vikenda", red="Sledeće na redu", spremi="Vreme je da se prijaviš", spremi_p="Do starta je još 10 do 16 nedelja, taman za dobru pripremu. Proveri kod organizatora da li su prijave otvorene.", citaj="Za čitanje", dug="Pogledaj ceo kalendar", nedelja="za %s nedelja", zasto="Dobijaš ovaj mejl jer si se prijavio na myrunningpeople.com.", odjava="Odjavi me", strava="Trči sa nama na Stravi: učlani se u klub", otvori="Otvori", tema="Trke ovog vikenda i šta sledi"),
       True: dict(ovaj="This weekend", sled="Next weekend", red="Coming up", spremi="Time to enter", spremi_p="The start is 10 to 16 weeks away, just right for good training. Check with the organiser that entries are open.", citaj="Worth a read", dug="See the full calendar", nedelja="in %s weeks", zasto="You get this email because you signed up at myrunningpeople.com.", odjava="Unsubscribe", strava="Run with us on Strava: join the club", otvori="Open", tema="Races this weekend and what comes next")}

def sastavi(trke, citanje, cfg, danas, vikendi, adresa, en=False):
    """trke su na traženom jeziku; citanje = [(naslov, opis, put, slika)]; adresa(put) daje putanju bez domena."""
    X = TXT[en]; a = lambda p: cfg["adresa"] + "/" + adresa(p); (v1, v2) = vikendi
    trke = [t for t in trke if ideje.nadohvat(t)]
    blizu = lambda t: 9999 if t["km"] is None else t["km"]      # najviše osam po vikendu, i u naslovu mejla: prvo najbliže
    izm = lambda od, do: sorted(sorted((t for t in trke if t["datum"] <= do and t["kraj"] >= od), key=blizu)[:8], key=lambda t: (t["datum"], blizu(t)))
    prvi, drugi = izm(*v1), izm(*v2); imena = {t["slug"] for t in prvi + drugi}
    dalje = [t for t in trke if t["datum"] > v2[1] and t["slug"] not in imena][:max(0, 5 - len(imena))]
    spremi = [t for t in trke if t["potvrdjeno"] and 70 <= (t["datum"] - danas).days <= 112 and {"polu", "maraton"} & set(t["duz"]) and t["slug"] not in {x["slug"] for x in dalje} and t["grad"] not in ideje.MAJORI]          # za majore su prijave odavno zatvorene
    spremi = sorted(sorted(spremi, key=lambda t: (t["km"] is None or t["km"] > 1000, not t["foto"], t["datum"]))[:3], key=lambda t: t["datum"])
    F = "font-family:Arial,Helvetica,sans-serif;"; NAS = f'style="margin:0 0 10px;{F}font-size:23px;line-height:28px;color:#221512"'
    def red(t, dod=""):
        km = " / ".join(t["distance"]); sit = ", ".join(x for x in (f"{t['mesto']}, {t['drz']}" if t["drz"] and t["drz"] != t["mesto"] else t["mesto"], km, dod) if x)
        return f'<tr><td width="66" valign="top" style="padding:8px 14px 8px 0"><table role="presentation" width="66" cellpadding="0" cellspacing="0"><tr><td align="center" bgcolor="#ffd91a" style="{F}font-size:20px;line-height:24px;font-weight:bold;color:#221512;padding:9px 2px;border-radius:6px">{t["datum"].day}.{t["datum"].month}.</td></tr></table></td><td valign="middle" style="padding:8px 0;{F}font-size:17px;line-height:23px;color:#221512"><a href="{e(a(t["url"]))}" style="color:#221512;font-weight:bold">{e(t["ime"])}</a><br><span style="color:#655c57;font-size:15px">{e(sit)}</span></td></tr>'
    def deo(n, telo, pod=""): return f'<tr><td style="padding:26px 28px 4px"><h2 {NAS}>{e(n)}</h2>{f"<p style={chr(34)}margin:0 0 8px;{F}font-size:16px;line-height:23px;color:#655c57{chr(34)}>{e(pod)}</p>" if pod else ""}{telo}</td></tr>'
    tab = lambda l, f=red: f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{"".join(map(f, l))}</table>'
    s = ""
    prvo = sorted(prvi or drugi or dalje, key=blizu)[:2] if prvi or drugi else dalje[:2]; tema = (X["ovaj"] if prvi else X["sled"] if drugi else X["red"]) + ": " + ", ".join(t["ime"] for t in prvo) if prvo else X["tema"]
    if prvi: s += deo(X["ovaj"], tab(prvi))
    if drugi: s += deo(X["sled"], tab(drugi))
    if dalje: s += deo(X["red"], tab(dalje))
    if spremi: s += deo(X["spremi"], tab(spremi, lambda t: red(t, X["nedelja"] % round((t["datum"] - danas).days / 7))), X["spremi_p"])
    if citanje:
        n, o, p, sl = citanje[danas.isocalendar()[1] % len(citanje)]
        sl = f'<a href="{e(a(p))}"><img src="{e(cfg["adresa"] + sl)}" width="544" alt="" style="display:block;width:100%;max-width:544px;height:auto;border-radius:8px;margin:0 0 12px"></a>' if sl else ""
        s += deo(X["citaj"], sl + f'<p style="margin:0 0 12px;{F}font-size:17px;line-height:25px;color:#221512"><a href="{e(a(p))}" style="color:#221512;font-weight:bold">{e(n)}</a><br>{e(o)}</p>')
    s += f'<tr><td style="padding:22px 28px 32px"><table role="presentation" cellpadding="0" cellspacing="0"><tr><td bgcolor="#221512" style="border-radius:6px"><a href="{e(a(""))}" style="display:inline-block;padding:14px 22px;{F}font-size:17px;font-weight:bold;color:#ffd91a;text-decoration:none">{X["dug"]}</a></td></tr></table>' + (f'<p style="margin:16px 0 0;{F}font-size:17px;line-height:25px"><a href="{e(cfg["strava"])}" style="color:#221512;font-weight:bold">{X["strava"]}</a></p>' if cfg.get("strava") else "") + '</td></tr>'
    return f'''<!DOCTYPE html><html lang="{"en" if en else "sr-Latn"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>{e(tema if len(tema) <= 90 else tema[:88].rsplit(" ", 1)[0] + "…")}</title></head>
<body data-dan="{danas}" style="margin:0;padding:0;background:#f3efe6"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" bgcolor="#f3efe6"><tr><td align="center" style="padding:20px 10px"><table role="presentation" width="600" cellpadding="0" cellspacing="0" bgcolor="#ffffff" style="width:100%;max-width:600px;border-radius:10px;overflow:hidden">
<tr><td bgcolor="#15100e" style="padding:20px 28px"><a href="{e(a(""))}"><img src="{cfg["adresa"]}/logo-mejl.png" width="260" height="47" alt="My Running People" style="display:block;border:0;color:#ffd91a;{F}font-size:22px;font-weight:bold"></a></td></tr>
<!--UVOD-->{s}<tr><td style="padding:18px 28px 24px;border-top:1px solid #e6e1d8;{F}font-size:14px;line-height:21px;color:#655c57">{X["zasto"]} <a href="{e(a("odjava/"))}" data-odjava style="color:#655c57">{X["odjava"]}</a></td></tr></table></td></tr></table></body></html>'''

#!/usr/bin/env python3
"""Pauschbeträge für Kinder mit Behinderung. Aufruf: behinderung.py eingabe.json | --beispiel"""
import json, sys

JAHRE = (2025, 2026)                       # Beträge am Gesetz geprüft
STAFFEL = {20:384,30:620,40:860,50:1140,60:1440,70:1780,80:2120,90:2460,100:2840}  # § 33b Abs. 3
ERHOEHT = 7400                             # hilflos, blind, taubblind; Pflegegrad 4/5 (§ 65 Abs. 2 EStDV)
MERKZEICHEN = {"G","aG","B","H","Bl","TBl","Gl","RF"}
MINDESTTAGE = 37                           # über 10 % des Jahres; Näherung zu Sächs. FG 2 K 936/23
STUFEN = (15340, 51130)                    # § 33 Abs. 3
KOSTEN = {"krankheit":(24,25),"pflege":(27,28),"behinderung":(30,31),"sonstige":(37,38)}  # Anlage agB 2025

def offene(d):
    f = [k for k in ("jahr","zusammenveranlagung","gesamtbetrag_der_einkuenfte","anzahl_kinder","kosten","kinder") if d.get(k) is None]
    for k in d.get("kinder") or []:
        n = k.get("name","?")
        noetig = ["gdb","merkzeichen","pflegegrad","pflege","nachweis_gueltig","volljaehrig","wohngruppe"]
        if d.get("zusammenveranlagung") is False: noetig.append("anteil")
        f += [f"{n}: {x}" for x in noetig if k.get(x) is None]
        if k.get("nachweis_gueltig") is False: f.append(f"{n}: gültiger nachweis für das Steuerjahr fehlt (§ 65 EStDV)")
        for m in k.get("merkzeichen") or []:
            if m not in MERKZEICHEN: sys.exit(f"{n}: unbekanntes Merkzeichen {m}")
        if isinstance(k.get("pflege"), dict):
            f += [f"{n}: pflege.{x}" for x in (("durch","weitere_personen","tage_zu_hause") if k.get("wohngruppe") else ("durch","weitere_personen")) if k["pflege"].get(x) is None]
        elif k.get("pflege") is True: f.append(f"{n}: pflege.durch, pflege.weitere_personen")
    for name, w in (d.get("kosten") or {}).items():
        if name not in KOSTEN: sys.exit(f"unbekannte Kosten: {name}")
        f += [f"kosten.{name}.{x}" for x in ("betrag","erstattung") if w.get(x) is None]
    return f

def zumutbar(gde, kinder):
    """Stufenweise (BFH VI R 75/14); Sätze für Eltern."""
    a, b = STUFEN; s = (1,1,2) if kinder >= 3 else (2,3,4)
    gde = max(gde, 0)
    return int((min(gde,a)*s[0] + max(min(gde,b)-a,0)*s[1] + max(gde-b,0)*s[2])/100 + 1e-9)

def kind(k, jahr, zusammen):
    mz, gdb, pg = set(k["merkzeichen"]), k["gdb"], k["pflegegrad"]
    anteil = 1 if zusammen else k["anteil"]
    erhoeht = bool(mz & {"H","Bl","TBl"}) or pg >= 4
    pausch = ERHOEHT if erhoeht else STAFFEL.get(min(gdb,100)//10*10, 0)
    fahrt = 4500 if erhoeht or "aG" in mz else 900 if gdb >= 80 or (gdb >= 70 and "G" in mz) else 0
    p, pflege = k["pflege"], 0
    if p:
        satz = 1800 if pg >= 4 or "H" in mz else {2:600,3:1100}.get(pg,0)
        eigene = 2 if p["durch"] == 3 else 1
        pflege = satz*eigene/(eigene+p["weitere_personen"])
        if k["wohngruppe"] and p["tage_zu_hause"] < MINDESTTAGE: pflege = 0
    r = dict(name=k["name"], behinderten_pauschbetrag=round(pausch*anteil,2),
             fahrtkostenpauschale=round(fahrt*anteil,2), pflege_pauschbetrag=round(pflege,2), hinweise=[])
    if k["wohngruppe"] and p:
        r["hinweise"].append(f"Wohngruppe/Heim: {p['tage_zu_hause']} Pflegetage zu Hause, nötig als Richtwert mindestens {MINDESTTAGE}. Kalender als Nachweis führen; Einzelfallentscheidung des Finanzamts.")
    if k["volljaehrig"]:
        r["hinweise"].append("Volljährig: Übertragung nur mit Anspruch auf Kindergeld/Freibetrag. Bei Behinderung vor 25 und fehlendem Selbstunterhalt Anlage Kind Zeile 21, sonst Zeile 16 ff. (Ausbildung).")
    if gdb >= 80 and not erhoeht:
        r["hinweise"].append("Prüfen: Merkzeichen H/Bl/TBl oder Pflegegrad 4/5 vorhanden? Dann 7.400 € statt Staffel und 4.500 € Fahrtkosten.")
    if jahr != 2025: r["hinweise"].append("Zeilen nur für 2025 hinterlegt."); return r
    z = {"59": dict(grad=gdb, gueltigkeit="laut Ausweis/Bescheid")} if pausch else {}
    if pausch:
        if mz & {"G","aG"}: z["60"] = 1
        if erhoeht: z["61"] = 1
        if not zusammen: z["63"] = f"{anteil*100:g} % (nur bei gemeinsamem Antrag, sonst je Hälfte)"
    if fahrt:
        z["65" if fahrt == 4500 else "64"] = 1
        if not zusammen: z["66"] = f"{anteil*100:g} % (nur bei gemeinsamem Antrag, sonst je Hälfte)"
    r["anlage_kind"] = z
    if pflege:
        a = {"11-12":"Name, Anschrift, Geburtsdatum, Verwandtschaft", "13":"IdNr. des Kindes: trägt der Nutzer selbst ein", "14":"Wohnsitz Inland: Nutzer bestätigt"}
        if pg >= 2: a["15"] = min(pg,4)
        if "H" in mz: a["16"] = 1
        a["17"], a["18"] = p["durch"], p["weitere_personen"]
        r["anlage_aussergewoehnliche_belastungen"] = a
    return r

def rechne(d):
    f = offene(d)
    if f: return dict(status="OFFEN, bitte nachfragen", fehlt=f)
    if d["jahr"] not in JAHRE: sys.exit("Beträge für dieses Jahr erst am Gesetz prüfen (§§ 33, 33b EStG).")
    kinder = [kind(k, d["jahr"], d["zusammenveranlagung"]) for k in d["kinder"]]
    zeilen, kosten = {}, 0
    for name, w in d["kosten"].items():
        a, b = KOSTEN[name]; zeilen[str(a)], zeilen[str(b)] = w["betrag"], w["erstattung"]
        kosten += max(w["betrag"]-w["erstattung"], 0)
    fahrt = sum(k["fahrtkostenpauschale"] for k in kinder)
    zb = zumutbar(d["gesamtbetrag_der_einkuenfte"], d["anzahl_kinder"])
    ab33 = max(round(kosten+fahrt-zb, 2), 0)
    fest = sum(k["behinderten_pauschbetrag"]+k["pflege_pauschbetrag"] for k in kinder)
    r = dict(kinder=kinder, zumutbare_belastung=zb, abziehbar_nach_33=ab33, pauschbetraege=fest,
             abzug_gesamt=round(fest+ab33,2),
             hinweis="Abzug vom Einkommen, nicht von der Steuer. Zumutbare Belastung steigt mit dem Vermietungsüberschuss. Keine Kosten eintragen, die der Pauschbetrag abgilt (laufende Pflege, Alltagshilfe, Wäsche), und keine Fahrtkosten neben der Pauschale.")
    if d["jahr"] == 2025: r["kosten_zeilen"] = zeilen
    return r

BEISPIEL = {"jahr":2025,"zusammenveranlagung":True,"gesamtbetrag_der_einkuenfte":80000,"anzahl_kinder":3,"kosten":{},
 "kinder":[{"name":"Kind 1","gdb":100,"merkzeichen":["H"],"pflegegrad":0,"nachweis_gueltig":True,"volljaehrig":False,"wohngruppe":False,
            "pflege":{"durch":3,"weitere_personen":0}}]}

if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2: sys.exit(__doc__)
    if sys.argv[1] == "--beispiel": print(json.dumps(BEISPIEL, indent=2, ensure_ascii=False))
    else: print(json.dumps(rechne(json.load(open(sys.argv[1], encoding="utf-8-sig"))), indent=2, ensure_ascii=False))

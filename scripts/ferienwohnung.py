"""Ferienwohnung und kurzfristige Vermietung: Aufteilung und Zeilen der Anlage V-FeWo 2025. Wird von vermieter.py genutzt."""
import sys

ARTEN = ("ferienwohnung", "kurzfristig")
VORBEHALT = ("nein", "begrenzt", "jederzeit")

def privat(f):
    """Selbst genutzt, unentgeltlich überlassen oder Selbstnutzung vorbehalten?"""
    return f["selbstnutzungstage"] != 0 or f["selbstnutzung_vorbehalten"] != "nein"

def prognose_noetig(f, jahr):
    """BMF 08.10.2004 Rz. 16, 21; BFH 12.08.2025 IX R 23/24 (Durchschnitt aus 3 bis 5 Jahren)."""
    if privat(f) or not isinstance(f["ortsuebliche_tage"], (int, float)): return True
    reihe = f["vergleichsjahre"] + [f] if len(f["vergleichsjahre"]) >= 2 else [f]
    return sum(j["vermietungstage"] for j in reihe) <= 0.75*sum(j["ortsuebliche_tage"] for j in reihe)

def offene(f, jahr):
    if f is None: return [""]
    if not f: return []
    fehlt = [k for k in ("art","tage","vermietungstage","selbstnutzungstage","selbstnutzung_vorbehalten",
             "hotelaehnlich","kleinunternehmer","nur_vermietung") if f.get(k) is None]
    nutzung_bekannt = f.get("selbstnutzungstage") is not None and f.get("selbstnutzung_vorbehalten") is not None
    if f.get("selbstnutzung_vorbehalten") == "begrenzt" and f.get("vorbehaltene_tage") is None: fehlt.append("vorbehaltene_tage")
    if not nutzung_bekannt or not privat(f):   # Zeilen 10-13 nur bei reiner Vermietung
        fehlt += [k for k in ("ortsuebliche_tage","vergleichsjahre","vermittler_ohne_eigennutzung","nahe_eigener_wohnung",
                  "weitere_selbst_genutzte_im_ort") if f.get(k) is None]
        andere = f.get("vergleichsjahre") or []
        if any(j.get(k) is None for j in andere for k in ("jahr","vermietungstage","ortsuebliche_tage")):
            fehlt.append("vergleichsjahre (jahr, vermietungstage, ortsuebliche_tage)")
        elif andere and jahr:
            alle = sorted([j["jahr"] for j in andere]+[jahr])
            if alle != list(range(alle[0], alle[0]+len(alle))) or len(alle) > 5:
                fehlt.append("vergleichsjahre (mit dem Steuerjahr lückenlos, höchstens 5 Jahre)")
    widerspruch = f.get("selbstnutzung_vorbehalten") == "nein" and f.get("selbstnutzungstage") != 0   # meldet pruefe()
    if not fehlt and not widerspruch and prognose_noetig(f, jahr) and f.get("prognose_positiv") is None: fehlt.append("prognose_positiv")
    return ["."+k for k in fehlt]

def pruefe(o):
    """Bricht ab, wenn Angaben sich widersprechen oder das Skript den Fall nicht abdeckt."""
    f, n = o["ferienwohnung"], o["name"]
    if not f: return
    if f["art"] not in ARTEN: sys.exit(f"{n}: ferienwohnung.art muss einer von {ARTEN} sein")
    if f["selbstnutzung_vorbehalten"] not in VORBEHALT: sys.exit(f"{n}: selbstnutzung_vorbehalten muss einer von {VORBEHALT} sein")
    s = f["selbstnutzungstage"]
    if s == "unklar": s = 0
    elif isinstance(s, str): sys.exit(f"{n}: selbstnutzungstage muss eine Zahl oder \"unklar\" sein")
    if f["selbstnutzung_vorbehalten"] == "nein" and f["selbstnutzungstage"] != 0:
        sys.exit(f"{n}: Selbstnutzung angegeben, aber nicht vorbehalten; \"begrenzt\" oder \"jederzeit\" klären")
    if min(s, f["vermietungstage"], f["tage"]) < 0 or f["tage"] > 366 or max(s, f.get("vorbehaltene_tage") or 0)+f["vermietungstage"] > f["tage"]:
        sys.exit(f"{n}: Tage passen nicht zusammen (Vermietung, Selbstnutzung und Vorbehalt höchstens {f['tage']})")
    if f["hotelaehnlich"]: sys.exit(f"{n}: möglicherweise gewerblich (H 15.7 Abs. 2 EStH), dann Anlage G statt V: Steuerberatung")
    if not f["kleinunternehmer"]: sys.exit(f"{n}: Umsatzsteuer bei kurzfristiger Beherbergung ist hier nicht abgedeckt: Steuerberatung")
    if o["miete_prozent_ortsueblich"] < 66: sys.exit(f"{n}: verbilligt vermietete Ferienwohnung ist hier nicht abgedeckt: gesondert prüfen")

def quote(f):
    """Anteil der Vermietung an gemeinsamen Kosten, BMF 08.10.2004 Rz. 22, 23, 40."""
    t, v, s = f["tage"], f["vermietungstage"], f["selbstnutzungstage"]
    if not privat(f): return 1.0
    if s == "unklar" or (f["selbstnutzung_vorbehalten"] == "jederzeit" and v+s == 0): return (v+(t-v)/2)/t
    if f["selbstnutzung_vorbehalten"] == "begrenzt": return (t-max(s, f["vorbehaltene_tage"]))/t
    return v/(v+s)

def anteilig(o):
    """Kürzt gemeinsame Kosten auf den Vermietungsanteil; `nur_vermietung` und Fahrten bleiben ungekürzt."""
    f = o.get("ferienwohnung")
    if not f: return o
    q = quote(f)
    wk = {k: x*q for k,x in o["werbungskosten"].items()}
    for k,x in f["nur_vermietung"].items(): wk[k] = wk.get(k,0)+x
    return dict(o, werbungskosten=wk, gebaeude=dict(o["gebaeude"], ak_gebaeude=o["gebaeude"]["ak_gebaeude"]*q),
        erhaltung=[dict(e, betrag=e["betrag"]*q, gesamt=e["betrag"], anteilig=q < 1) for e in o["erhaltung"]],
        erhaltung_vorjahre={k: x*q for k,x in o["erhaltung_vorjahre"].items()})

def zeilen(objekte):
    """Anlage V-FeWo 2025: vier Blöcke je Formular, Zeilen je Block um 10 versetzt. 1 = Ja, 2 = Nein."""
    ja = lambda b: 1 if b else 2
    aus = []
    for nr, o in enumerate(objekte, 1):
        f = o["ferienwohnung"]
        if not f: continue
        i = len(aus); p = privat(f); s = f["selbstnutzungstage"]
        z = {4: nr, 8: ja(p), 9: dict(selbstnutzung=s, vermietung=f["vermietungstage"],
             leerstand="unklar" if s == "unklar" else f["tage"]-f["vermietungstage"]-s)}
        if not p: z.update({10: f["ortsuebliche_tage"], 11: ja(f["vermittler_ohne_eigennutzung"]),
                            12: ja(f["nahe_eigener_wohnung"]), 13: ja(f["weitere_selbst_genutzte_im_ort"])})
        aus.append(dict(objekt=o["name"], formular=i//4+1, zeilen={str(k+10*(i%4)): x for k,x in z.items()},
            anlage_v_zeile_10=dict(ferienwohnung=ja(f["art"]=="ferienwohnung"), kurzfristig=ja(f["art"]=="kurzfristig")),
            abzug_prozent=round(quote(f)*100, 2)))
    return aus

import copy, datetime, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]/"scripts"))
from vermieter import *
assert rechne(copy.deepcopy(BEISPIEL))["status"].startswith("OFFEN")
BEISPIEL["rechtsstand"]={"geprueft_am":datetime.date.today().isoformat(),"quellen":["https://"+h+"/" for h in PFLICHT]}
r = rechne(copy.deepcopy(BEISPIEL)); z = r["anlage_v"]["Wohnung 1"]
assert z["15"]==9600 and z["32"]==12000 and z["35"]==4000 and z["57"]==25000 and z["60"]==5000
assert z["83"]==round(4000+3000+2400+100+60+5000,2) and z["85"]==round(12000-z["83"],2)
d = copy.deepcopy(BEISPIEL); d["objekte"][0]["miete_prozent_ortsueblich"]=40
assert rechne(d)["anlage_v"]["Wohnung 1"]["87"]==60
d = copy.deepcopy(BEISPIEL); d["objekte"][0]["einnahmen"]["kaltmiete"]=None
assert rechne(d)["status"].startswith("OFFEN")
d = copy.deepcopy(BEISPIEL); d["objekte"][0]["erhaltung"]=[]; d["objekte"][0]["erhaltung_vorjahre"]={"2023":1000}
r = rechne(d); assert r["anlage_v"]["Wohnung 1"]["69"]==1000
assert r["standard_je_objekt"][0]["ueberschuss"]==r["anlage_v"]["Wohnung 1"]["85"]

import json, subprocess, tempfile

def eingabe():
    return copy.deepcopy(BEISPIEL)

def test_fehlende_fahrt_km_wird_nachgefragt():
    d = eingabe(); del d["objekte"][0]["fahrt_km"]
    r = rechne(d)
    assert "Wohnung 1: fahrt_km" in r.get("fehlt", []), "fehlendes fahrt_km nicht gemeldet"

def test_null_fahrt_km_ist_eine_gueltige_angabe():
    d = eingabe(); d["objekte"][0]["fahrt_km"] = 0
    assert "82" not in rechne(d)["anlage_v"]["Wohnung 1"]

def fehlt(aendern):
    d = eingabe(); aendern(d, d["objekte"][0])
    return rechne(d).get("fehlt", [])

def test_fehlende_kirchensteuer_wird_nachgefragt():
    assert fehlt(lambda d,o: d.pop("kirchensteuer")) == ["kirchensteuer"]

def test_fehlende_afa_monate_werden_nachgefragt():
    assert fehlt(lambda d,o: o["gebaeude"].pop("monate", None)) == ["Wohnung 1: gebaeude.monate"]

def test_leeres_gebaeude_wird_nachgefragt():
    assert "Wohnung 1: gebaeude.ak_gebaeude" in fehlt(lambda d,o: o.update(gebaeude={}))

def test_fehlende_raten_aus_vorjahren_werden_nachgefragt():
    assert fehlt(lambda d,o: o.pop("erhaltung_vorjahre", None)) == ["Wohnung 1: erhaltung_vorjahre"]

def test_fehlende_angabe_zur_dreijahresfrist_wird_nachgefragt():
    assert fehlt(lambda d,o: o["erhaltung"][0].pop("in_3_jahren_nach_kauf", None)) == ["Wohnung 1: erhaltung[1].in_3_jahren_nach_kauf"]

def test_innerhalb_der_dreijahresfrist_werden_netto_und_fruehere_kosten_nachgefragt():
    assert fehlt(lambda d,o: o["erhaltung"][0].update(in_3_jahren_nach_kauf=True)) == [
        "Wohnung 1: erhaltung[1].betrag_netto", "Wohnung 1: gebaeude.fruehere_instandsetzung_netto"]

def test_fehlende_prognose_wird_nur_zwischen_50_und_66_prozent_nachgefragt():
    for prozent, erwartet in ((49, []), (50, ["Wohnung 1: prognose_positiv"]), (65, ["Wohnung 1: prognose_positiv"]), (66, [])):
        assert fehlt(lambda d,o: o.update(miete_prozent_ortsueblich=prozent)) == erwartet, prozent

def test_afa_ab_dem_zweiten_jahr_fuer_zwoelf_monate():
    d = eingabe(); d["objekte"][0]["erhaltung"] = []
    voll = rechne(copy.deepcopy(d))["standard_steuer_5_jahre"]
    d["objekte"][0]["gebaeude"]["monate"] = 3
    kaufjahr = rechne(d)["standard_steuer_5_jahre"]
    assert kaufjahr[0] > voll[0] and kaufjahr[1:] == voll[1:], (kaufjahr, voll)

def test_umlagen_angehoerige_in_zeile_22_und_23():
    d = eingabe(); d["objekte"][0]["einnahmen"] = {"angehoerige":6000,"angehoerige_umlagen":1200,"angehoerige_nachzahlung":-50}
    z = rechne(d)["anlage_v"]["Wohnung 1"]
    assert (z["19"], z["22"], z["23"], z["32"]) == (6000, 1200, -50, 7150)

def test_sonderabschreibungen_in_zeile_38_und_41():
    ohne = rechne(eingabe())["anlage_v"]["Wohnung 1"]
    d = eingabe(); d["objekte"][0]["werbungskosten"].update(sonder_afa_7b=700, erhoehte_afa_7h_7i=300)
    z = rechne(d)["anlage_v"]["Wohnung 1"]
    assert (z["38"], z["41"]) == (700, 300)
    assert z["83"] - ohne["83"] == 1000

def test_zeile_85_ohne_kuerzung_bei_verbilligter_vermietung():
    d = eingabe(); d["objekte"][0]["miete_prozent_ortsueblich"] = 40
    r = rechne(d); z = r["anlage_v"]["Wohnung 1"]
    assert z["87"] == 60
    assert z["85"] == round(z["32"] - z["83"], 2), "Zeile 85 muss Zeile 32 minus 83 sein"
    assert r["ergebnis_nach_kuerzung"]["Wohnung 1"] == round(z["32"] - z["83"]*0.4, 2)

def kommandozeile(kodierung, **objekt_werte):
    d = eingabe(); d["objekte"][0].update(objekt_werte, name="Müllerstraße")
    with tempfile.TemporaryDirectory() as ordner:
        datei = pathlib.Path(ordner)/"eingabe.json"
        datei.write_text(json.dumps(d, ensure_ascii=False), encoding=kodierung)
        skript = pathlib.Path(__file__).parents[1]/"scripts"/"vermieter.py"
        return subprocess.run([sys.executable, str(skript), str(datei)], capture_output=True)

def test_umlaute_bleiben_erhalten():
    aus = kommandozeile("utf-8").stdout
    assert "Müllerstraße".encode("utf-8") in aus and "§ 82b".encode("utf-8") in aus, "Umlaute in der Ausgabe beschädigt"

def test_umlaute_in_fehlermeldung():
    err = kommandozeile("utf-8", einnahmen={"unbekannt": 1}).stderr
    assert "Müllerstraße".encode("utf-8") in err, "Umlaute in der Fehlermeldung beschädigt"

def test_eingabe_mit_bom_wird_gelesen():
    lauf_ = kommandozeile("utf-8-sig")
    assert lauf_.returncode == 0, "Datei mit BOM nicht lesbar"

fehler = 0
for name, f in list(globals().items()):
    if name.startswith("test_"):
        try: f()
        except (Exception, SystemExit) as e: fehler += 1; print("FEHLER", name, "-", type(e).__name__, ascii(str(e)))
if fehler: sys.exit(f"{fehler} Test(s) fehlgeschlagen")
print("OK")

import copy, datetime, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]/"scripts"))
import vermieter as v

def eingabe(**fewo):
    d = copy.deepcopy(v.BEISPIEL)
    d["rechtsstand"] = {"geprueft_am": datetime.date.today().isoformat(), "quellen": ["https://"+h+"/" for h in v.PFLICHT]}
    o = d["objekte"][0]; o["name"] = "Fewo"
    o["ferienwohnung"] = dict({"art": "ferienwohnung", "tage": 365, "vermietungstage": 120, "selbstnutzungstage": 0,
        "selbstnutzung_vorbehalten": "nein", "hotelaehnlich": False, "kleinunternehmer": True, "nur_vermietung": {},
        "ortsuebliche_tage": 130, "vergleichsjahre": [], "vermittler_ohne_eigennutzung": False,
        "nahe_eigener_wohnung": False, "weitere_selbst_genutzte_im_ort": False}, **fewo)
    return d

def selbst(**mehr):
    return eingabe(**dict(dict(selbstnutzungstage=30, selbstnutzung_vorbehalten="jederzeit", prognose_positiv=True), **mehr))

def fehlt(d): return v.rechne(d).get("fehlt", [])

def abbruch(d, wort):
    try: r = v.rechne(d)
    except SystemExit as e: assert wort in str(e), str(e); return
    assert False, f"kein Abbruch: {r.get('status')}"

def test_angabe_ferienwohnung_wird_nachgefragt():
    d = eingabe(); del d["objekte"][0]["ferienwohnung"]
    assert fehlt(d) == ["Fewo: ferienwohnung"]

def test_dauervermietung_ohne_v_fewo():
    d = eingabe(); d["objekte"][0]["ferienwohnung"] = False
    assert v.rechne(d)["anlage_v_fewo"] == []

def test_fehlende_felder_werden_nachgefragt():
    for k in ("art","tage","vermietungstage","selbstnutzungstage","selbstnutzung_vorbehalten","hotelaehnlich","kleinunternehmer",
              "nur_vermietung","ortsuebliche_tage","vergleichsjahre","vermittler_ohne_eigennutzung","nahe_eigener_wohnung","weitere_selbst_genutzte_im_ort"):
        assert f"Fewo: ferienwohnung.{k}" in fehlt(eingabe(**{k: None})), k

def test_nur_vermietet_voller_abzug_und_zeilen():
    r = v.rechne(eingabe()); f = r["anlage_v_fewo"][0]
    assert r["anlage_v"]["Fewo"]["48"] == 3000 and r["anlage_v"]["Fewo"]["35"] == 4000
    assert f["zeilen"] == {"4":1,"8":2,"9":{"selbstnutzung":0,"vermietung":120,"leerstand":245},"10":130,"11":2,"12":2,"13":2}, f
    assert f["anlage_v_zeile_10"] == {"ferienwohnung":1,"kurzfristig":2} and f["abzug_prozent"] == 100

def test_selbstnutzung_jederzeit_nach_verhaeltnis():
    r = v.rechne(selbst()); z = r["anlage_v"]["Fewo"]   # 120/(120+30) = 80 %
    assert (z["35"], z["48"], z["75"], z["60"], z["57"]) == (3200, 2400, 1920, 4000, 25000), z
    assert z["82"] == 60 and z["15"] == 9600
    f = r["anlage_v_fewo"][0]
    assert f["abzug_prozent"] == 80 and f["zeilen"]["8"] == 1 and not {"10","11","12","13"} & set(f["zeilen"])

def test_selbstnutzung_begrenzt_nur_vorbehaltene_zeit():
    f = v.rechne(selbst(selbstnutzung_vorbehalten="begrenzt", vorbehaltene_tage=73))["anlage_v_fewo"][0]
    assert f["abzug_prozent"] == 80   # (365-73)/365
    assert fehlt(selbst(selbstnutzung_vorbehalten="begrenzt")) == ["Fewo: ferienwohnung.vorbehaltene_tage"]

def test_selbstnutzung_unklar_leerstand_haelftig():
    f = v.rechne(selbst(selbstnutzungstage="unklar", vermietungstage=165))["anlage_v_fewo"][0]
    assert f["abzug_prozent"] == round((165+100)/365*100, 2)

def test_kosten_nur_fuer_vermietung_ungekuerzt():
    z = v.rechne(selbst(nur_vermietung={"nicht_umgelegt": 500}))["anlage_v"]["Fewo"]
    assert z["78"] == 80 + 500

def test_sofortabzug_anteilig_in_zeile_56():
    d = selbst(); o = d["objekte"][0]; o["erhaltung"] = [{"betrag": 1000, "in_3_jahren_nach_kauf": False}]
    d["zve_ohne_vermietung"] = 0
    z = v.anlage_v(v.anteilig(o), [1])
    assert z["56"] == 800 and "55" not in z

def test_15_prozent_grenze_mit_vollen_betraegen():
    d = selbst(); o = d["objekte"][0]
    o["gebaeude"].update(ak_gebaeude=100000, fruehere_instandsetzung_netto=0)
    o["erhaltung"] = [{"betrag": 19040, "betrag_netto": 16000, "in_3_jahren_nach_kauf": True}]
    abbruch(d, "15-%-Grenze")

def test_prognose_bei_selbstnutzung_nachgefragt():
    assert fehlt(selbst(prognose_positiv=None)) == ["Fewo: ferienwohnung.prognose_positiv"]

def test_grenze_25_prozent():
    for tage, noetig in ((76, False), (75, True)):
        assert bool(fehlt(eingabe(vermietungstage=tage, ortsuebliche_tage=100))) == noetig, tage

def test_durchschnitt_mehrerer_jahre():
    gut = [{"jahr":2023,"vermietungstage":110,"ortsuebliche_tage":100},{"jahr":2024,"vermietungstage":100,"ortsuebliche_tage":100}]
    assert fehlt(eingabe(vermietungstage=50, ortsuebliche_tage=100, vergleichsjahre=gut)) == []
    luecke = [dict(gut[0], jahr=2022), gut[1]]
    assert any("vergleichsjahre" in x for x in fehlt(eingabe(vergleichsjahre=luecke)))

def test_ortsuebliche_tage_nicht_feststellbar_braucht_prognose():
    assert fehlt(eingabe(ortsuebliche_tage="nicht feststellbar")) == ["Fewo: ferienwohnung.prognose_positiv"]

def test_negative_prognose_wird_nicht_gerechnet():
    r = v.rechne(selbst(prognose_positiv=False))
    assert "anlage_v" not in r and "Liebhaberei" in r["status"]

def test_widersprueche_und_grenzen_des_skripts():
    abbruch(eingabe(selbstnutzungstage=5), "Selbstnutzung")
    abbruch(eingabe(vermietungstage=400), "Tage")
    abbruch(eingabe(hotelaehnlich=True), "gewerblich")
    abbruch(eingabe(kleinunternehmer=False), "Umsatzsteuer")
    abbruch(eingabe(art="hotel"), "art")
    d = eingabe(); d["objekte"][0]["miete_prozent_ortsueblich"] = 40
    abbruch(d, "verbilligt")

def test_zweites_objekt_im_naechsten_block():
    d = eingabe(); zwei = copy.deepcopy(d["objekte"][0]); zwei["name"] = "Fewo 2"
    d["objekte"][0]["ferienwohnung"] = False; d["objekte"] += [zwei, dict(copy.deepcopy(zwei), name="Fewo 3")]
    a, b = v.rechne(d)["anlage_v_fewo"]
    assert a["zeilen"]["4"] == 2 and b["zeilen"]["14"] == 3 and b["zeilen"]["19"]["vermietung"] == 120

fehler = 0
for name, f in list(globals().items()):
    if name.startswith("test_"):
        try: f()
        except (Exception, SystemExit) as e: fehler += 1; print("FEHLER", name, "-", type(e).__name__, ascii(str(e))[:160])
if fehler: sys.exit(f"{fehler} Test(s) fehlgeschlagen")
print("OK")

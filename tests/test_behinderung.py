import copy, json, pathlib, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]/"scripts"))
try: from behinderung import BEISPIEL, rechne
except ImportError as e: sys.exit(f"FEHLER: {e}")

def ergebnis(kind=None, **werte):
    d = copy.deepcopy(BEISPIEL); d.update(werte); d["kinder"][0].update(kind or {})
    return rechne(d)

def test_gdb_100_ohne_merkzeichen():
    k = ergebnis(dict(gdb=100, merkzeichen=[], pflegegrad=0, pflege=False))["kinder"][0]
    assert (k["behinderten_pauschbetrag"], k["fahrtkostenpauschale"]) == (2840, 900)
    z = k["anlage_kind"]
    assert z["59"]["grad"] == 100 and "61" not in z and z["64"] == 1 and "65" not in z

def test_merkzeichen_h_ersetzt_die_staffel():
    k = ergebnis(dict(gdb=100, merkzeichen=["H", "G"], pflegegrad=0))["kinder"][0]
    assert (k["behinderten_pauschbetrag"], k["fahrtkostenpauschale"]) == (7400, 4500)
    z = k["anlage_kind"]
    assert (z["60"], z["61"], z["65"]) == (1, 1, 1) and "64" not in z

def test_pflegegrad_4_steht_h_gleich():
    k = ergebnis(dict(gdb=50, merkzeichen=[], pflegegrad=4))["kinder"][0]
    assert (k["behinderten_pauschbetrag"], k["fahrtkostenpauschale"], k["pflege_pauschbetrag"]) == (7400, 4500, 1800)

def test_ag_erhoeht_nur_die_fahrtkosten():
    k = ergebnis(dict(gdb=80, merkzeichen=["aG"], pflegegrad=0, pflege=False))["kinder"][0]
    assert (k["behinderten_pauschbetrag"], k["fahrtkostenpauschale"]) == (2120, 4500)

def test_gdb_70_braucht_g_fuer_fahrtkosten():
    for mz, erwartet in (([], 0), (["G"], 900)):
        assert ergebnis(dict(gdb=70, merkzeichen=mz, pflegegrad=0, pflege=False))["kinder"][0]["fahrtkostenpauschale"] == erwartet

def test_pflegepauschbetrag_nach_grad():
    for grad, erwartet in ((0, 0), (1, 0), (2, 600), (3, 1100), (5, 1800)):
        assert ergebnis(dict(merkzeichen=[], pflegegrad=grad))["kinder"][0]["pflege_pauschbetrag"] == erwartet, grad

def test_pflege_wird_mit_weiteren_personen_geteilt():
    k = ergebnis(dict(merkzeichen=["H"], pflege={"durch": 3, "weitere_personen": 1}))["kinder"][0]
    assert k["pflege_pauschbetrag"] == 1200
    z = k["anlage_aussergewoehnliche_belastungen"]
    assert (z["16"], z["17"], z["18"]) == (1, 3, 1)

def test_zumutbare_belastung_wird_stufenweise_berechnet():
    # 1 % von 51.130 + 2 % von 28.870 = 1.088,70
    r = ergebnis(gesamtbetrag_der_einkuenfte=80000, anzahl_kinder=3)
    assert r["zumutbare_belastung"] == 1088
    assert r["abziehbar_nach_33"] == 4500 - 1088

def test_kosten_nach_erstattung_zaehlen_mit():
    r = ergebnis(gesamtbetrag_der_einkuenfte=80000, anzahl_kinder=3,
                 kosten={"krankheit": {"betrag": 1000, "erstattung": 400}})
    assert r["abziehbar_nach_33"] == 4500 + 600 - 1088
    assert r["kosten_zeilen"] == {"24": 1000, "25": 400}

def test_getrennte_eltern_brauchen_anteil():
    assert ergebnis(zusammenveranlagung=False)["fehlt"] == ["Kind 1: anteil"]
    k = ergebnis(dict(anteil=0.5), zusammenveranlagung=False)["kinder"][0]
    assert (k["behinderten_pauschbetrag"], k["fahrtkostenpauschale"]) == (3700, 2250)

def test_fehlende_angaben_werden_nachgefragt():
    for feld in ("gdb", "merkzeichen", "pflegegrad", "pflege", "nachweis_gueltig", "volljaehrig"):
        assert ergebnis({feld: None}).get("fehlt") == [f"Kind 1: {feld}"], feld
    for feld in ("gesamtbetrag_der_einkuenfte", "anzahl_kinder", "kosten"):
        assert ergebnis(**{feld: None}).get("fehlt") == [feld], feld

def test_unterbringung_ausserhalb_wird_erfragt():
    assert ergebnis(dict(wohngruppe=None)).get("fehlt") == ["Kind 1: wohngruppe"]
    assert ergebnis(dict(wohngruppe=True)).get("fehlt") == ["Kind 1: pflege.tage_zu_hause"]

def test_wohngruppe_pflege_zu_hause_ab_zehn_prozent_der_tage():
    for tage, erwartet in ((36, 0), (37, 1800)):
        k = ergebnis(dict(wohngruppe=True, pflege={"durch": 2, "weitere_personen": 0, "tage_zu_hause": tage}))["kinder"][0]
        assert k["pflege_pauschbetrag"] == erwartet, tage
        assert (k["behinderten_pauschbetrag"], k["fahrtkostenpauschale"]) == (7400, 4500)
        assert any("Pflegetage" in h for h in k["hinweise"])

def test_ohne_gueltigen_nachweis_kein_ergebnis():
    assert "nachweis" in ergebnis(dict(nachweis_gueltig=False))["fehlt"][0]

def test_volljaehriges_kind_weist_auf_zeile_21_hin():
    assert any("Zeile 21" in h for h in ergebnis(dict(volljaehrig=True))["kinder"][0]["hinweise"])

def test_unbekanntes_merkzeichen_wird_abgelehnt():
    try: ergebnis(dict(merkzeichen=["X"]))
    except SystemExit: return
    raise AssertionError("Merkzeichen X angenommen")

def test_anderes_jahr_ohne_zeilen():
    assert "anlage_kind" not in ergebnis(jahr=2026)["kinder"][0]

def test_kommandozeile_mit_umlauten():
    d = copy.deepcopy(BEISPIEL); d["kinder"][0]["name"] = "Jörg"
    with tempfile.TemporaryDirectory() as o:
        p = pathlib.Path(o)/"e.json"; p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8-sig")
        s = pathlib.Path(__file__).parents[1]/"scripts"/"behinderung.py"
        r = subprocess.run([sys.executable, str(s), str(p)], capture_output=True)
    assert r.returncode == 0 and "Jörg".encode("utf-8") in r.stdout

fehler = 0
for name, f in list(globals().items()):
    if name.startswith("test_"):
        try: f()
        except (Exception, SystemExit) as e: fehler += 1; print("FEHLER", name, "-", type(e).__name__, ascii(str(e)))
if fehler: sys.exit(f"{fehler} Test(s) fehlgeschlagen")
print("OK")

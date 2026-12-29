import base64, http.server, json, pathlib, sys, tempfile, threading
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]/"scripts"))
import lokal

def scheitert(f, *a, **k):
    try: f(*a, **k)
    except lokal.Fehler as e: return str(e)
    raise AssertionError("Fehler erwartet")

def sitzung(ordner=None, antworten=()):
    a = iter(antworten)
    return lokal.Sitzung(ordner, frage=lambda _: next(a), zeige=lambda *_: None)

def test_nur_eigener_rechner():
    for u in ("http://localhost:1234", "http://127.0.0.1:11434"): lokal.pruefe_server(u)
    for u in ("https://ollama.com", "http://localhost.example.com:1234", "http://192.168.0.5:1234", "http://localhost@example.com"):
        scheitert(lokal.pruefe_server, u)

def test_cloud_modelle_abgelehnt():
    for m in ("gemma4:cloud", "gemma4:31b-cloud"): scheitert(lokal.pruefe_modell, m)
    lokal.pruefe_modell("qwen3.5:9b")

def test_nur_freigegebene_seiten():
    lokal.pruefe_seite("https://www.gesetze-im-internet.de/estg/__21.html")
    for u in ("http://www.gesetze-im-internet.de/", "https://example.com/", "https://www.gesetze-im-internet.de.example.com/",
              "https://www.gesetze-im-internet.de/?q=Name", "https://www.gesetze-im-internet.de:444/", "https://x@www.gesetze-im-internet.de/"):
        scheitert(lokal.pruefe_seite, u)

def test_kein_zugriff_ausserhalb_der_ordner():
    with tempfile.TemporaryDirectory() as t:
        o = pathlib.Path(t)/"belege"; o.mkdir()
        (pathlib.Path(t)/"geheim.txt").write_text("x"); (o/"miete.csv").write_text("Miete;9600", encoding="utf-8")
        s = sitzung(o)
        assert "9600" in s.beleg_lesen("miete.csv")
        scheitert(s.beleg_lesen, "../geheim.txt")
        scheitert(s.referenz_lesen, "../SKILL.md")

def test_bild_wird_angehaengt():
    with tempfile.TemporaryDirectory() as t:
        (pathlib.Path(t)/"a.png").write_bytes(b"bild")
        s = sitzung(pathlib.Path(t)); s.beleg_lesen("a.png")
        assert s.bilder == [("image/png", base64.b64encode(b"bild").decode())]

def test_systemtext_behauptet_keine_gesetzespruefung():
    t = lokal.systemtext([])
    assert "berichten, was geprüft wurde" not in t and "an amtlichen Quellen prüfen" not in t and "## Grenzen" in t

class Formular:
    """Modell-Attrappe, die das Formular fertig ausgefüllt zurückgibt."""
    art = "lmstudio"
    def __init__(self, d): self.d = d
    def ausfuellen(self, verlauf, schema, bisher=None): self.bisher = bisher; return json.loads(json.dumps(self.d))

def rechnen(antworten, d=None):
    s, v, aus = sitzung(antworten=antworten), [{"role": "user", "content": "x"}], []
    s.zeige = lambda *t: aus.append(" ".join(map(str, t)))
    return s, v, lokal.rechnen(Formular(d or lokal.rechner().BEISPIEL), s, v), "\n".join(aus)

def test_rechnen_nur_mit_bestaetigten_werten():
    s, v, r, _ = rechnen(["nein"])
    assert not s.gerechnet and len(v) == 1 and "falsch" in r

def test_rechnen_mit_bestaetigung():
    s, v, r, _ = rechnen(["ja", "ja"])
    assert s.gerechnet and "Ergebnis des Rechners" in r and "Ergebnis" in v[-1]["content"]

def test_fehlende_angaben_ergeben_kein_ergebnis():
    s, v, r, _ = rechnen(["ja", "ja"], dict(lokal.rechner().BEISPIEL, jahr=None))
    assert not s.gerechnet and "jahr" in r and "Ergebnis des Rechners" not in r

def test_rechtsstand_bestaetigt_nur_der_nutzer():
    m = lokal.rechner()
    if not hasattr(m, "PFLICHT"): return
    d = dict(m.BEISPIEL, rechtsstand={"geprueft_am": "2099-01-01", "quellen": []})
    s, v, r, _ = rechnen(["ja", "nein"], d)
    assert not s.gerechnet and "amtlichen Seiten" in r

def test_nicht_genannte_zahlen_werden_markiert():
    _, _, _, aus = rechnen(["nein"])
    assert "NICHT GENANNT" in aus

def test_zahlwoerter_gelten_als_genannt():
    assert "NICHT GENANNT" not in lokal.lesbar({"a": 2, "b": 0, "c": 60000}, bekannt=lokal.zahlen("zwei Kinder, 60.000 Euro"))

def test_schema_passt_zum_rechner():
    b, f = lokal.rechner().BEISPIEL, lokal.formular()
    assert set(f["properties"]) == set(f["required"]) == set(b)

def test_modell_hat_kein_rechenwerkzeug():
    assert "berechnen" not in json.dumps(lokal.werkzeuge(["a.png"]))

def test_betraege_aus_regeln_sind_kein_ergebnis():
    """Aus einem echten Test: Das Modell nennt Regelbeträge und behauptet, es habe gerechnet."""
    v = [{"role": "system", "content": "Pauschbetrag 7.400 €"}, {"role": "user", "content": "Was bekomme ich?"}]
    a = lokal.antwort(Attrappe("Du bekommst 7.400 €.", "Du bekommst 7.400 €."), sitzung(), v)
    assert "7.400" not in a and "rechnen" in a

def test_alle_felder_haben_klare_namen():
    def felder(x):
        for k, v in x.get("properties", {}).items():
            yield k; yield from felder(v)
        for v in [x.get("items", {})]+x.get("anyOf", []):
            if v: yield from felder(v)
    assert not [k for k in felder(lokal.formular()) if k not in lokal.NAMEN]
    assert "Miete" in lokal.lesbar({"kaltmiete": 1}) if lokal.rechner_name() == "vermieter" else "Pflegegrad" in lokal.lesbar({"pflegegrad": 1})

def test_nicht_verwendete_zahlen_werden_genannt():
    assert lokal.uebrig({"a": 9600, "b": [{"c": 90}]}, {9600.0, 90.0, 4100.0, 2.0}) == [4100.0]

def test_leere_posten_werden_gezeigt_statt_still_null():
    d, leer = lokal.aufraeumen({"einnahmen": {"kaltmiete": 5, "garagen": None}, "fahrt_km": None})
    assert d == {"einnahmen": {"kaltmiete": 5}, "fahrt_km": None} and leer == ["garagen"]

def test_leere_freiwillige_felder_stoeren_den_rechner_nicht():
    d, _ = lokal.aufraeumen({"gebaeude": {"baujahr": None, "afa_satz": None, "fruehere_instandsetzung_netto": None}, "pflege": {"tage_zu_hause": None, "durch": None}})
    assert d == {"gebaeude": {"baujahr": None}, "pflege": {"durch": None}}

def test_unplausible_werte_werden_offen():
    """Aus einem echten Test: aus 90 Prozent wurden 0.9."""
    d, h = lokal.plausibel({"objekte": [{"miete_prozent_ortsueblich": 0.9, "gebaeude": {"baujahr": 1975, "monate": 13}}], "kirchensteuer": 9, "gdb": 100})
    assert d == {"objekte": [{"miete_prozent_ortsueblich": None, "gebaeude": {"baujahr": 1975, "monate": None}}], "kirchensteuer": None, "gdb": 100} and len(h) == 3

def test_nicht_genannte_kostenart_wird_nicht_abgefragt():
    n = {"betrag": None, "erstattung": None}
    d, leer = lokal.aufraeumen({"kosten": {"krankheit": {"betrag": 9, "erstattung": None}, "sonstige": n}})
    assert d == {"kosten": {"krankheit": {"betrag": 9, "erstattung": None}}} and leer == ["sonstige"]

def test_umlaute_alter_seiten():
    assert lokal.entschluesseln("Pauschbeträge".encode("latin-1"), None) == lokal.entschluesseln("Pauschbeträge".encode(), None) == "Pauschbeträge"

def test_aenderungen_werden_einzeln_gezeigt():
    a = {"jahr": 2025, "objekte": [{"name": "W", "einnahmen": {"umlagen": 2400}}]}
    n = {"jahr": 2025, "objekte": [{"name": "W", "einnahmen": {"umlagen": None}, "fahrt_km": 5}]}
    t = "\n".join(lokal.aenderungen(a, n))
    assert "2400 -> OFFEN" in t and "OFFEN -> 5" in t and "2025" not in t

def test_zweites_rechnen_baut_auf_dem_ersten_auf():
    s, v = sitzung(antworten=["nein", "nein"]), [{"role": "user", "content": "x"}]
    f = Formular(lokal.rechner().BEISPIEL)
    lokal.rechnen(f, s, v); assert f.bisher is None
    lokal.rechnen(f, s, v); assert f.bisher["jahr"] == 2025

def test_auffaellige_nebenkosten():
    o = {"name": "W", "einnahmen": {"umlagen": 2400}, "werbungskosten": {}}
    assert lokal.auffaellig({"objekte": [{"einnahmen": {}, "werbungskosten": {"umgelegt": 5}}]})
    assert lokal.auffaellig({"objekte": [o]}) and not lokal.auffaellig({"objekte": [dict(o, werbungskosten={"umgelegt": 2400})]})

def test_denktext_wird_entfernt():
    assert lokal.saubern("<think>geheim</think>\nHallo") == "Hallo"

class Falsch(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _aus(self, d):
        b = json.dumps(d).encode(); self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        self._aus({"data": [{"id": "text-embedding-x"}, {"id": "gemma"}]} if self.path == "/v1/models" else {"models": [{"name": "qwen"}]})
    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); self.server.rein.append((self.path, d))
        ollama = self.path == "/api/chat"
        if d["messages"][-1]["role"] == "tool": m = {"role": "assistant", "content": "fertig"}
        else:
            args = {"name": self.server.ref}
            m = {"role": "assistant", "content": "", "tool_calls": [{"id": "1", "type": "function", "function": {"name": "referenz_lesen", "arguments": args if ollama else json.dumps(args)}}]}
        self._aus({"message": m} if ollama else {"choices": [{"message": m}]})

def test_gespraech_mit_beiden_servern():
    for art, pfad, modell in (("lmstudio", "/v1/chat/completions", "gemma"), ("ollama", "/api/chat", "qwen")):
        s = http.server.HTTPServer(("127.0.0.1", 0), Falsch); s.rein = []; s.ref = lokal.referenzen()[0]
        threading.Thread(target=s.serve_forever, daemon=True).start()
        k = lokal.Server(art, f"http://127.0.0.1:{s.server_port}", kontext=20000)
        assert k.modelle() == [modell]
        k.modell = modell; verlauf = [{"role": "user", "content": "Hallo"}]
        assert lokal.antwort(k, sitzung(), verlauf) == "fertig"
        assert s.rein[0][0] == pfad and len(verlauf) == 4
        d = s.rein[0][1]
        assert (d["think"] is False and d["options"]["num_predict"]) if art == "ollama" else (d["reasoning_effort"] == "none" and d["max_tokens"])
        if art == "ollama": assert s.rein[0][1]["options"]["num_ctx"] == 20000
        s.shutdown()

def test_modell_ohne_denkschalter_wird_erneut_gefragt():
    k = lokal.Server("lmstudio"); k.modell = "x"; rufe = []
    def ruf(pfad, daten=None, zeit=0):
        rufe.append(daten)
        if "reasoning_effort" in daten: raise lokal.Fehler("lmstudio meldet 400: reasoning_effort unbekannt")
        return {"choices": [{"message": {"content": "gut"}}]}
    k._ruf = ruf
    assert k.frage([], [])["content"] == "gut" and len(rufe) == 2
    k.frage([], []); assert len(rufe) == 3

class Attrappe:
    art = "lmstudio"
    def __init__(self, *texte): self.texte, self.gesehen = list(texte), []
    def frage(self, verlauf, tools): self.gesehen.append([dict(m) for m in verlauf]); return {"content": self.texte.pop(0)}

def test_erfundene_betraege_werden_zurueckgewiesen():
    v = [{"role": "user", "content": "Miete 9600 Euro"}]
    k = Attrappe("Du bekommst 1.105,37 €.", "Deine Miete ist 9.600 €.")
    a = lokal.antwort(k, sitzung(), v)
    assert "9.600" in a and "1.105,37" in k.gesehen[1][-1]["content"]
    assert not any("1.105,37" in m["content"] for m in v), "erfundener Betrag bleibt im Verlauf"

def test_hartnaeckig_erfundene_betraege_werden_nicht_gezeigt():
    k = Attrappe("Es sind 1.105,37 €.", "Es sind 1.105,37 €.")
    a = lokal.antwort(k, sitzung(), [{"role": "user", "content": "Hallo"}])
    assert "nicht gezeigt" in a and "1.105,37" not in a

def test_betraege_erkennen():
    assert lokal.betraege("7.400 € und 1.105,50 Euro, EUR 300, Zeile 61, § 33 und 2025") == {7400.0, 1105.5, 300.0}
    assert {7400.0, 9600.5, 12000.0} <= lokal.zahlen("7.400 / 9600.5 / 12000,00")

def test_werte_werden_lesbar_gezeigt():
    t = lokal.lesbar({"wohngruppe": True, "pflege": {"durch": 3}, "kosten": {}, "miete": None})
    assert "wohngruppe" in t.lower() and ": ja" in t and "beide" in t and ": keine" in t and "miete: OFFEN" in t

if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8")
    for n, f in list(globals().items()):
        if n.startswith("test_"): f()
    print("ok")

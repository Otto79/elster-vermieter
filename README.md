# elster-vermieter

Ein Skill für [Claude Code](https://claude.com/claude-code), der privaten Vermietern in Deutschland hilft, die **Anlage V** für die Einkommensteuererklärung vorzubereiten. Er liest Belege aus, fragt nach fehlenden Angaben, rechnet und nennt die Zeilen im Formular. **Absenden macht immer der Mensch.**

> **Keine Steuerberatung, keine Gewähr.** Kein Angebot der Finanzverwaltung und nicht mit ELSTER verbunden. Ergebnisse vor der Abgabe selbst oder durch eine Steuerberatung prüfen.

## Was er kann
- Anlage V 2025 je Objekt mit Zeilennummern
- Gebäude-AfA, 15-%-Grenze, verbilligte Vermietung, Raten aus Vorjahren
- Vergleich: Reparaturen sofort absetzen oder nach § 82b EStDV auf 2 bis 5 Jahre verteilen
- Ferienwohnung und kurzfristige Vermietung: Anlage V-FeWo 2025, Aufteilung bei Selbstnutzung, 25-%-Prüfung der Vermietungstage
- Fehlende Angaben meldet er als OFFEN, statt 0 anzunehmen

## Was er nicht kann
- Andere Jahre: Zeilen gelten nur für 2025. Hinterlegte Tarife: 2025 und 2026
- V-Sonstige, Gesellschaften, gewerbliche oder umsatzsteuerpflichtige Vermietung, Kinderfreibeträge, Verlustrücktrag
- Pauschbeträge bei Behinderung: dafür gibt es [elster-behinderung](https://github.com/Otto79/elster-behinderung)
- Das Eintragen im Browser ist nicht in Mein ELSTER erprobt
- Die Jahre 2 bis 5 im Vergleich sind eine Schätzung

## Installation
Benötigt Claude Code und Python 3, keine weiteren Pakete. Es geht auch mit [LM Studio oder Ollama](#ohne-claude-lm-studio-oder-ollama-mit-gemma-oder-qwen) und mit [Antigravity oder Qwen Code](#mit-antigravity-oder-qwen-code).

1. Auf dieser Seite **Code → Download ZIP** wählen und entpacken.
2. Den Ordner in `elster-vermieter` umbenennen und hierhin legen:
   - Windows: `%USERPROFILE%\.claude\skills\elster-vermieter`
   - macOS/Linux: `~/.claude/skills/elster-vermieter`
3. Claude Code neu starten.

`SKILL.md` muss direkt in diesem Ordner liegen.

## Benutzen
Zum Beispiel schreiben: „Hilf mir bei der Anlage V 2025 für meine vermietete Wohnung.“ Claude fragt dann Schritt für Schritt nach. Belege kannst du als Kopien in einen eigenen Ordner legen und den Pfad nennen oder als Foto, Screenshot oder PDF in den Chat einfügen.

Nur rechnen, ohne Claude (unter Windows `python` statt `python3`):

```
python3 scripts/vermieter.py --beispiel > eingabe.json
python3 scripts/vermieter.py eingabe.json
```

`vermieter.py` rechnet erst, wenn unter `rechtsstand` eine aktuelle Prüfung der amtlichen Quellen eingetragen ist, siehe `references/rechtsstand.md`.

## Welche Seiten freigeben?
Claude fragt beim ersten Abruf einer Seite nach. Für diesen Skill reichen diese Adressen:

| Adresse | Wofür | Nötig? |
|---|---|---|
| `www.gesetze-im-internet.de` | Gesetzestexte | ja |
| `esth.bundesfinanzministerium.de` | Amtliches Einkommensteuer-Handbuch | ja |
| `www.bundesfinanzministerium.de` | Schreiben des Finanzministeriums | ja |
| `www.bundesfinanzhof.de` | Urteile des Bundesfinanzhofs | ja |
| `www.recht.bund.de` | Bundesgesetzblatt: neue Gesetze | empfohlen |
| `www.formulare-bfinv.de` | Amtliche Vordrucke mit Zeilennummern | empfohlen |
| `www.elster.de` | Nur wenn Claude im Browser ausfüllen soll | nur bei Bedarf |

Ohne die vier Pflichtseiten rechnet `vermieter.py` nicht. Alles andere kannst du ablehnen. Die Seiten werden nur gelesen, deine Daten gehören dort nicht hin.

`www.elster.de` am besten jedes Mal einzeln erlauben, nie dauerhaft. Manche Claude-Versionen sperren die Seite ganz; dann trägst du die Werte selbst ein. Anmelden und Absenden machst immer du.

**Damit Claude Code nicht jedes Mal fragt**, diese Regeln in `~/.claude/settings.json` ergänzen (Windows: `%USERPROFILE%\.claude\settings.json`). Steht dort schon etwas, nur die Zeilen in die vorhandene Liste `allow` übernehmen:

```json
{
  "permissions": {
    "allow": [
      "WebFetch(domain:www.gesetze-im-internet.de)",
      "WebFetch(domain:esth.bundesfinanzministerium.de)",
      "WebFetch(domain:www.bundesfinanzministerium.de)",
      "WebFetch(domain:www.bundesfinanzhof.de)",
      "WebFetch(domain:www.recht.bund.de)",
      "WebFetch(domain:www.formulare-bfinv.de)"
    ]
  }
}
```

## Ohne Claude: LM Studio oder Ollama mit Gemma oder Qwen
`scripts/lokal.py` nutzt den Skill mit einem Modell auf deinem Rechner. **Belege und Angaben bleiben dort.** Benötigt nur Python 3 und eines der beiden Programme.

| | [LM Studio](https://lmstudio.ai/) | [Ollama](https://ollama.com/) |
|---|---|---|
| Modell laden | in der App nach Gemma 4 12B oder Qwen 3.5 9B suchen | `ollama pull gemma4:12b` oder `ollama pull qwen3.5:9b` |
| Vorbereiten | Kontextlänge auf mindestens 32768 stellen, Modell laden, `lms server start` | nichts, das Programm stellt den Kontext selbst ein |
| Starten | `python3 scripts/lokal.py --server lmstudio` | `python3 scripts/lokal.py --server ollama` |

Unter Windows `python` statt `python3`. Belege: `--belege ORDNER` (PNG, JPG, TXT, CSV; PDF nur mit installiertem `pdftotext`). Bestimmtes Modell: `--modell NAME`. Beenden: `ende`.

**Größe:** Diese beiden Modelle sind etwa 7 bis 8 GB groß; am besten passt das Modell ganz in den Speicher der Grafikkarte. Größere Modelle (`gemma4:26b`, `qwen3.6:27b`) brauchen deutlich mehr. Andere Programme auf der Grafikkarte, etwa Spiele, machen es sehr langsam.

**So geht es:** Angaben in eigenen Worten schreiben, dann `rechnen` eintippen. Das Modell überträgt deine Angaben in ein Formular, du prüfst es, und das Programm rechnet. Stimmt etwas nicht: `nein`, Fehler beschreiben, wieder `rechnen`.

**Kleine Modelle ordnen Angaben falsch zu und erfinden Zahlen.** Deshalb:
- Gerechnet wird nie vom Modell und erst, wenn du jede Zeile des Formulars mit `ja` bestätigt hast. **Lies es genau, das ist die wichtigste Prüfung.**
- Das Programm markiert Zahlen, die du nicht genannt hast, sowie unmögliche Werte und zeigt Änderungen seit dem letzten Mal.
- Antworten mit Beträgen, die weder von dir noch aus einem Beleg oder dem Rechner stammen, zeigt es nicht an. Nach dem Lesen von Bildern ist diese Sperre aus. Falsche Aussagen oder Zeilennummern im Text erkennt es nicht: Es gilt nur „Ergebnis des Rechners“.
- Cloud-Modelle und fremde Server werden abgelehnt. Im Internet liest es nur die sechs amtlichen Adressen oben (ohne ELSTER).
- Änderungen im Steuerrecht prüfst du selbst; das Programm zeigt die Seiten und fragt danach.
- Ferienwohnungen kann die lokale Variante nicht.

**Stand der Erprobung (Dezember 2026):** Unter Windows mit Gemma 4 12B in LM Studio an wenigen erfundenen Fällen getestet. Umgelegte Nebenkosten ordnete das Modell dabei mehrmals zuerst falsch zu; nach der Korrektur stimmte das Ergebnis. Qwen und Ollama sind eingebaut, aber noch nicht mit echten Modellen getestet.

### Claude Code mit lokalem Modell
Wer Claude Code installiert hat, kann es stattdessen mit dem lokalen Modell verbinden. Dann gelten die Sperren oben **nicht**, und die Modelle brauchen viel mehr Kontext (Ollama empfiehlt [mindestens 64.000](https://docs.ollama.com/integrations/claude-code)). Nicht erprobt.

- Ollama: `ollama launch claude` und ein Modell **ohne** `cloud` im Namen wählen
- LM Studio: `ANTHROPIC_BASE_URL=http://localhost:1234` und `ANTHROPIC_AUTH_TOKEN=lmstudio` setzen, dann `claude --model NAME` ([Anleitung](https://lmstudio.ai/docs/integrations/claude-code))

## Mit Antigravity oder Qwen Code
[Google Antigravity](https://antigravity.google/docs/skills) und [Qwen Code](https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/) lesen laut ihren Anleitungen dasselbe Skill-Format. Noch nicht erprobt.

1. Den Ordner `elster-vermieter` hierhin legen, beide Programme finden ihn dort:
   - Windows: `%USERPROFILE%\.agents\skills\elster-vermieter`
   - macOS/Linux: `~/.agents/skills/elster-vermieter`
2. Programm neu starten und `/elster-vermieter` eintippen oder das Anliegen beschreiben.

**Seiten freigeben:** dieselben Adressen wie [oben](#welche-seiten-freigeben), aber anders geschrieben. Wer nichts einträgt, wird normalerweise vor dem Abruf gefragt.

| Programm | Schreibweise je Adresse | Wo |
|---|---|---|
| Antigravity | `read_url(www.gesetze-im-internet.de)` | [Settings > Permissions](https://antigravity.google/docs/permissions), dort nur die Adresse ohne `read_url(…)` einfügen |
| Qwen Code | `WebFetch(www.gesetze-im-internet.de)` | [`settings.json`](https://qwenlm.github.io/qwen-code-docs/en/users/configuration/settings/), Liste `permissions.allow` |

- **Datenschutz:** Was das Programm liest, geht an den Anbieter des gewählten Modells. Nur mit einem lokalen Modell bleibt es auf dem Rechner; Qwen Code kann [Ollama und LM Studio](https://qwenlm.github.io/qwen-code-docs/en/users/configuration/model-providers/) nutzen.
- **Keine Sperren:** Die Sperren aus `lokal.py` gelten hier nicht. Nur Zahlen aus der Ausgabe des Rechners übernehmen. Für kleine lokale Modelle ist `lokal.py` die sicherere Wahl.

## Datenschutz
- Was Claude liest, wird zur Verarbeitung an Anthropic übertragen. Mit `lokal.py` nicht, bei anderen Programmen an den Anbieter des gewählten Modells. Steuer-ID, IBAN und Diagnosen sind nicht nötig: vorher schwärzen.
- Belege in einem eigenen Ordner außerhalb des Skills ablegen.
- Nie echte Belege oder Steuerdaten in Issues, Forks oder Pull Requests hochladen.

## Fehler melden
Bitte mit Rechtsgrundlage und erfundenen Zahlen. Tests:

```
python3 tests/test_vermieter.py
python3 tests/test_ferienwohnung.py
python3 tests/test_lokal.py
```

## Lizenz
MIT, siehe [LICENSE](LICENSE).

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
Benötigt Claude Code und Python 3, keine weiteren Pakete.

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

## Datenschutz
- Was Claude liest, wird zur Verarbeitung an Anthropic übertragen. Steuer-ID, IBAN und Diagnosen sind nicht nötig: vorher schwärzen.
- Belege in einem eigenen Ordner außerhalb des Skills ablegen.
- Nie echte Belege oder Steuerdaten in Issues, Forks oder Pull Requests hochladen.

## Fehler melden
Bitte mit Rechtsgrundlage und erfundenen Zahlen. Tests:

```
python3 tests/test_vermieter.py
python3 tests/test_ferienwohnung.py
```

## Lizenz
MIT, siehe [LICENSE](LICENSE).

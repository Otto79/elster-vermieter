# elster-vermieter

Ein Skill für [Claude Code](https://claude.com/claude-code), der privaten Vermietern in Deutschland hilft, die **Anlage V** für die Einkommensteuererklärung vorzubereiten. Er liest Belege aus, fragt nach fehlenden Angaben, rechnet und nennt die Zeilen im Formular. **Absenden macht immer der Mensch.**

> **Keine Steuerberatung, keine Gewähr.** Kein Angebot der Finanzverwaltung und nicht mit ELSTER verbunden. Ergebnisse vor der Abgabe selbst oder durch eine Steuerberatung prüfen.

## Was er kann
- Anlage V 2025 je Objekt mit Zeilennummern
- Gebäude-AfA, 15-%-Grenze, verbilligte Vermietung, Raten aus Vorjahren
- Vergleich: Reparaturen sofort absetzen oder nach § 82b EStDV auf 2 bis 5 Jahre verteilen
- Kind mit Behinderung: Behinderten- und Pflege-Pauschbetrag, Fahrtkostenpauschale, zumutbare Belastung
- Fehlende Angaben meldet er als OFFEN, statt 0 anzunehmen

## Was er nicht kann
- Andere Jahre: Zeilen gelten nur für 2025. Hinterlegte Tarife: 2025 und 2026
- V-FeWo, V-Sonstige, Gesellschaften, Umsatzsteuer, Kinderfreibeträge, Verlustrücktrag
- Behinderung der Eltern selbst (nur Kinder)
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
Zum Beispiel schreiben: „Hilf mir bei der Anlage V 2025 für meine vermietete Wohnung.“ Claude fragt dann Schritt für Schritt nach.

Nur rechnen, ohne Claude (unter Windows `python` statt `python3`):

```
python3 scripts/vermieter.py --beispiel > eingabe.json
python3 scripts/vermieter.py eingabe.json
python3 scripts/behinderung.py --beispiel
```

`vermieter.py` rechnet erst, wenn unter `rechtsstand` eine aktuelle Prüfung der amtlichen Quellen eingetragen ist, siehe `references/rechtsstand.md`.

## Datenschutz
- Was Claude liest, wird zur Verarbeitung an Anthropic übertragen. Steuer-ID, IBAN und Diagnosen sind nicht nötig: vorher schwärzen.
- Belege in einem eigenen Ordner außerhalb des Skills ablegen.
- Nie echte Belege oder Steuerdaten in Issues, Forks oder Pull Requests hochladen.

## Fehler melden
Bitte mit Rechtsgrundlage und erfundenen Zahlen. Tests:

```
python3 tests/test_vermieter.py
python3 tests/test_behinderung.py
```

## Lizenz
MIT, siehe [LICENSE](LICENSE).

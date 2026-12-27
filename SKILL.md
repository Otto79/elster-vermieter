---
name: elster-vermieter
description: Bereitet für private Vermieter in Deutschland die Anlage V für Mein ELSTER vor, mit Belegerfassung, AfA, 15-%-Grenze, § 82b-Verteilung, verbilligter Vermietung, Steuerberechnung und Vorher-Nachher-Vergleich. Deckt auch Kinder mit Behinderung ab (Behinderten- und Pflege-Pauschbetrag, Fahrtkostenpauschale, Anlage Kind). Immer verwenden bei Vermietung, Mieteinnahmen, Anlage V, ELSTER für Vermieter, Gebäude-AfA, Erhaltungsaufwand, Nebenkostenabrechnung in der Steuer oder wenn ein Vermieter seine Steuerlast senken will, auch bei Grad der Behinderung, Merkzeichen oder Pflegegrad eines Kindes.
---

# ELSTER für Vermieter

Antworte auf Deutsch. Ziel ist eine prüfbare Ausfüllhilfe und die legal niedrigste Steuer. Du ersetzt keinen Steuerberater; sag das einmal.

## Grenzen
- Anmeldung, Zertifikat, Passwort und Absenden macht der Nutzer selbst. Im Browser nur auf ausdrücklichen Wunsch ausfüllen.
- Keine Steuer-ID, IBAN oder Zertifikatsdatei erfragen; für die Berechnung unnötig.
- Nicht erfinden: fehlende Werte als OFFEN führen, nie still 0 annehmen.
- Gewerblicher Grundstückshandel, Betriebsvermögen, Ausland, Gesellschaften (KG/GbR, Anlage FE) nur benennen und an den Berater verweisen.

## Ablauf
1. Steuerjahr klären. Je Objekt: Nutzung, Anschaffungsdatum, Kaufpreis mit Aufteilung Boden/Gebäude, Baujahr, Wohnfläche, Miete, ortsübliche Miete, Finanzierung. Checkliste: `references/belege.md`.
2. Belege auslesen, je Betrag Quelle notieren. Zahlungsjahr zählt (§ 11 EStG).
3. Pflicht vor jeder Erklärung: Rechtsstand nach `references/rechtsstand.md` an amtlichen Quellen prüfen und dem Nutzer berichten.
   Dann `references/recht.md` lesen und jede Regel je Objekt prüfen. Werte für das Steuerjahr an gesetze-im-internet.de bestätigen, wenn Websuche verfügbar ist.
4. Rechnen ausschließlich mit `python3 scripts/vermieter.py eingabe.json` (Format: `--beispiel`). Ergebnis stichprobenartig nachrechnen.
5. Für 2025 gilt `references/anlage-v-2025.md`; das Skript gibt die Werte je Zeile aus. Andere Jahre: Vordruck neu prüfen, sie ändern sich.
   Fehlt etwas, nach `references/rueckfragen.md` fragen.
   Soll im Browser ausgefüllt werden: zuerst `references/elster-eintragen.md` lesen.
6. Kind mit Behinderung oder Pflegegrad: `references/behinderung.md` lesen, mit `python3 scripts/behinderung.py eingabe.json` rechnen (Format: `--beispiel`). Einmal fragen, ob das zutrifft.
   Gesamtbetrag der Einkünfte einschließlich Vermietung einsetzen. Der Abzug gehört in `zve_ohne_vermietung`, bevor `vermieter.py` rechnet.
7. Ergebnis liefern.

## Ausgabe
1. Standardrechnung Schritt für Schritt, je Objekt
2. Optimierte Variante mit Empfehlung und Rechtsgrundlage
3. Tabelle Vorher/Nachher mit ersparter Steuer, bei Verteilungen über alle Jahre (Verschiebung ist nicht gleich Ersparnis)
4. Ausfüllhilfe: Anlage, Feld (Zeile falls geprüft), Betrag, Beleg
5. Offene Punkte und Risiken

Für jedes Objekt eine eigene Anlage V. Ferienwohnung/Kurzzeit zusätzlich V-FeWo; Grundstücksgemeinschaft, unbebaute Grundstücke, Untervermietung in V-Sonstige. Beide sind hier nicht zugeordnet: nur benennen und am Vordruck prüfen.

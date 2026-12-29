---
name: elster-vermieter
description: Bereitet für private Vermieter in Deutschland die Anlage V für Mein ELSTER vor, mit Belegerfassung, AfA, 15-%-Grenze, § 82b-Verteilung, verbilligter Vermietung, Ferienwohnung (Anlage V-FeWo), Steuerberechnung und Vorher-Nachher-Vergleich. Immer verwenden bei Vermietung, Mieteinnahmen, Ferienwohnung, Airbnb, kurzfristiger Vermietung, Anlage V, ELSTER für Vermieter, Gebäude-AfA, Erhaltungsaufwand, Nebenkostenabrechnung in der Steuer oder wenn ein Vermieter seine Steuerlast senken will.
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
2. Übergabe der Belege von dir aus anbieten, der Nutzer wählt:
   - Ordner (gut bei vielen Belegen): Kopien in einen eigenen Ordner legen und den Pfad nennen; hier direkt lesen, Originale nicht verändern. Nie in den Skill-Ordner.
   - Chat (gut bei wenigen): Fotos, Screenshots oder PDFs einfügen.
   - Oder Werte selbst tippen.
   Dabei sagen: Was gelesen wird, geht zur Verarbeitung an den Anbieter des Modells (bei Claude: Anthropic); nur bei einem lokalen Modell bleibt es auf dem Rechner. Steuer-ID, IBAN und Namen von Mietern vorher schwärzen. Nichts davon auf weitere Dienste hochladen.
   Dann Belege auslesen, je Betrag Quelle notieren. Zahlungsjahr zählt (§ 11 EStG).
3. Pflicht vor jeder Erklärung: Rechtsstand nach `references/rechtsstand.md` an amtlichen Quellen prüfen und dem Nutzer berichten.
   Fragt Claude nach Freigaben: Der Nutzer muss nur die Adressen aus der README erlauben. Gesperrte Seiten nicht umgehen, sondern nennen.
   Dann `references/recht.md` lesen und jede Regel je Objekt prüfen. Werte für das Steuerjahr an gesetze-im-internet.de bestätigen, wenn Websuche verfügbar ist.
4. Rechnen ausschließlich mit `python3 scripts/vermieter.py eingabe.json` (Format: `--beispiel`). Ergebnis stichprobenartig nachrechnen.
5. Für 2025 gilt `references/anlage-v-2025.md`; das Skript gibt die Werte je Zeile aus. Andere Jahre: Vordruck neu prüfen, sie ändern sich.
   Fehlt etwas, nach `references/rueckfragen.md` fragen.
   Soll im Browser ausgefüllt werden: zuerst `references/elster-eintragen.md` lesen.
6. Kind mit Behinderung oder Pflegegrad: auf den Skill `elster-behinderung` verweisen oder ihn nutzen, wenn er installiert ist. Dessen Abzug mindert `zve_ohne_vermietung`, bevor `vermieter.py` rechnet.
7. Ergebnis liefern.

## Ausgabe
1. Standardrechnung Schritt für Schritt, je Objekt
2. Optimierte Variante mit Empfehlung und Rechtsgrundlage
3. Tabelle Vorher/Nachher mit ersparter Steuer, bei Verteilungen über alle Jahre (Verschiebung ist nicht gleich Ersparnis)
4. Ausfüllhilfe: Anlage, Feld (Zeile falls geprüft), Betrag, Beleg
5. Offene Punkte und Risiken

Für jedes Objekt eine eigene Anlage V. Ferienwohnung und kurzfristige Vermietung zusätzlich V-FeWo: `references/ferienwohnung.md` lesen. Grundstücksgemeinschaft, unbebaute Grundstücke, Untervermietung in V-Sonstige: hier nicht zugeordnet, nur benennen und am Vordruck prüfen.

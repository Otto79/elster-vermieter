# Ferienwohnung und kurzfristige Vermietung (Stand 27.12.2026)
Quellen: BMF 08.10.2004 (BStBl I S. 933, EStH 2025 Anhang 30 II), BFH 12.08.2025 IX R 23/24, H 15.7 (2) EStH, §§ 4 Nr. 12, 12 Abs. 2 Nr. 11, 19 UStG; Vordruck Anlage V-FeWo 2025 (Fassung September 2025, Kopien bei steuern.de und Lodgify). Zeilen nur 2025.

Immer beide Anlagen: Einnahmen und Kosten in die Anlage V, Angaben zur Nutzung in die Anlage V-FeWo. Rechnen mit `scripts/vermieter.py`, Feld `ferienwohnung` je Objekt (`false` bei Dauervermietung).

## Erst abgrenzen
- Hotelähnlich (Rezeption, laufend Personal, Frühstück, Fremdenpension) oder Ferienanlage mit zentraler Feriendienstorganisation: möglicherweise Gewerbe, dann Anlage G. An Steuerberatung verweisen.
- Umsatzsteuer: kurzfristige Beherbergung ist nicht steuerfrei; die Übernachtung unterliegt 7 %. Kleinunternehmer, wenn der Gesamtumsatz im Vorjahr höchstens 25.000 € und im laufenden Jahr höchstens 100.000 € beträgt (alle Tätigkeiten zusammen). Sonst deckt das Skript den Fall nicht ab.
- Verbilligte Überlassung, etwa an Angehörige: gesondert prüfen.

## Werden Verluste anerkannt?
| Fall | Folge |
|---|---|
| Nur an wechselnde Feriengäste vermietet, sonst dafür bereitgehalten, ortsübliche Vermietungstage um weniger als 25 % unterschritten | Absicht wird unterstellt, keine Prognose |
| Um mindestens 25 % unterschritten oder ortsübliche Tage nicht feststellbar | Prognose nötig |
| Selbst genutzt, kostenlos überlassen oder Selbstnutzung nur vorbehalten | Prognose immer nötig |

- Der Vergleich läuft über den Durchschnitt von 3 bis 5 zusammenhängenden Jahren, die das Steuerjahr enthalten (`vergleichsjahre` = die anderen Jahre). Bei weniger Jahren prüft das Skript nur das Steuerjahr: als unsicher kennzeichnen.
- Die 25 % sind kein starrer Wert. Vermietungshindernisse wie eine Renovierung gesondert begründen.
- Ortsübliche Tage bei Gemeinde, Tourismusverband oder Statistikamt erfragen und Nachweis aufheben.
- Prognose: Überschuss über in der Regel 30 Jahre, bei von Anfang an geplanter kürzerer Nutzung über diese Zeit. Ist sie negativ: Liebhaberei, weder Einnahmen noch Kosten.
- Monteurzimmer, Messegäste und andere kurzfristige Vermietung (`art: kurzfristig`): Die 25-%-Regel ist für Feriengäste entwickelt. Ergebnis als unsicher kennzeichnen.

## Kosten aufteilen (Rz. 22, 23, 40)
| Selbstnutzung | Abziehbarer Anteil |
|---|---|
| keine und nicht vorbehalten | 100 % |
| zeitlich begrenzt vorbehalten (`begrenzt`) | alle Tage außer den vorbehaltenen |
| jederzeit möglich (`jederzeit`) | Vermietungstage ÷ (Vermietungstage + Selbstnutzungstage) |
| Umfang nicht aufklärbar (`unklar`) | Leerstand je zur Hälfte |

- Nur gemeinsame Kosten kürzen: AfA, Zinsen, Grundsteuer, Versicherung, Reparaturen, Zweitwohnungsteuer.
- Voll abziehbar und in `nur_vermietung`: Anzeigen, Portalprovision, Reinigung nach Gästen.
- Keine Selbstnutzung: kurze Aufenthalte für Wartung, Schlüsselübergabe, Reinigung bei Gästewechsel. Mehrtägig oder mit Familie: Gründe belegen.
- Einnahmen brutto vor Portalprovision ansetzen, die Provision als Kosten. Portale melden Vermieterumsätze an die Finanzverwaltung (PStTG).
- `erhaltung_vorjahre`: volle Jahresrate eingeben, das Skript kürzt mit dem Anteil des Steuerjahres. Weicht der Anteil vom Ursprungsjahr ab, vom Nutzer prüfen lassen.
- Die 15-%-Grenze gilt für die vollen Beträge.

## Zeilen Anlage V-FeWo 2025
Vier Objekte je Formular, Blöcke ab Zeile 4, 14, 24, 34 (Zeile + 10 je Objekt). 1 = Ja, 2 = Nein.

4 laufende Nummer der Anlage V | 5 Aktenzeichen Grundsteuermessbescheid | 6 nähere Bezeichnung | 7 Wohnfläche | 8 selbst genutzt oder vorbehalten | 9 Tage Selbstnutzung, Vermietung, Leerstand | nur bei reiner Vermietung: 10 ortsübliche Vermietungstage | 11 fremder Vermittler und Eigennutzung ganzjährig vertraglich ausgeschlossen | 12 im selbst genutzten Haus oder in unmittelbarer Nähe | 13 weitere eigene, selbst genutzte Ferienwohnung im Ort

In der Anlage V zusätzlich Zeile 10 (Ferienwohnung, kurzfristig) und 12 (Fläche). Gekürzte Kosten gehören dort in die Felder "verhältnismäßig" mit Gesamtbetrag und Prozentsatz (`abzug_prozent`), ungekürzte in "direkt". Die laufende Nummer entspricht der Reihenfolge der Objekte in der Eingabe.

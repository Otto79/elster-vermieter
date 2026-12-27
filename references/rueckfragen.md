# Rückfragen
Erst Belege auswerten, dann nur Fehlendes fragen, höchstens 4 Fragen je Nachricht. Antwort "weiß nicht" bleibt OFFEN; mit offenen Pflichtwerten wird nichts eingetragen.

Je Objekt:
1. Adresse, Wohnfläche, Grundsteuer-Aktenzeichen
2. Kaufvertrag, Übergang Nutzen/Lasten, Fertigstellung, ggf. Verkauf
3. Gebäude-Anschaffungskosten und AfA-Satz laut Vorjahr
4. Gekauft, geschenkt oder geerbt, wann, mit Gegenleistung? Nießbrauch eingetragen? Verteilungsschlüssel für gemeinsame Kosten und Flächen aller Wohnungen
   Kaltmiete, Umlagen, Nachzahlungen (tatsächlich 2025 geflossen)
5. Angehörige, Eigennutzung, Leerstand; Ferienwohnung oder kurzfristige Vermietung (`ferienwohnung`: `false` oder Angaben unten)?
6. Ortsübliche Warmmiete (Mietspiegel); bei 50 bis unter 66 %: Prognose vorhanden?
7. Schuldzinsen laut Jahreskontoauszug, neue Finanzierungskosten
8. Reparaturen und Modernisierung mit Datum, netto und brutto; Kauf weniger als 3 Jahre her?
9. Offene § 82b-Raten aus 2021-2024
10. Hausgeld: umlegbar, nicht umlegbar, Rücklagenentnahme
11. Eigentümeranteile (Zeile 86)
12. Gefahrene Kilometer zum Objekt (`fahrt_km`; 0 nur eintragen, wenn der Nutzer das bestätigt)
13. Sonder-AfA § 7b oder erhöhte AfA §§ 7h, 7i laut Vorjahr oder Bescheinigung (`sonder_afa_7b`, `erhoehte_afa_7h_7i`)
14. Monate mit AfA im Steuerjahr (`gebaeude.monate`; 12, im Kaufjahr ab Monat des Übergangs von Nutzen und Lasten)
15. Je Reparatur: innerhalb von 3 Jahren nach Kauf? Falls ja, Nettobetrag und bisherige Nettokosten seit Kauf (`fruehere_instandsetzung_netto`)

Nur bei Ferienwohnung oder kurzfristiger Vermietung (Felder unter `ferienwohnung`, Regeln in `ferienwohnung.md`):
- `art`: "ferienwohnung" oder "kurzfristig"; `tage` im Eigentum im Steuerjahr (ganzes Jahr 365)
- `vermietungstage`, `selbstnutzungstage` (auch kostenlos an Familie und Freunde; nicht aufklärbar: "unklar")
- `selbstnutzung_vorbehalten`: "nein", "begrenzt" (dann `vorbehaltene_tage`) oder "jederzeit"
- `hotelaehnlich` (Frühstück, Rezeption, Personal)? `kleinunternehmer`?
- `nur_vermietung`: Kosten nur für Gäste, gleiche Posten wie `werbungskosten`; keine: {}
- Ohne Selbstnutzung: `ortsuebliche_tage` (oder "nicht feststellbar"), `vergleichsjahre` [{jahr, vermietungstage, ortsuebliche_tage}] für 2 bis 4 weitere Jahre, keine: []; `vermittler_ohne_eigennutzung`, `nahe_eigener_wohnung`, `weitere_selbst_genutzte_im_ort`
- `prognose_positiv`, wenn das Skript danach fragt

Einmal je Erklärung: zu versteuerndes Einkommen ohne Vermietung, Zusammenveranlagung, Kirchensteuersatz (`kirchensteuer`: 0.09, 0.08 oder 0).

Bestätigtes "keine" ausdrücklich eintragen: `erhaltung_vorjahre: {}`, `erhaltung: []`, Beträge 0. Weglassen gilt als offen.

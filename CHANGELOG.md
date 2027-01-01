# Changelog

[English](CHANGELOG.en.md)

## 2.8.2 – 2027-01-01

- Karte: Der Status hat jetzt dieselbe Farbe wie die große Zahl, die Vorgabe ist grau
- Paket und Blueprint sind bis auf die Versionsnummer unverändert.

## 2.8.1 – 2027-01-01

- Karte: Der Akku im Bild ist jetzt orange, solange er gesperrt ist, und nur noch bei
  10 % oder weniger rot
- Paket und Blueprint sind bis auf die Versionsnummer unverändert.

## 2.8.0 – 2027-01-01

- Karte: kleines i-Symbol neben jedem Punkt, ein Tipp darauf zeigt eine kurze Erklärung
- Paket und Blueprint sind bis auf die Versionsnummer unverändert.

## 2.7.0 – 2026-12-31

- Smartmeter ist optional. Ohne Smartmeter arbeiten Fester Wert, Zeitplan mit festen
  Werten, PV-Mindestwert und Akkuschutz. Die Automatik speist dann nur ihr Minimum ein.
- Karte: ohne Smartmeter entfallen „Auto“, „Haus“ und „Netzbezug“
- Demo: Smartmeter lässt sich abschalten
- Paket ist bis auf die Versionsnummer unverändert.

## 2.6.0 – 2026-12-31

- Karte auf Deutsch und Englisch, folgt der Sprache von Home Assistant
- Paket, Blueprint und Dashboard-Dateien zusätzlich auf Englisch im Ordner `en`
- Englische Anleitung und englischer Changelog, Demo mit Sprachwahl
- Behoben: `dashboard_einfach.yaml` ließ sich nicht einfügen (fehlende
  Anführungszeichen in einem Titel)
- Deutsches Paket und deutscher Blueprint sind bis auf die Versionsnummer unverändert.

## 2.5.0 – 2026-12-31

- Karte: Zahlenwerte werden mit einem Auswahlrad eingestellt statt mit Plus, Minus
  und Tastatureingabe
- Karte: „Einspeisen erst ab“, „Wieder aus unter“ und die Untergrenze des Akkus
  lassen sich direkt auf den Balken verschieben, mit Rückfrage
- Karte: Rückfrage vor dem Wechsel der Betriebsart, der Art eines Abschnitts und
  beim Schalter „Unter der Grenze Sonnenstrom durchleiten“
- Karte: Seite springt auf iPhone und iPad beim Scrollen nicht mehr nach oben
- Paket: Zielwert Netzbezug von 0 bis 500 W in Schritten von 10 W (vorher ab -200 W
  in Schritten von 5 W). Ein gespeicherter Minuswert wird beim Neustart zu 0 W.
- Blueprint ist bis auf die Versionsnummer unverändert.

## 2.4.0 – 2026-12-29

- Karte: realistische Bilder zur Auswahl (Einfamilienhaus, Stadtwohnung, Bungalow),
  jeweils für Tag, Abend und Nacht. Die gezeichnete Szene bleibt wählbar.
- Karte: eigenes Foto als Bild möglich
- Neuer Ordner `www/einspeisung` mit den Bildern, erzeugt mit `tools/szenen`
- Paket und Blueprint sind bis auf die Versionsnummer unverändert.

## 2.3.1 – 2026-12-29

- Karte: Status und Vorgabe stehen auf Höhe der großen Watt-Zahl
- Paket und Blueprint sind bis auf die Versionsnummer unverändert.

## 2.3.0 – 2026-12-29

- Karte: gemessene Einspeisung als optionale Entität, zum Beispiel von einem
  Shelly Mini Gen3. Vorgabe und Messwert werden getrennt angezeigt, der
  Hausverbrauch wird mit dem Messwert berechnet.
- Paket und Blueprint sind bis auf die Versionsnummer unverändert.

## 2.2.0 – 2026-12-28

- Ladeprioritätslimit wieder einstellbar (fehlte seit 2.0.0). Dafür in der
  Automation die Entität auswählen. Der aktuelle Wert von Anker wird übernommen.

## 2.1.0 – 2026-12-28

- Zeitplan: Jeder Abschnitt mit Automatik hat eigene Werte für Zielwert, Minimum
  und Maximum. Beim Update werden die bisherigen gemeinsamen Werte übernommen.
- Neues Skript, das die Automatik-Werte in alle Abschnitte kopiert

## 2.0.0 – 2026-12-28

Neu aufgebaut: ein Blueprint statt drei. Version 1 liegt im Ordner `v1` und kann
installiert bleiben, darf aber nicht gleichzeitig steuern.

### Neu
- Betriebsarten Pause, Aus, Fester Wert, Zeitplan und Automatik
- Zeitplan mit vier Abschnitten, je mit festem Wert, Automatik oder Aus
- PV-Mindestwert mit zwei Schwellen, Wartezeit und Zeitraum
- Akkuschutz rund um die Uhr, mit Durchleiten von Sonnenstrom
- Automatik mittelt sechs Shelly-Werte und gleicht Abweichungen ganz aus
- Mindestabstände zwischen Befehlen, kein Dauersenden bei fehlender Übernahme
- Grafische Dashboard-Karte `einspeisung-card`
- Geräte werden in der Oberfläche ausgewählt, kein Anpassen von YAML

### Geändert
- Benötigt Home Assistant ab 2025.5
- Das Ladeprioritätslimit wird nicht mehr gesetzt

## 1.0.0 – 2026-12-27

### Minimaleinspeisung v7
- Messwerte werden erst nach der 10-Sekunden-Pause gelesen
- Abbruch, wenn während der Pause ausgeschaltet wird
- Keine Änderung bei nicht verfügbaren Sensoren
- Kein Pendeln mehr: Änderung höchstens so groß wie die Abweichung
- Maximalleistung wird immer eingehalten
- Endzeit ist exklusiv, Start = Ende schaltet das Fenster ab
- Befehle nur bei geändertem Wert

### Leistungsabgabe v8
- Die 5-Minuten-Prüfung hält die eingestellten Wartezeiten ein
- Ladeprioritätslimit wird nur bei Abweichung gesendet

### Mindestladung v7
- Einstellbare Hysterese für das Wiedereinschalten
- Standardzeiten schließen an die Leistungsabgabe an (19:00–08:00)

### Paket
- Alle Helfer, Startwerte-Skript und drei Automationen in einer Datei

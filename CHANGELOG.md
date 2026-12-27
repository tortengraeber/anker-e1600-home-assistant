# Changelog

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

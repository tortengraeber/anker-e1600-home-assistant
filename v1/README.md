# Anker E1600 – Steuerung für Home Assistant

> **Veraltet.** Diese Version 1 wird durch [Version 2](../README.md) ersetzt und
> bleibt nur zum Nachschlagen. Beide dürfen nicht gleichzeitig steuern.

Drei aufeinander abgestimmte Blueprints und ein fertiges Paket, die eine
Anker Solarbank E1600 nach PV-Leistung, Akkustand und Smartmeter steuern.

*English: Three coordinated Home Assistant blueprints and a ready-made package
that control an Anker Solarbank E1600 by PV power, battery level and smart
meter. Documentation is in German.*

| Blueprint | Aktiv | Aufgabe |
|---|---|---|
| [Leistungsabgabe](blueprints/automation/anker/leistungsabgabe_v8.yaml) | 08:00–19:00 | Schaltet die Abgabe nach PV-Leistung |
| [Mindestladung](blueprints/automation/anker/mindestladung_v7.yaml) | 19:00–08:00 | Schaltet die Abgabe nach Akkustand |
| [Minimaleinspeisung](blueprints/automation/anker/minimaleinspeisung_v7.yaml) | solange die Abgabe an ist | Regelt die Einspeisung nach Smartmeter, mit zwei Zeitfenstern |

## Voraussetzungen

- Home Assistant ab 2024.10
- Eine Integration, die für die Solarbank diese Entitäten bereitstellt:
  Solarleistung, Ladestand, Schalter für die Leistungsabgabe,
  Einspeisevorgabe und Ladeprioritätslimit
- Ein Smartmeter-Sensor für die Netzleistung, z. B. Shelly Pro 3EM
  (positiv = Netzbezug, negativ = Einspeisung)

## Installation

1. Backup von Home Assistant erstellen.
2. Die Ordner `packages` und `blueprints` nach `/config` kopieren.
   Vorhandene Ordner zusammenführen, nicht ersetzen.
3. In der `configuration.yaml` ergänzen. Gibt es `homeassistant:` schon,
   nur die `packages`-Zeile dort einfügen:

   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```

4. In [`packages/anker_e1600.yaml`](packages/anker_e1600.yaml) die sechs mit
   `ANPASSEN` markierten Entitäten eintragen.
5. Andere Automationen deaktivieren, die denselben Schalter oder dieselbe
   Einspeisevorgabe steuern.
6. Konfiguration prüfen und Home Assistant neu starten.
7. Sofort danach das Skript **Minimaleinspeisung: Startwerte setzen** einmal
   ausführen. Es überschreibt die Helfer, also später nicht erneut starten,
   wenn eigene Werte bleiben sollen.

### Nur die Blueprints

Wer schon eigene Helfer hat, importiert nur die Blueprints und legt die
Automationen in der Oberfläche an:

- [Leistungsabgabe importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Ftortengraeber%2Fanker-e1600-home-assistant%2Fblob%2Fmain%2Fv1%2Fblueprints%2Fautomation%2Fanker%2Fleistungsabgabe_v8.yaml)
- [Mindestladung importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Ftortengraeber%2Fanker-e1600-home-assistant%2Fblob%2Fmain%2Fv1%2Fblueprints%2Fautomation%2Fanker%2Fmindestladung_v7.yaml)
- [Minimaleinspeisung importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Ftortengraeber%2Fanker-e1600-home-assistant%2Fblob%2Fmain%2Fv1%2Fblueprints%2Fautomation%2Fanker%2Fminimaleinspeisung_v7.yaml)

Importierte Blueprints landen in einem anderen Ordner als `anker`. Die
Paketdatei findet sie dort nicht und braucht die kopierten Dateien.

## Startwerte

| Einstellung | Wert | Ändern |
|---|---|---|
| Zielwert Netzbezug | 30 W | Helfer |
| Minimum / Maximum | 100 / 800 W | Helfer |
| Leistung außerhalb der Fenster | 100 W | Helfer |
| Fenster 1 / Fenster 2 (Beispiele) | 06:00–22:00 / 22:00–06:00 | Helfer |
| Schrittweite / Hysterese der Regelung | 50 / 20 W | Paketdatei |
| Startwert beim Einschalten | 200 W | Paketdatei |
| PV-Schwelle AUS / EIN | 50 / 150 W, je 3 min | Paketdatei |
| Ladeprioritätslimit | 50 % | Paketdatei |
| Mindestladung / Wiedereinschalten ab | 10 / 15 % | Paketdatei |

Nach Änderungen in der Paketdatei die Automationen neu laden.

## So greifen die Blueprints ineinander

- Leistungsabgabe und Mindestladung schalten denselben Schalter. Ihre Zeiten
  müssen **lückenlos und ohne Überschneidung** aneinander anschließen, sonst
  schalten sie gegeneinander. Im Paket stehen die Übergabezeiten deshalb nur
  einmal.
- Beim Einschalten am Tag setzt die Leistungsabgabe den Startwert. Die
  Minimaleinspeisung wartet 10 Sekunden und regelt dann von dort aus weiter.
- Fehlt ein Messwert, ändert die Minimaleinspeisung nichts.

## Bekannte Grenzen

- Zwischen 08:00 und 19:00 wird der Akkustand nicht geprüft.
- Die Minimaleinspeisung rundet Änderungen auf 10 W.
- Meldet die Integration den Startwert später als etwa 8 Sekunden zurück,
  muss die Pause in der Minimaleinspeisung verlängert werden.
- Getestet wurde mit simulierten Geräten, nicht an jeder Hardware.

## Prüfung

GitHub Actions lädt bei jedem Push alle Dateien in Home Assistant und prüft
die wichtigsten Regelfälle. Lokal (Python 3.13):

```bash
pip install -r tests/requirements.txt
python tests/validate.py
```

## Lizenz

[MIT](../LICENSE). Nutzung auf eigene Gefahr. Dieses Projekt steht in keiner
Verbindung zu Anker, Shelly oder Home Assistant.

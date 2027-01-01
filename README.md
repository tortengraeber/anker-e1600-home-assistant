# Anker E1600 – Einspeisung für Home Assistant

**Deutsch** · [English](README.en.md)

**Version 2.8.0** · [Änderungen](CHANGELOG.md) · [MIT-Lizenz](LICENSE)

Steuert die Einspeisung einer Balkon-PV mit Anker Solarbank E1600,
Wechselrichter MI80 und, falls vorhanden, Shelly Pro 3EM. Alle Werte stellst du in der Oberfläche
ein, auf Wunsch mit einer eigenen grafischen Dashboard-Karte.

**[▶ Demo ausprobieren](https://tortengraeber.github.io/anker-e1600-home-assistant/demo/?lang=de)**
– bedienbar im Browser, mit erfundenen Messwerten.

*English: Home Assistant package, blueprint and dashboard card that control the
feed-in of an Anker Solarbank E1600 (fixed value, daily schedule or smart meter
regulation). Fully available in English, see [README.en.md](README.en.md).*

| Tag, Zeitplan | Abend, wartet auf Sonne | Nacht, dunkles Design |
|---|---|---|
| ![Karte am Tag mit Zeitplan](docs/bilder/karte-tag.png) | ![Karte am Abend, Einspeisung wartet auf Sonne](docs/bilder/karte-abend.png) | ![Karte bei Nacht im dunklen Design](docs/bilder/karte-nacht.png) |

| Einfamilienhaus | Stadtwohnung | Bungalow |
|---|---|---|
| ![Einfamilienhaus](docs/bilder/szene-haus.png) | ![Stadtwohnung am Abend](docs/bilder/szene-stadt.png) | ![Bungalow bei Nacht](docs/bilder/szene-bungalow.png) |

| Werte am Rad einstellen | Rückfrage vor dem Umschalten | Erklärung zu jedem Punkt |
|---|---|---|
| ![Auswahlrad für den Zielwert Netzbezug](docs/bilder/karte-rad.png) | ![Rückfrage beim Wechsel der Betriebsart](docs/bilder/karte-rueckfrage.png) | ![Erklärung zum Durchleiten](docs/bilder/karte-info.png) |

![Karte auf einem breiten Bildschirm](docs/bilder/karte-breit.png)

*Bilder mit erfundenen Messwerten. Die Szenen sind 3D-gerendert, keine Fotos.*

## Funktionen

- Fester Wert, Zeitplan mit vier Abschnitten oder Automatik nach Smartmeter
- Eigener Zielwert, Minimum und Maximum für jeden Automatik-Abschnitt
- PV-Mindestwert mit zwei Schwellen, Wartezeit und Zeitraum
- Ladeprioritätslimit der Solarbank einstellbar
- Akkuschutz mit Untergrenze, auf Wunsch wird Sonnenstrom durchgeleitet
- Mindestabstände zum Schutz von Anker-Cloud und Akku
- Karte mit Energiefluss, Tagesleiste, hellem und dunklem Design
- Werte per Auswahlrad einstellen, Grenzen direkt auf den Balken verschieben
- Kurze Erklärung zu jedem Punkt hinter einem i-Symbol
- Rückfrage gegen versehentliches Umschalten beim Scrollen
- Alles auf Deutsch und Englisch, die Karte folgt der Sprache von Home Assistant

## Inhalt des Pakets

| Datei | Zweck | Ziel |
|---|---|---|
| `packages/anker_einspeisung.yaml` | alle Helfer und Startwerte | `/config/packages/` |
| `blueprints/automation/anker/anker_einspeisung.yaml` | die Steuerung | `/config/blueprints/automation/anker/` |
| `www/einspeisung-card.js` | die grafische Dashboard-Karte | `/config/www/` |
| `www/einspeisung/` | Bilder für die Karte | `/config/www/einspeisung/` |
| `dashboard_karte.yaml` | Code zum Einfügen der grafischen Karte | ins Dashboard einfügen |
| `dashboard_einfach.yaml` | Ersatz mit Standardkarten, ohne Grafik | nur bei Bedarf |
| `en/` | alles auf Englisch, siehe [README.en.md](README.en.md) | statt der deutschen Dateien |

## Voraussetzungen

- Home Assistant ab 2025.5
- Integration „Anker Solix“ (HACS) mit eingebundener Solarbank E1600
- Shelly Pro 3EM in Home Assistant eingebunden, nur für die Automatik nötig, siehe
  [Ohne Smartmeter](#ohne-smartmeter)
- Zugriff auf den Ordner `/config`, zum Beispiel mit „File editor“,
  „Studio Code Server“ oder „Samba share“
- In der Anker-App hat der Zeitplan der Solarbank **mindestens zwei
  Zeitabschnitte**. Bei nur einem kann sie auf 0 W hängen bleiben.

## Installation

Die alte Version (Leistungsabgabe, Minimaleinspeisung, Mindestladung) kann
installiert bleiben. Sie darf nur nicht gleichzeitig steuern, siehe Schritt 7.

**1. Backup erstellen**
Einstellungen > System > Backups.

**2. Namen prüfen**
Einstellungen > Geräte & Dienste > Helfer, nach „einspeisung“ suchen. Eigene
Helfer, deren Entitäts-ID mit `einspeisung_` beginnt, vorher umbenennen. Helfer
mit `minimaleinspeisung_` stören nicht.

**3. Dateien kopieren**
Oben über „Code“ > „Download ZIP“ laden, entpacken und die Ordner `packages`, `blueprints` und `www` nach `/config` kopieren.
Vorhandene Ordner zusammenführen, nicht ersetzen.

**4. Pakete aktivieren**
In der `configuration.yaml` muss stehen:

```yaml
homeassistant:
  packages: !include_dir_named packages
```

Steht die Zeile schon da, nichts ändern. Gibt es `homeassistant:` schon, nur die
Zeile mit `packages` darunter einfügen.

**5. Prüfen und neu starten**
Entwicklerwerkzeuge > YAML > Konfiguration prüfen. Danach Home Assistant
vollständig neu starten, Neuladen genügt nicht. Die Startwerte werden dabei
einmalig gesetzt, die Betriebsart steht auf „Pause“.

**6. Automation anlegen**
Einstellungen > Automationen & Szenen > Blueprints > „Anker E1600 Einspeisung“ >
Automation erstellen. Diese Entitäten auswählen und speichern:

| Feld | Auswählen |
|---|---|
| Shelly Pro 3EM Gesamtleistung (optional) | Summe aller drei Phasen, nicht eine einzelne. Ohne Smartmeter leer lassen |
| Anker Ladestand | Ladestand der Solarbank in % |
| Anker Solarleistung | Solarleistung der Solarbank in W |
| Schalter Leistungsabgabe | „Erlaube Leistungsabgabe“ |
| Einspeisevorgabe / Lastvorgabe | „System Lastvorgabe“, früher „Einspeisevorgabe“ |
| Ladeprioritätslimit (optional) | „Ladeprioritätslimit“ der Solarbank |

Der Shelly muss bei Netzbezug **positive** und bei Einspeisung **negative** Werte
zeigen.

**7. Alte Automationen deaktivieren**
Leistungsabgabe, Minimaleinspeisung und Mindestladung unter Einstellungen >
Automationen & Szenen ausschalten. Auch andere Automationen, die denselben
Schalter oder dieselbe Vorgabe ändern.

**8. Dashboard-Karte einrichten**
1. Im eigenen Profil (unten links auf den Namen) den „Erweiterten Modus“
   einschalten, falls der nächste Menüpunkt fehlt.
2. Einstellungen > Dashboards > Drei-Punkte-Menü > Ressourcen > Ressource
   hinzufügen. URL: `/local/einspeisung-card.js?v=2.8.0`, Typ: JavaScript-Modul.
3. Browser oder App neu laden.
4. Dashboard > Bearbeiten > Karte hinzufügen > „Einspeisung Anker E1600“.
   Dieselben ersten fünf Entitäten wie in Schritt 6 auswählen und speichern.

Fehlt die Karte in der Auswahl: Karte „Manuell“ wählen und den Inhalt von
`dashboard_karte.yaml` einfügen, dort die fünf Entitäten ersetzen.

**Breite Darstellung am Computer oder Tablet**

Ab etwa 640 Pixeln Breite zeigt die Karte zwei Spalten. In einer normalen Ansicht
gibt Home Assistant ihr oft nur eine schmale Spalte. Am einfachsten ist eine eigene
Ansicht: Dashboard > Bearbeiten > „+“ neben den Ansichten > Ansichtstyp „Panel
(einzelne Karte)“, dann nur diese Karte einfügen. Am Handy bleibt sie schmal.

**9. Testen**
1. Tagsüber bei weniger als 150 W Sonne wartet die Einspeisung. Zum Testen
   „Einspeisen erst ab“ vorübergehend auf 0 W stellen.
2. Betriebsart „Fester Wert“ mit 200 W wählen.
3. Nach 1 bis 2 Minuten in der Anker-App prüfen, ob 200 W ankommen.
4. „Einspeisen erst ab“ zurückstellen und Zeitplan oder Automatik wählen.

## Die Dashboard-Karte

- **Sprache:** wie in Home Assistant eingestellt. Im Karteneditor lässt sie sich unter
  „Sprache“ fest wählen.
- **Bild wählen:** im Karteneditor unter „Bild“. Zur Wahl stehen Einfamilienhaus,
  Stadtwohnung, Bungalow (jeweils für Tag, Abend und Nacht), die gezeichnete Szene
  und ein eigenes Foto. Fehlen die Bilddateien, erscheint die gezeichnete Szene.
- **Eigenes Foto:** Datei nach `/config/www/` kopieren, „Eigenes Foto“ wählen und die
  Adresse eintragen, zum Beispiel `/local/balkon.jpg`. Querformat, am besten 3:1.
  Es wird abends und nachts abgedunkelt, der Energiefluss wird darauf nicht gezeigt.
- **Bild:** Die Punkte zeigen, wohin Strom fließt, schneller bei mehr Leistung.
  Himmel und Sonnenstand folgen der Tageszeit, der Pegel im Akku dem Ladestand.
- **Gemessene Einspeisung (optional):** Misst ein eigener Zähler am Wechselrichter,
  zum Beispiel ein Shelly Mini Gen3 mit Leistungsmessung, wähle seine Leistung im
  Karteneditor unter „Gemessene Einspeisung“. Die große Zahl zeigt dann den
  Messwert, darunter steht die Vorgabe. Das Vorzeichen spielt keine Rolle, Werte
  unter 5 W gelten als 0. Die Messung dient nur der Anzeige, nicht der Regelung.
- **Haus:** ist berechnet aus Netzleistung plus Einspeisung. Ohne Messung zählt die
  Vorgabe, dann kann der Wert nach Änderungen kurz abweichen.
- **Betriebsart:** Fest = Fester Wert, Plan = Zeitplan, Auto = Automatik.
- **Betriebsart wechseln:** Antippen und die Rückfrage bestätigen. Das gilt auch für
  die Art eines Abschnitts und den Schalter zum Durchleiten.
- **Plan:** Abschnitt in der Zeitleiste oder über die Uhrzeit antippen und darunter
  ändern. Der senkrechte Strich ist die aktuelle Zeit, der orange Balken der
  Zeitraum, in dem der PV-Mindestwert gilt.
- **Erklärungen:** Das kleine i neben einem Punkt zeigt, was er bewirkt.
- **Werte ändern:** Auf den Wert tippen und am Rad drehen: wischen, am Computer
  Mausrad, Ziehen oder Pfeiltasten. „Fertig“ oder ein Tipp daneben übernimmt,
  „Abbrechen“ verwirft.
- **PV-Mindestwert und Akkuschutz:** Die Striche auf den Balken verschieben und die
  Rückfrage bestätigen. Beim PV-Mindestwert ist der linke „Wieder aus unter“, der
  rechte „Einspeisen erst ab“.
- **Weitere Werte:** hinter „Anpassen“ und „Feineinstellung“.

## Betriebsarten

| Betriebsart | Wirkung |
|---|---|
| Pause | Automation greift nicht ein |
| Aus | Leistungsabgabe wird ausgeschaltet |
| Fester Wert | speist den eingestellten Wert ein |
| Zeitplan | vier Abschnitte, je mit Beginn und Art (Fester Wert, Automatik, Aus) |
| Automatik | regelt nach dem Shelly auf den Zielwert Netzbezug |

Ein Abschnitt gilt, bis der nächste beginnt, auch über Mitternacht. Wer weniger
als vier braucht, gibt zwei Abschnitten dieselben Werte.

Ein Abschnitt mit Automatik hat eigene Werte für Zielwert, Minimum und Maximum. Sie
sind unabhängig von denen der Betriebsart Automatik. Toleranz, größte Erhöhung und
Abstand gelten für alle gemeinsam.

PV-Mindestwert und Akku-Untergrenze gelten in allen drei Einspeise-Arten.

### Ohne Smartmeter

Fester Wert, Zeitplan mit festen Werten, PV-Mindestwert und Akkuschutz arbeiten ohne
Smartmeter. Nur die Automatik braucht es. Lass das Feld im Blueprint und in der Karte
leer. Die Karte blendet dann „Auto“, „Haus“ und „Netzbezug“ aus.

Abschnitt 2 im Zeitplan steht nach der Einrichtung auf Automatik. Ohne Smartmeter
speist er nur sein Minimum ein, stell ihn deshalb auf „Fester Wert“ um. Statt des
Shelly geht jeder Zähler, der den gesamten Netzbezug in Watt an Home Assistant liefert.

## Einstellungen und Startwerte

Alles ist im Dashboard einstellbar und bleibt nach einem Neustart erhalten.

| Einstellung | Startwert | Bedeutung |
|---|---|---|
| **Fester Wert** | 200 W | Leistung in dieser Betriebsart |
| **Zeitplan** | | |
| Abschnitt 1 | 06:00, 200 W | |
| Abschnitt 2 | 09:00, Automatik | |
| Abschnitt 3 | 17:00, 250 W | |
| Abschnitt 4 | 22:00, 100 W | |
| Automatik je Abschnitt | 30 / 100 / 800 W | Zielwert / Minimum / Maximum |
| **Automatik** | | |
| Zielwert Netzbezug | 30 W | so viel soll aus dem Netz kommen, 0 bis 500 W |
| Minimum / Maximum | 100 / 800 W | Grenzen der Einspeisung |
| Toleranz | 20 W | kleinere Abweichungen ändern nichts |
| Größte Erhöhung pro Schritt | 100 W | gesenkt wird sofort ganz |
| Abstand zwischen Änderungen | 2 min | schont Anker-Cloud und Akku |
| **PV-Mindestwert** | | |
| Einspeisen erst ab | 150 W | 0 W schaltet die Prüfung aus |
| Wieder aus unter | 50 W | |
| Wartezeit | 1 min | bei zu häufigem Schalten erhöhen |
| Gilt ab / bis | 08:00 / 19:00 | gleiche Zeiten: rund um die Uhr |
| **Akku** | | |
| Untergrenze | 15 % | darunter wird der Akku nicht entladen |
| Wieder freigeben nach + | 5 % | also wieder ab 20 % |
| Ladeprioritätslimit | Wert von Anker | bis zu diesem Ladestand hat Laden Vorrang |
| Bei Sperre Sonnenstrom durchleiten | an | gibt höchstens ab, was die Sonne liefert |
| Durchleiten ab | 150 W | |

Das Skript „Einspeisung: Automatik-Werte in alle Abschnitte kopieren“ überträgt die
Werte der Betriebsart Automatik in alle vier Abschnitte.

Das Skript „Einspeisung: Startwerte setzen“ setzt alles zurück und schaltet auf
„Pause“.

### Ladeprioritätslimit

Diese Einstellung wertet die Solarbank selbst aus. Unterhalb des Limits kann sie
weniger abgeben, als vorgegeben ist. Der erste Wert wird von Anker übernommen,
danach gilt der Wert aus dem Dashboard: Änderungen in der Anker-App werden nach
spätestens etwa 10 Minuten überschrieben, außer in der Betriebsart „Pause“. Ohne
ausgewählte Entität bleibt das Limit unberührt.

Außerhalb des Zeitraums für den PV-Mindestwert speist der Akku auch ohne Sonne
ein, bis zu seiner Untergrenze.

## Grenzen der Solarbank

- **Mindestens 100 W:** Weniger kann die E1600 nicht. Werte von 10 bis 90 W werden
  auf 100 W angehoben, 0 W schaltet die Abgabe aus.
- **Langsam:** Befehle laufen über die Anker-Cloud und wirken erst nach etwa 1 bis
  2 Minuten. Kurze Verbraucher wie Wasserkocher werden nicht ausgeglichen, eine
  exakte Nulleinspeisung ist nicht möglich.

## Fehlersuche

| Anzeige oder Problem | Ursache und Lösung |
|---|---|
| „Pause: Automation greift nicht ein“ | Betriebsart umstellen |
| „wartet auf … W Sonne“ | PV-Mindestwert nicht erreicht |
| „Akku … unter Untergrenze“ | Akku lädt erst bis zur Freigabe |
| „…, danach … W“ | Änderung kommt nach dem Mindestabstand |
| „Shelly fehlt“ | Wert bleibt 5 Minuten stehen, dann gilt das Minimum |
| „ohne Smartmeter“ | Automatik gewählt, aber kein Smartmeter eingetragen. Es gilt das Minimum |
| „Anker nicht erreichbar, warte“ | Integration „Anker Solix“ prüfen |
| Status bleibt leer | Automation aus Schritt 6 fehlt oder ist deaktiviert |
| Dashboard meldet „Entität nicht gefunden“ | Paket nicht geladen, Schritte 3 bis 5 prüfen |
| „Custom element doesn't exist: einspeisung-card“ | Ressource aus Schritt 8 prüfen, Browser-Cache leeren, App neu starten |
| `www` neu angelegt, Karte lädt nicht | Home Assistant einmal neu starten |
| Karte zeigt nur die gezeichnete Szene | Ordner `/config/www/einspeisung/` mit neun Bildern prüfen, dann neu laden |
| Karte bleibt am Computer schmal | Panel-Ansicht verwenden, siehe Schritt 8 |
| Blueprint fehlt in der Liste | Ablageort prüfen, neu starten |
| Entitäten enden auf `_2` | Namenskonflikt, siehe Schritt 2 |
| Automatik regelt in die falsche Richtung | Vorzeichen des Shelly prüfen |
| Wert springt ständig hin und her | alte Automation ist noch aktiv, Schritt 7 |
| Anker übernimmt einen Wert nicht | wird alle 10 Minuten erneut gesendet; Zeitplan in der App prüfen |

## Zurück zur alten Version

Betriebsart auf „Pause“ stellen und die drei alten Automationen einschalten.

## Aktualisieren

Alle Dateien ersetzen, in der Ressource die Versionsnummer hinter `?v=` anpassen und Home Assistant
neu starten. Eigene Werte bleiben erhalten.

## Deinstallieren

1. Automation, Dashboard-Karte und Ressource löschen.
2. `/config/www/einspeisung-card.js`, den Ordner `/config/www/einspeisung/`,
   `/config/packages/anker_einspeisung.yaml` und
   `/config/blueprints/automation/anker/anker_einspeisung.yaml` löschen.
3. Home Assistant neu starten.

Die alte Version entfernst du genauso über `/config/packages/anker_e1600.yaml`
und ihre drei Blueprints. Sie liegt zum Nachschlagen im Ordner [`v1`](v1).

## Prüfung

GitHub Actions lädt bei jedem Push alles in Home Assistant und prüft die
Regelfälle mit simulierten Geräten, in beiden Sprachen. Lokal (Python 3.13):

```bash
pip install -r tests/requirements.txt
python tests/validate.py
python tests/validate.py en
```

Die Dateien in `en` entstehen aus den deutschen mit `python tools/englisch.py`.

## Hinweis

Geprüft mit Home Assistant 2026.2.3 und simulierten Geräten, nicht an echter
Hardware. In den ersten Tagen bitte beobachten. Nutzung auf eigene Gefahr, keine
Verbindung zu Anker, Shelly oder Home Assistant. Lizenz: [MIT](LICENSE).

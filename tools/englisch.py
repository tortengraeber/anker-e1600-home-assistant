"""Erzeugt den Ordner en/ aus den deutschen Dateien.

    python tools/englisch.py          schreibt en/
    python tools/englisch.py --pruefe meldet veraltete oder unübersetzte Dateien

Entitäts-IDs und Variablen bleiben deutsch, damit Karte und Paket in beiden
Sprachen zusammenpassen.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BP = "blueprints/automation/anker/anker_einspeisung.yaml"
DATEIEN = {
    "packages/anker_einspeisung.yaml": "en/packages/anker_einspeisung.yaml",
    BP: "en/" + BP,
    "dashboard_karte.yaml": "en/dashboard_card.yaml",
    "dashboard_einfach.yaml": "en/dashboard_simple.yaml",
}

# Ganze Zeilen (ohne Einrückung), auch mehrzeilige Kommentare Zeile für Zeile
ZEILEN = {
    # Paket
    "# Einspeisung Anker E1600 + MI80 + Shelly Pro 3EM - Helfer": "# Feed-in Anker E1600 + MI80 + Shelly Pro 3EM - helpers",
    "# Ablage: /config/packages/anker_einspeisung.yaml": "# Location: /config/packages/anker_einspeisung.yaml",
    "# Hier muss NICHTS angepasst werden. Alle Werte stellst du in der": "# NOTHING needs to be changed here. You set all values in the",
    "# Oberfläche ein, die Geräte wählst du im Blueprint aus.": "# user interface and select the devices in the blueprint.",
    "# Ein Abschnitt gilt, bis der nächste beginnt (auch über Mitternacht)": "# A section applies until the next one starts (also past midnight)",
    "# In diesem Zeitraum gilt der PV-Mindestwert. Beginn = Ende: ganztägig.": "# The solar minimum applies in this period. Start = end: all day.",
    "# Intern, nicht verändern": "# Internal, do not change",
    "# Automatik im Zeitplan: eigene Werte je Abschnitt": "# Automatic mode in the schedule: separate values per section",
    "# Automatik": "# Automatic mode",
    "# Akku": "# Battery",
    "# Mindest-PV: Einspeisung erst ab dieser Sonnenleistung (0 = nicht prüfen)": "# Solar minimum: feed in only from this solar power (0 = no check)",
    "# Intern: Ladeprioritätslimit wurde einmal von Anker übernommen": "# Internal: charge priority limit was adopted from Anker once",
    "# Intern: Startwerte für den PV-Mindestwert schon gesetzt": "# Internal: default values for the solar minimum already set",
    "# Intern: Automatik-Werte je Abschnitt schon gesetzt": "# Internal: automatic values per section already set",
    "# Intern: merkt sich, dass die Startwerte schon gesetzt wurden": "# Internal: remembers that the default values were already set",
    "# Startwerte: werden beim ersten Start automatisch einmal gesetzt.": "# Default values: set automatically once on the first start.",
    "# Von Hand gestartet setzt das Skript alles wieder darauf zurück.": "# Run manually, the script resets everything to them.",
    "# Übernimmt die Werte der Betriebsart Automatik in alle vier Abschnitte": "# Copies the values of the automatic mode to all four sections",
    "# Für alle, die eine Version ohne PV-Mindestwert eingerichtet hatten": "# For everyone who had set up a version without solar minimum",
    "# Für alle, die eine Version vor 2.1.0 eingerichtet hatten": "# For everyone who had set up a version before 2.1.0",
    # Blueprint
    'name: "Anker E1600 Einspeisung (Fest / Zeitplan / Automatik)"': 'name: "Anker E1600 feed-in (fixed / schedule / automatic)"',
    "Steuert Leistungsabgabe und Einspeisevorgabe einer Anker Solarbank E1600.": "Controls power export and load preset of an Anker Solarbank E1600.",
    'Alle Werte kommen aus dem Paket "anker_einspeisung.yaml" und werden in der': 'All values come from the package "anker_einspeisung.yaml" and are set in the',
    "Oberfläche eingestellt. Hier nur die Geräte-Entitäten auswählen.": "user interface. Only select the device entities here.",
    "source_url: https://github.com/tortengraeber/anker-e1600-home-assistant/blob/main/" + BP:
        "source_url: https://github.com/tortengraeber/anker-e1600-home-assistant/blob/main/en/" + BP,
    "name: Shelly Pro 3EM Gesamtleistung (optional)": "name: Shelly Pro 3EM total power (optional)",
    "Summe aller drei Phasen in W. Positiv = Netzbezug, negativ = Einspeisung.": "Sum of all three phases in W. Positive = grid import, negative = feed-in.",
    "Nur für die Automatik nötig. Ohne Smartmeter leer lassen.": "Only needed for the automatic mode. Leave empty without a smart meter.",
    "# Ohne Smartmeter gilt in der Automatik das Minimum": "# Without a smart meter the minimum applies in automatic mode",
    "name: Anker Ladestand": "name: Anker state of charge",
    "description: Akkustand in Prozent.": "description: Battery level in percent.",
    "name: Anker Solarleistung": "name: Anker solar power",
    "description: Aktuelle PV-Leistung in W.": "description: Current solar power in W.",
    "name: Schalter Leistungsabgabe": "name: Allow power export switch",
    "description: Ein = Solarbank gibt Leistung ab.": "description: On = the Solarbank delivers power.",
    "name: Einspeisevorgabe / Lastvorgabe": "name: System load preset",
    "description: Zahlen-Entität in W, mit der die Ausgangsleistung eingestellt wird.": "description: Number entity in W that sets the output power.",
    "name: Ladeprioritätslimit (optional)": "name: Charge priority limit (optional)",
    "Zahlen-Entität in %. Ohne Auswahl wird das Limit nicht verändert. Beim": "Number entity in %. Without a selection the limit is not changed. The",
    "ersten Mal wird der aktuelle Wert von Anker übernommen.": "current value is adopted from Anker the first time.",
    "# Neue Eingabe in der Oberfläche bricht einen laufenden Durchgang ab": "# A new input in the user interface cancels the current run",
    "# Das erstmalige Übernehmen des Limits soll keinen neuen Durchgang auslösen": "# Adopting the limit for the first time must not trigger a new run",
    "# 1) BETRIEBSART BESTIMMEN": "# 1) DETERMINE THE MODE",
    "# Abschnitt mit dem spätesten Beginn vor jetzt. Gibt es heute noch": "# Section with the latest start before now. If there is none yet",
    "# keinen, läuft der letzte von gestern weiter.": "# today, yesterday's last one continues.",
    "# Automatik im Zeitplan nutzt die Werte ihres Abschnitts": "# Automatic mode in the schedule uses the values of its section",
    "# 1b) LADEPRIORITÄTSLIMIT": "# 1b) CHARGE PRIORITY LIMIT",
    "# Erst den Wert von Anker übernehmen, danach auf den": "# Adopt the value from Anker first, then keep it at the",
    "# eingestellten Wert halten. Nie in der Pause.": "# configured value. Never while paused.",
    "# 2) PAUSE ODER ANKER NICHT ERREICHBAR": "# 2) PAUSED OR ANKER NOT REACHABLE",
    "# 3) AKKUSPERRE MIT HYSTERESE": "# 3) BATTERY LOCK WITH HYSTERESIS",
    "# Fehlt der Ladestand, bleibt der letzte Zustand.": "# Without a state of charge the last state is kept.",
    "# 3b) PV-MINDESTWERT": "# 3b) SOLAR MINIMUM",
    "# Umgeschaltet wird erst, wenn die PV-Leistung die Wartezeit lang": "# Switches only after the solar power has been above or below the",
    "# über bzw. unter der Schwelle liegt. Fehlt sie, bleibt der Zustand.": "# threshold for the whole delay. Without a value the state is kept.",
    "# 4) IST-WERTE, GRENZEN UND WARTEZEIT": "# 4) CURRENT VALUES, LIMITS AND DELAY",
    "# Grenzen der Anker-Entität haben Vorrang vor den eigenen Werten": "# Limits of the Anker entity take precedence over your own values",
    "# Sonnenstrom reicht zum Durchleiten? Läuft die Abgabe schon,": "# Enough solar power to pass through? If output is already on,",
    "# gilt eine um 50 W niedrigere Schwelle.": "# the threshold is 50 W lower.",
    "# 5) AUTOMATIK: SHELLY MITTELN (6 Werte in 25 s)": "# 5) AUTOMATIC: AVERAGE THE SHELLY (6 values in 25 s)",
    "# Nur wenn wieder eine Änderung erlaubt ist.": "# Only if a change is allowed again.",
    "# 6) SOLLWERT BERECHNEN (0 = Abgabe aus)": "# 6) CALCULATE THE SETPOINT (0 = output off)",
    "# Bei Akkusperre höchstens so viel abgeben, wie die Sonne liefert": "# While the battery is locked, deliver at most what the sun supplies",
    "# Schutz für Anker-Cloud und Akku: Mindestabstände in Sekunden.": "# Protects Anker cloud and battery: minimum intervals in seconds.",
    "# Erhöhungen verwirft die Anker-Integration unter 30 s.": "# The Anker integration discards increases below 30 s.",
    "# 7) STATUS ANZEIGEN": "# 7) SHOW THE STATUS",
    "# 8) BEFEHL SENDEN": "# 8) SEND THE COMMAND",
    "# Erst zum Schluss merken: Wird der Durchgang vorher abgebrochen,": "# Remember only at the end: if the run is cancelled before,",
    "# gilt der Befehl als nicht gesendet und wird bald wiederholt.": "# the command counts as not sent and is repeated soon.",
    # Dashboard
    "# Nur nötig, wenn du die Karte nicht über die Oberfläche hinzufügst.": "# Only needed if you do not add the card in the user interface.",
    "title: Einspeisung": "title: Feed-in",
}

# Textstellen innerhalb von Zeilen, längste zuerst
STELLEN = {
    '"Fester Wert"': '"Fixed value"', "'Fester Wert'": "'Fixed value'", "title: Fester Wert": "title: Fixed value",
    '"Zeitplan"': '"Schedule"', "'Zeitplan'": "'Schedule'", "'Zeitplan '": "'Schedule '", "title: Zeitplan": "title: Schedule",
    '"Automatik"': '"Automatic"', "'Automatik'": "'Automatic'", "title: Automatik": "title: Automatic",
    '"Automatik: Feineinstellung"': '"Automatic: fine tuning"',
    '"Aus"': '"Off"', "'Aus'": "'Off'",
    "# Automation greift nicht ein": "# automation does not interfere",
    "# Leistungsabgabe wird ausgeschaltet": "# power export is switched off",
    "# immer der feste Wert": "# always the fixed value",
    "# vier Abschnitte, siehe unten": "# four sections, see below",
    "# Regelung nach Shelly": "# regulation based on the Shelly",
    "Betriebsart": "Mode",
    '"Abschnitt ': '"Section ', "label: Abschnitt ": "label: Section ",
    ': Art"': ': type"', ': Beginn"': ': start"', ': Leistung"': ': power"',
    ': Zielwert Netzbezug"': ': target grid import"', ': Minimum"': ': minimum"', ': Maximum"': ': maximum"',
    '"PV-Mindestwert gilt ab"': '"Solar minimum active from"', '"PV-Mindestwert gilt bis"': '"Solar minimum active until"',
    '"Letzter Befehl Ladeprioritätslimit"': '"Last command charge priority limit"',
    '"Letzter Befehl an Anker"': '"Last command to Anker"',
    '"Zielwert Netzbezug"': '"Target grid import"', '"Toleranz"': '"Tolerance"',
    '"Größte Erhöhung pro Schritt"': '"Largest increase per step"',
    '"Abstand zwischen Änderungen"': '"Time between changes"',
    '"Akku-Untergrenze"': '"Battery lower limit"', '"Wieder freigeben nach + Prozent"': '"Release after + percent"',
    '"Ladeprioritätslimit"': '"Charge priority limit"', '"Sonnenstrom durchleiten ab"': '"Pass solar power through from"',
    '"Einspeisen erst ab PV-Leistung"': '"Start feed-in at solar power"', '"Wieder aus unter PV-Leistung"': '"Stop below solar power"',
    '"Wartezeit vor dem Umschalten"': '"Delay before switching"', '"PV-Umschaltzähler"': '"Solar switching counter"',
    '"Letzter Sollwert"': '"Last setpoint"', '"Bei Akkusperre Sonnenstrom durchleiten"': '"Pass solar power through while battery is locked"',
    '"Akkusperre aktiv"': '"Battery lock active"', '"PV-Leistung reicht"': '"Solar power sufficient"',
    '"Ladeprioritätslimit übernommen"': '"Charge priority limit adopted"',
    '"PV-Mindestwert eingerichtet"': '"Solar minimum set up"',
    '"Automatik-Werte je Abschnitt eingerichtet"': '"Automatic values per section set up"',
    '"Einspeisung eingerichtet"': '"Feed-in set up"',
    '"Einspeisung: Startwerte setzen"': '"Feed-in: set default values"',
    '"Einspeisung: Automatik-Werte in alle Abschnitte kopieren"': '"Feed-in: copy automatic values to all sections"',
    '"Einspeisung: Startwerte PV-Mindestwert setzen"': '"Feed-in: set default values for solar minimum"',
    '"Einspeisung: Startwerte PV-Mindestwert beim ersten Start"': '"Feed-in: default values for solar minimum on first start"',
    '"Einspeisung: Automatik-Werte je Abschnitt beim ersten Start"': '"Feed-in: automatic values per section on first start"',
    '"Einspeisung: Startwerte beim ersten Start"': '"Feed-in: default values on first start"',
    # Status im Blueprint, die Karte erkennt beide Sprachen
    "'Anker nicht erreichbar, warte'": "'Anker not reachable, waiting'",
    "'Pause: Automation greift nicht ein'": "'Paused: automation does not interfere'",
    '"Nichts zu tun"': '"Nothing to do"',
    ": aus, wartet auf {{ pv_min | int }} W Sonne": ": off, waiting for {{ pv_min | int }} W of sun",
    ": aus, Akku{{": ": off, battery{{", "}} unter Untergrenze": "}} below lower limit",
    "%}, danach {{": "%}, then {{", "%}, nur Sonnenstrom{%": "%}, solar only{%", "'Shelly fehlt'": "'Shelly missing'", "'ohne Smartmeter'": "'no smart meter'",
    # Dashboard
    '"Leistung"': '"Power"', '"Beginn"': '"Start"', '"Art"': '"Type"',
    '"Leistung (bei festem Wert)"': '"Power (fixed value)"', '"Zielwert (bei Automatik)"': '"Target (automatic)"',
    '"Minimum (bei Automatik)"': '"Minimum (automatic)"', '"Maximum (bei Automatik)"': '"Maximum (automatic)"',
    "title: PV-Mindestwert": "title: Solar minimum", "title: Akku": "title: Battery",
    '"Einspeisen erst ab"': '"Start feed-in at"', '"Wieder aus unter"': '"Stop below"', '"Wartezeit"': '"Delay"',
    '"Gilt ab"': '"Active from"', '"Gilt bis"': '"Active until"', '"Untergrenze"': '"Lower limit"',
    '"Wieder freigeben nach +"': '"Release after +"',
    '"Bei Sperre Sonnenstrom durchleiten"': '"Pass solar power through while locked"', '"Durchleiten ab"': '"Pass through from"',
    "sensor.shelly_gesamtleistung       # ANPASSEN: Shelly Gesamtleistung, ohne Smartmeter weglassen": "sensor.shelly_total_active_power  # CHANGE: Shelly total power, omit without a smart meter",
    "sensor.solarbank_solarleistung       # ANPASSEN: Solarleistung": "sensor.solarbank_solar_power        # CHANGE: solar power",
    "sensor.solarbank_ladestand         # ANPASSEN: Ladestand": "sensor.solarbank_state_of_charge   # CHANGE: state of charge",
    "number.system_lastvorgabe       # ANPASSEN: Lastvorgabe": "number.system_load_preset       # CHANGE: system load preset",
    "switch.erlaube_leistungsabgabe # ANPASSEN: Schalter Leistungsabgabe": "switch.allow_power_export      # CHANGE: allow power export switch",
    "sensor.shelly_mini_leistung   # optional: gemessene Einspeisung": "sensor.shelly_mini_power      # optional: measured feed-in",
    "# de oder en, sonst wie Home Assistant": "# de or en, otherwise as in Home Assistant",
    "# haus, stadt, bungalow, gezeichnet oder eigenes": "# haus (house), stadt (city), bungalow, gezeichnet (drawn) or eigenes (own photo)",
    "/local/balkon.jpg           # nur bei bild: eigenes": "/local/balcony.jpg          # only with bild: eigenes",
}
MUSTER = re.compile("|".join(re.escape(k) for k in sorted(STELLEN, key=len, reverse=True)))

# Was übrig bleibt, wenn IDs und Variablen weg sind, darf nicht deutsch sein
DEUTSCH = re.compile(
    r"[äöüßÄÖÜ]|\b(der|die|das|und|oder|nicht|wird|werden|beim|für|mit|nach|von|nur|ein(e|er|en)?|"
    r"Einspeisung|Abschnitt|Leistung|Zeitplan|Automatik|Fester|Sonne|Startwerte|Wert|Werte|Akku|Netzbezug)\b"
)


def uebersetze(text: str) -> str:
    aus = []
    for z in text.split("\n"):
        rand, inhalt = re.match(r"(\s*)(.*)", z).groups()
        aus.append(rand + (ZEILEN.get(inhalt) or MUSTER.sub(lambda m: STELLEN[m[0]], inhalt)))
    return "\n".join(aus)


def reste(text: str) -> list[str]:
    """Kommentare, Namen, Beschreibungen und Texte ohne Übersetzung."""
    funde = []
    for nr, z in enumerate(text.split("\n"), 1):
        teile = re.findall(r"#.*$|(?:name|alias|title|label|description|option):\s*(.*)$|\"([^\"{}]*)\"|'([^'{}]*)'", z)
        ganze = [m[0] for m in re.finditer(r"#.*$|(?:alias|title|label|description):.*$|\"[^\"{}]*\"|'[^'{}]*'", z)]
        if teile and any(DEUTSCH.search(re.sub(r"\w*_\w*|\w+\.\w+", "", g)) for g in ganze):
            funde.append(f"{nr}: {z.strip()}")
    return funde


def pruefe() -> int:
    fehler = 0
    for quelle, ziel in DATEIEN.items():
        neu = uebersetze((ROOT / quelle).read_text(encoding="utf-8"))
        alt = ROOT / ziel
        if not alt.exists() or alt.read_text(encoding="utf-8") != neu:
            print(f"FEHLER {ziel} ist veraltet, bitte python tools/englisch.py ausführen")
            fehler += 1
        for r in reste(neu):
            print(f"FEHLER {ziel} nicht übersetzt, Zeile {r}")
            fehler += 1
    return fehler


if __name__ == "__main__":
    if "--pruefe" not in sys.argv:
        for quelle, ziel in DATEIEN.items():
            (ROOT / ziel).parent.mkdir(parents=True, exist_ok=True)
            (ROOT / ziel).write_text(uebersetze((ROOT / quelle).read_text(encoding="utf-8")), encoding="utf-8")
    sys.exit(pruefe() > 0)

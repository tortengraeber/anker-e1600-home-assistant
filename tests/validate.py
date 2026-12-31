"""Lädt Paket und Blueprint in Home Assistant und prüft die Regelung.

Geräte sind simuliert, die Uhr wird mit freezegun vorgestellt.
Mit dem Argument "en" wird die englische Fassung aus en/ geprüft.
"""

import asyncio
import datetime as D
import random
import re
import shutil
import sys
import tempfile
from pathlib import Path

import aiohasupervisor  # noqa: F401  vor freezegun laden
import freezegun
import homeassistant.util.dt as dt
from homeassistant import config as ha_config, loader
from homeassistant.config_entries import ConfigEntries
from homeassistant.core import HomeAssistant
from homeassistant.helpers import (
    area_registry,
    category_registry,
    condition,
    device_registry,
    entity,
    entity_registry,
    floor_registry,
    issue_registry,
    label_registry,
    restore_state,
    trigger,
)
from homeassistant.setup import async_setup_component

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import englisch  # noqa: E402

EN = "en" in sys.argv[1:]
BASIS = ROOT / "en" if EN else ROOT
WAHL = {"Aus": "Off", "Fester Wert": "Fixed value", "Zeitplan": "Schedule", "Automatik": "Automatic"}


def versionen() -> int:
    """Alle Dateien müssen dieselbe Versionsnummer tragen."""
    muster = {
        "www/einspeisung-card.js": r'VERSION = "([\d.]+)"',
        "packages/anker_einspeisung.yaml": r"# Version ([\d.]+)",
        "blueprints/automation/anker/anker_einspeisung.yaml": r"Version ([\d.]+)",
        "README.md": r"\*\*Version ([\d.]+)\*\*",
        "CHANGELOG.md": r"## ([\d.]+)",
        "README.en.md": r"\*\*Version ([\d.]+)\*\*",
        "CHANGELOG.en.md": r"## ([\d.]+)",
    }
    gefunden = {
        f: re.search(m, (ROOT / f).read_text(encoding="utf-8")).group(1)
        for f, m in muster.items()
    }
    print(gefunden)
    # Die Demo bringt ihre Symbole selbst mit, sie muss alle der Karte kennen
    karte = (ROOT / "www/einspeisung-card.js").read_text(encoding="utf-8")
    demo = (ROOT / "demo/index.html").read_text(encoding="utf-8")
    fehlt = [i for i in set(re.findall(r"mdi:([a-z0-9-]+)", karte)) if f'"{i}":' not in demo]
    if fehlt:
        print("Symbole fehlen in demo/index.html:", fehlt)
    # Jeder Text der Karte braucht eine englische Übersetzung
    tabelle = re.search(r"const EN = \{\n(.*?)\n\};", karte, re.S).group(1)
    kennt = set(re.findall(r'^  "([^"]+)": "', tabelle, re.M))
    ohne = set(re.findall(r'\b(?:t|T|_t)\(\s*"([^"]+)"', karte)) - kennt
    if ohne:
        print("Ohne Übersetzung in der Karte:", ohne)
    return (len(set(gefunden.values())) != 1) + bool(fehlt) + bool(ohne) + englisch.pruefe()


async def start(config_dir: str) -> HomeAssistant:
    hass = HomeAssistant(config_dir)
    loader.async_setup(hass)
    entity.async_setup(hass)
    hass.config_entries = ConfigEntries(hass, {})
    for registry in (
        area_registry,
        category_registry,
        device_registry,
        entity_registry,
        floor_registry,
        issue_registry,
        label_registry,
        restore_state,
    ):
        await registry.async_load(hass)
    await trigger.async_setup(hass)
    await condition.async_setup(hass)

    config = await ha_config.async_hass_config_yaml(hass)
    for domain in (
        "homeassistant",
        "input_number",
        "input_datetime",
        "input_select",
        "input_boolean",
        "input_text",
        "script",
        "automation",
    ):
        if not await async_setup_component(hass, domain, config):
            raise RuntimeError(f"{domain} konnte nicht geladen werden")
    await hass.async_block_till_done()
    return hass


SW, NU, NZ, AK, PV = "switch.sw", "number.nu", "sensor.nz", "sensor.ak", "sensor.pv"
bad = 0


async def run(fz, smartmeter=True):
    global bad
    tmp = Path(tempfile.mkdtemp())
    for f in ("packages", "blueprints"):
        shutil.copytree(BASIS / f, tmp / f)
    b = tmp / "blueprints/automation/anker/anker_einspeisung.yaml"
    b.write_text(b.read_text().replace("seconds: 5", "milliseconds: 1"))
    (tmp / "configuration.yaml").write_text("""homeassistant:
  time_zone: Europe/Vienna
  packages: !include_dir_named packages
automation t:
  - id: t
    alias: E
    use_blueprint:
      path: anker/anker_einspeisung.yaml
      input: {netz_sensor: sensor.nz, akku_sensor: sensor.ak, pv_sensor: sensor.pv, abgabe_schalter: switch.sw, vorgabe: number.nu, ladeprio_nummer: number.lp}
""")
    if not smartmeter:
        c = tmp / "configuration.yaml"
        c.write_text(c.read_text().replace("netz_sensor: sensor.nz, ", ""))
    h = await start(str(tmp))
    st = h.states
    calls = []
    reject = [False]

    limits = []

    async def setn(c):
        if c.data["entity_id"] in ("number.lp", ["number.lp"]):
            limits.append(c.data["value"])
            st.async_set("number.lp", str(c.data["value"]))
            return
        calls.append(("W", c.data["value"]))
        (reject[0] or st.async_set(NU, str(c.data["value"]), {"min": 100, "max": 800}))

    async def on(c):
        calls.append("ein")
        st.async_set(SW, "on")

    async def off(c):
        calls.append("aus")
        st.async_set(SW, "off")

    h.services.async_register("number", "set_value", setn)
    h.services.async_register("switch", "turn_on", on)
    h.services.async_register("switch", "turn_off", off)

    def world(nz=0, ak=50, pv=0):
        st.async_set(NZ, str(nz))
        st.async_set(AK, str(ak))
        st.async_set(PV, str(pv))

    world()
    st.async_set(SW, "off")
    st.async_set(NU, "100", {"min": 100, "max": 800})
    await h.async_start()
    await h.async_block_till_done()
    P = "einspeisung_"
    print({s.entity_id: s.state for s in st.async_all() if P in s.entity_id})

    async def settle():
        for _ in range(6):
            await asyncio.sleep(0.004)
            await h.async_block_till_done()

    async def tick(sec=60):
        fz.tick(D.timedelta(seconds=sec))
        await h.services.async_call(
            "automation", "trigger", {"entity_id": "automation.e"}, blocking=True
        )
        await settle()

    async def num(k, v):
        await h.services.async_call(
            "input_number",
            "set_value",
            {"entity_id": "input_number." + P + k, "value": v},
            blocking=True,
        )
        await settle()

    async def sel(k, v):
        await h.services.async_call(
            "input_select",
            "select_option",
            {"entity_id": "input_select." + P + k, "option": WAHL.get(v, v) if EN else v},
            blocking=True,
        )
        await settle()

    S_ = lambda: st.get("input_text." + P + "status").state

    def ck(n, exp, got=None):
        global bad
        got = list(calls) if got is None else got
        ok = got == exp
        bad += not ok
        print(
            "OK    " if ok else "FEHLER",
            n,
            got,
            "" if ok else f"erwartet {exp}",
            "|",
            S_(),
        )
        calls.clear()

    async def until(hh, mm):
        l = dt.now()
        t = l.replace(hour=hh, minute=mm, second=0)
        t += D.timedelta(days=t <= l)
        fz.move_to(t.astimezone(D.timezone.utc))
        world(*[float(st.get(x).state) for x in (NZ, AK, PV)])

    if not smartmeter:
        feed = lambda: int(float(st.get(NU).state)) if st.get(SW).state == "on" else 0
        await num("pv_min", 0)
        await sel("modus", "Fester Wert")
        await tick()
        ck("Ohne Smartmeter: Fester Wert", 200, feed())
        await sel("modus", "Zeitplan")
        await sel("art_2", "Fester Wert")
        await until(10, 0)
        await tick(300)
        ck("Ohne Smartmeter: Zeitplan", 150, feed())
        world(900, 60, 300)
        await sel("modus", "Automatik")
        for _ in range(3):
            await tick(300)
        ck("Ohne Smartmeter: Automatik gibt Minimum", 100, feed())
        ck("Status nennt den Grund", True, S_().endswith("no smart meter" if EN else "ohne Smartmeter"))
        world(900, 10, 0)
        await tick(600)
        ck("Ohne Smartmeter: Akkuschutz", 0, feed())
        await h.async_stop(force=True)
        return

    print(
        "PV-Start",
        [
            st.get("input_number." + P + k).state
            for k in ("pv_min", "pv_aus", "pv_dauer")
        ],
        st.get("input_datetime." + P + "pv_von").state,
        st.get("input_datetime." + P + "pv_bis").state,
    )
    await num("pv_min", 0)
    await tick()
    ck("Pause greift nicht ein", [])
    await num("fest", 200)
    await sel("modus", "Fester Wert")
    await tick()
    ck("Fester Wert 200", ["ein", ("W", 200)])
    for _ in range(15):
        await tick()
    ck("kein erneutes Senden", [])
    await num("fest", 150)
    ck("Senken sofort", [("W", 150)])
    await num("fest", 300)
    ck("Erhöhen wartet", [])
    await tick()
    ck("Erhöhen nach 1 min", [("W", 300)])
    await num("fest", 50)
    ck("unter 100 -> 100", [("W", 100)])
    await num("fest", 0)
    ck("0 W -> aus", ["aus"])
    await num("fest", 200)
    await tick()
    calls.clear()
    # Rückmeldung bleibt aus -> kein Dauerfeuer
    reject[0] = True
    await num("fest", 250)
    for _ in range(25):
        await tick()
    ck("Anker übernimmt Wert nicht: 25 min", [("W", 250)] * 3)
    reject[0] = False
    await num("fest", 200)
    await tick()
    calls.clear()
    # Akku
    world(0, 15, 0)
    await tick(300)
    ck("Akkusperre", ["aus"])
    world(0, 18, 0)
    await tick(600)
    ck("Hysterese hält", [])
    world(0, 18, 220)
    await tick(600)
    ck("Durchleiten 200", ["ein"])
    world(0, 18, 137)
    await tick(300)
    ck("Durchleiten folgt Sonne", [("W", 130)])
    world(0, 18, 60)
    await tick(300)
    ck("Sonne weg", ["aus"])
    world(0, 20, 60)
    await tick(300)
    ck("Freigabe bei 20 %", ["ein", ("W", 200)])
    st.async_set(AK, "unavailable")
    await tick(300)
    ck("Ladestand fehlt", [])
    world()
    # Zeitplan
    await sel("modus", "Zeitplan")
    await sel("art_2", "Aus")
    for (hh, mm), n in {
        (6, 0): 200,
        (8, 55): 200,
        (9, 0): 0,
        (17, 0): 250,
        (22, 0): 100,
        (3, 0): 100,
    }.items():
        await until(hh, mm)
        await tick(1)
        await tick(59)
        ck(
            f"Zeitplan {hh}:{mm:02}",
            n,
            int(float(st.get(NU).state)) if st.get(SW).state == "on" else 0,
        )
    # PV-Mindestwert
    f = lambda: int(float(st.get(NU).state)) if st.get(SW).state == "on" else 0
    await sel("modus", "Fester Wert")
    await num("fest", 200)
    await until(12, 0)
    world(0, 60, 0)
    await tick()
    await num("pv_min", 150)
    ck("PV 0: sofort aus", 0, f())
    world(0, 60, 160)
    seq = []
    for _ in range(3):
        await tick()
        seq.append(f())
    ck("1 min: PV 160 ein", [0, 200, 200], seq)
    world(0, 60, 20)
    seq = []
    for _ in range(3):
        await tick()
        seq.append(f())
    ck("1 min: PV 20 aus", [200, 0, 0], seq)
    await num("pv_dauer", 3)
    world(0, 60, 160)
    seq = []
    for _ in range(5):
        await tick()
        seq.append(f())
    ck("PV 160: ein nach 3 min", [0, 0, 0, 200, 200], seq)
    world(0, 60, 90)
    for _ in range(8):
        await tick()
    ck("PV 90: bleibt ein", 200, f())
    world(0, 60, 20)
    await tick()
    await tick()
    world(0, 60, 90)
    await tick()
    world(0, 60, 20)
    await tick()
    await tick()
    ck("kurze Wolken: bleibt ein", 200, f())
    for _ in range(3):
        await tick()
    ck("PV 20: aus nach 3 min", 0, f())
    world(0, 60, 100)
    for _ in range(8):
        await tick()
    ck("PV 100: bleibt aus", 0, f())
    await until(19, 0)
    world(0, 60, 0)
    await tick(1)
    await tick()
    ck("19 Uhr: Akku speist ein", 200, f())
    await until(8, 0)
    await tick(1)
    await tick()
    ck("8 Uhr ohne Sonne: aus", 0, f())
    st.async_set(PV, "unavailable")
    await tick()
    ck("PV fehlt: Zustand bleibt", 0, f())
    await sel("modus", "Automatik")
    world(400, 60, 0)
    await tick(300)
    ck("gilt auch in Automatik", 0, f())
    world(0, 60, 0)
    await num("pv_min", 0)
    await tick()
    ck("0 W: Prüfung aus", 100, f())
    # Automatik
    await sel("art_2", "Automatik")
    await sel("modus", "Automatik")
    await tick(600)
    calls.clear()
    st.async_set(NU, "200", {"min": 100, "max": 800})
    st.async_set(SW, "on")
    for nm, g, e in [
        ("Bezug 330", 330, 300),
        ("Einspeisung -200", -200, 100),
        ("Toleranz", 45, 100),
    ]:
        world(g)
        await tick(300)
        ck("Automatik " + nm, e, int(float(st.get(NU).state)))
    calls.clear()
    world(300)
    await tick(300)
    world(300)
    await tick(60)
    ck("Abstand 2 min eingehalten", [("W", 200)])
    st.async_set(NU, "780", {"min": 100, "max": 800})
    world(500)
    await tick(300)
    ck("Maximum", [("W", 800)])
    st.async_set(NZ, "unavailable", timestamp=dt.now().timestamp())
    await tick(130)
    ck("Shelly kurz weg: halten", [])
    await tick(400)
    ck("Shelly lange weg: Minimum", [("W", 100)])
    st.async_set(SW, "unavailable")
    await tick(300)
    ck("Anker offline", [])
    st.async_set(SW, "on")
    # Eigene Automatik-Werte je Abschnitt
    feed = lambda: int(float(st.get(NU).state))
    await num("ziel", 40)
    await num("max", 700)
    await h.services.async_call(
        "script", "einspeisung_abschnitt_startwerte", blocking=True
    )
    await settle()
    ck(
        "Werte in Abschnitte kopiert",
        ["40.0", "100.0", "700.0"] * 4,
        [
            st.get(f"input_number.{P}{k}_{i}").state
            for i in range(1, 5)
            for k in ("ziel", "min", "max")
        ],
    )
    await num("ziel", 30)
    await num("max", 800)
    for i, (ziel, lo, hi) in enumerate([(0, 100, 300), (100, 100, 800)], 2):
        await num(f"ziel_{i}", ziel)
        await num(f"min_{i}", lo)
        await num(f"max_{i}", hi)
        await sel(f"art_{i}", "Automatik")
    await num("schritt", 800)
    world(400, 60, 300)
    await sel("modus", "Zeitplan")
    for stunde, soll in ((10, 300), (18, 700)):
        await until(stunde, 0)
        st.async_set(NU, "400", {"min": 100, "max": 800})
        world(400, 60, 300)
        await tick(300)
        ck(f"Automatik-Abschnitt {stunde} Uhr", soll, feed())
    st.async_set(NU, "400", {"min": 100, "max": 800})
    await sel("modus", "Automatik")
    world(400, 60, 300)
    await tick(300)
    ck("Betriebsart Automatik mit eigenen Werten", 770, feed())
    await num("schritt", 100)
    calls.clear()
    # Ladeprioritätslimit
    LH = f"input_number.{P}ladeprio"
    ck("Limit fehlt: nichts gesendet", [], limits)
    limits.clear()
    await sel("modus", "Pause")
    st.async_set("number.lp", "50")
    await tick()
    ck("Limit von Anker übernommen", ("50.0", []), (st.get(LH).state, limits))
    st.async_set("number.lp", "80")
    await tick(700)
    ck("Pause: Limit bleibt unberührt", [], limits)
    await sel("modus", "Automatik")
    await tick(700)
    ck("Abweichung wird korrigiert", [50.0], limits)
    await num("ladeprio", 70)
    await settle()
    ck("Änderung im Dashboard sofort", [50.0, 70.0], limits)
    st.async_set("number.lp", "20")
    for _ in range(5):
        await tick()
    ck("höchstens alle 10 min", [50.0, 70.0], limits)
    await tick(400)
    ck("danach erneut", [50.0, 70.0, 70.0], limits)
    calls.clear()
    await sel("modus", "Aus")
    ck("Aus", ["aus"])
    # Tag mit wechselnder Last, 1-min-Schritte, Anker reagiert im nächsten Schritt
    await sel("modus", "Automatik")
    random.seed(1)
    imp = exp = 0
    n = 0
    out = 0
    ch = 0
    hist = []
    for m in range(720):
        load = (
            180
            + (120 if (m // 17) % 2 else 0)
            + (900 if m % 97 < 4 else 0)
            + random.randint(-15, 15)
        )
        world(load - out, 60, 300)
        calls.clear()
        await tick(60)
        ch += len(calls)
        g = load - out
        imp += max(g, 0) / 60
        exp += max(-g, 0) / 60
        hist.append(out)
        out = float(st.get(NU).state) if st.get(SW).state == "on" else 0
    print("12 h: Bezug %.0f Wh, Einspeisung %.0f Wh, Befehle %d" % (imp, exp, ch))
    print(hist[:80])
    await h.async_stop(force=True)


print("Versionen")
bad += versionen()
with freezegun.freeze_time("2026-12-28 11:00:00", ignore=["asyncio"]) as fz:
    asyncio.run(run(fz))
    asyncio.run(run(fz, smartmeter=False))
print("Fehler:", bad)
sys.exit(bad > 0)

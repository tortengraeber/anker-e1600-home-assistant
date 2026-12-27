"""Lädt Paket und Blueprints in Home Assistant und prüft die Regelung."""

import asyncio
import shutil
import sys
import tempfile
from pathlib import Path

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
SWITCH = "switch.anker_leistungsabgabe"
GRID = "sensor.shelly_leistung"
FEED = "number.anker_einspeisevorgabe"

# Name, Netzleistung, aktuelle Vorgabe, Schalter, erwarteter Befehl
CASES = [
    ("Netzbezug zu hoch", "300", "200", "on", 250),
    ("Einspeisung zu hoch", "-200", "400", "on", 350),
    ("Im Toleranzband", "40", "200", "on", None),
    ("Kleine Abweichung, kein Pendeln", "51", "200", "on", 220),
    ("Über Maximum", "30", "900", "on", 800),
    ("Smartmeter fehlt", "unavailable", "400", "on", None),
    ("Anker-Wert fehlt", "300", "unavailable", "on", None),
    ("Abgabe ausgeschaltet", "300", "200", "off", None),
]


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
        "script",
        "automation",
    ):
        if not await async_setup_component(hass, domain, config):
            raise RuntimeError(f"{domain} konnte nicht geladen werden")
    await hass.async_block_till_done()
    return hass


async def main() -> int:
    errors = 0
    with tempfile.TemporaryDirectory() as tmp:
        for folder in ("packages", "blueprints"):
            shutil.copytree(ROOT / folder, Path(tmp) / folder)
        (Path(tmp) / "configuration.yaml").write_text(
            "homeassistant:\n  packages: !include_dir_named packages\n",
            encoding="utf-8",
        )
        hass = await start(tmp)

        automations = hass.states.async_all("automation")
        ok = len(automations) == 3 and all(s.state == "on" for s in automations)
        print("OK    " if ok else "FEHLER", "3 Automationen geladen")
        errors += not ok

        calls = []

        async def set_value(call):
            calls.append(call.data["value"])

        hass.services.async_register("number", "set_value", set_value)
        await hass.services.async_call(
            "script", "minimaleinspeisung_startwerte", blocking=True
        )
        await hass.async_block_till_done()

        for name, grid, feed, switch, expected in CASES:
            calls.clear()
            hass.states.async_set(SWITCH, switch)
            hass.states.async_set(GRID, grid)
            hass.states.async_set(FEED, feed)
            await hass.services.async_call(
                "automation",
                "trigger",
                {"entity_id": "automation.anker_e1600_minimaleinspeisung"},
                blocking=True,
            )
            await hass.async_block_till_done()
            ok = calls == ([] if expected is None else [expected])
            print("OK    " if ok else "FEHLER", name, calls)
            errors += not ok

        await hass.async_stop(force=True)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))

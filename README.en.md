# Anker E1600 – feed-in control for Home Assistant

[Deutsch](README.md) · **English**

**Version 2.8.0** · [Changes](CHANGELOG.en.md) · [MIT licence](LICENSE)

Controls the feed-in of a balcony solar system with an Anker Solarbank E1600, an
MI80 inverter and, if available, a Shelly Pro 3EM. You set all values in the user interface, if
you like with a dedicated graphical dashboard card.

**[▶ Try the demo](https://tortengraeber.github.io/anker-e1600-home-assistant/demo/?lang=en)**
– usable in the browser, with invented readings.

| Day, schedule | Evening, waiting for sun | Night, dark theme |
|---|---|---|
| ![Card during the day with schedule](docs/bilder/en/karte-tag.png) | ![Card in the evening, feed-in waits for sun](docs/bilder/en/karte-abend.png) | ![Card at night with dark theme](docs/bilder/en/karte-nacht.png) |

| Detached house | City apartment | Bungalow |
|---|---|---|
| ![Detached house](docs/bilder/szene-haus.png) | ![City apartment in the evening](docs/bilder/szene-stadt.png) | ![Bungalow at night](docs/bilder/szene-bungalow.png) |

| Setting values with the wheel | Confirmation before switching | Explanation of every item |
|---|---|---|
| ![Wheel for the target grid import](docs/bilder/en/karte-rad.png) | ![Confirmation when changing the mode](docs/bilder/en/karte-rueckfrage.png) | ![Explanation of pass-through](docs/bilder/en/karte-info.png) |

![Card on a wide screen](docs/bilder/en/karte-breit.png)

*Images with invented readings. The scenes are 3D renderings, not photos.*

## Features

- Fixed value, schedule with four sections, or automatic mode based on a smart meter
- Separate target, minimum and maximum for every automatic section
- Solar minimum with two thresholds, delay and time window
- Charge priority limit of the Solarbank can be set
- Battery protection with a lower limit, optionally passing solar power through
- Minimum intervals to protect the Anker cloud and the battery
- Card with energy flow, day timeline, light and dark theme
- Set values with a wheel, move limits directly on the bars
- Short explanation of every item behind an i symbol
- Confirmation against accidental switching while scrolling
- Card in German and English, following the language of Home Assistant

## Contents of the package

| File | Purpose | Destination |
|---|---|---|
| `en/packages/anker_einspeisung.yaml` | all helpers and default values | `/config/packages/` |
| `en/blueprints/automation/anker/anker_einspeisung.yaml` | the control logic | `/config/blueprints/automation/anker/` |
| `www/einspeisung-card.js` | the graphical dashboard card | `/config/www/` |
| `www/einspeisung/` | images for the card | `/config/www/einspeisung/` |
| `en/dashboard_card.yaml` | code for adding the graphical card | paste into the dashboard |
| `en/dashboard_simple.yaml` | alternative with standard cards, no graphics | only if needed |

The English files have the same names as the German ones and replace them. Entity
IDs such as `input_number.einspeisung_fest` and the options in the card code stay
German in both languages. Always use package and blueprint in the same language.

## Requirements

- Home Assistant 2025.5 or newer
- “Anker Solix” integration (HACS) with the Solarbank E1600 set up
- Shelly Pro 3EM set up in Home Assistant, only needed for the automatic mode, see
  [Without a smart meter](#without-a-smart-meter)
- Access to the `/config` folder, for example with “File editor”,
  “Studio Code Server” or “Samba share”
- In the Anker app, the schedule of the Solarbank has **at least two time
  slots**. With only one it can get stuck at 0 W.

## Installation

The old version (Leistungsabgabe, Minimaleinspeisung, Mindestladung) can stay
installed. It just must not control the Solarbank at the same time, see step 7.

**1. Create a backup**
Settings > System > Backups.

**2. Check names**
Settings > Devices & services > Helpers, search for “einspeisung”. Rename your own
helpers whose entity ID starts with `einspeisung_` first. Helpers with
`minimaleinspeisung_` do no harm.

**3. Copy the files**
Download via “Code” > “Download ZIP” at the top and unpack. Copy the folders
`packages` and `blueprints` **from the `en` folder** and the folder `www` to
`/config`. Merge existing folders, do not replace them.

**4. Enable packages**
Your `configuration.yaml` must contain:

```yaml
homeassistant:
  packages: !include_dir_named packages
```

If the line is already there, change nothing. If `homeassistant:` already exists,
only add the `packages` line below it.

**5. Check and restart**
Developer tools > YAML > Check configuration. Then restart Home Assistant
completely, reloading is not enough. The default values are set once, and the mode
is “Pause”.

**6. Create the automation**
Settings > Automations & scenes > Blueprints > “Anker E1600 feed-in” > Create
automation. Select these entities and save:

| Field | Select |
|---|---|
| Shelly Pro 3EM total power (optional) | sum of all three phases, not a single one. Leave empty without a smart meter |
| Anker state of charge | state of charge of the Solarbank in % |
| Anker solar power | solar power of the Solarbank in W |
| Allow power export switch | “Allow power export” |
| System load preset | “System load preset” |
| Charge priority limit (optional) | “Charge priority limit” of the Solarbank |

The Shelly must show **positive** values for grid import and **negative** values
for feed-in.

**7. Disable old automations**
Switch off Leistungsabgabe, Minimaleinspeisung and Mindestladung under Settings >
Automations & scenes. Also any other automation that changes the same switch or the
same preset.

**8. Set up the dashboard card**
1. Turn on “Advanced mode” in your profile (click your name at the bottom left) if
   the next menu item is missing.
2. Settings > Dashboards > three-dot menu > Resources > Add resource.
   URL: `/local/einspeisung-card.js?v=2.8.0`, type: JavaScript module.
3. Reload the browser or app.
4. Dashboard > Edit > Add card > “Anker E1600 feed-in”. Select the same first five
   entities as in step 6 and save.

If the card is missing from the list: choose the “Manual” card, paste the contents
of `en/dashboard_card.yaml` and replace the five entities there.

**Wide layout on a computer or tablet**

From a width of about 640 pixels the card shows two columns. In a normal view, Home
Assistant often gives it only one narrow column. The easiest way is a view of its
own: Dashboard > Edit > “+” next to the views > view type “Panel (single card)”,
then add only this card. On a phone it stays narrow.

**9. Test**
1. During the day with less than 150 W of sun, the feed-in waits. For testing, set
   “Start feed-in at” to 0 W for a moment.
2. Choose the mode “Fixed value” with 200 W.
3. After 1 to 2 minutes, check in the Anker app whether 200 W arrive.
4. Set “Start feed-in at” back and choose Schedule or Automatic.

## The dashboard card

- **Language:** follows Home Assistant. In the card editor you can fix it under
  “Language”.
- **Choosing an image:** in the card editor under “Image”. You can choose detached
  house, city apartment, bungalow (each for day, evening and night), the drawn scene
  or your own photo. If the image files are missing, the drawn scene appears.
- **Own photo:** copy the file to `/config/www/`, choose “Own photo” and enter the
  address, for example `/local/balcony.jpg`. Landscape format, ideally 3:1. It is
  darkened in the evening and at night, the energy flow is not shown on it.
- **Image:** The dots show where power flows, faster with more power. Sky and sun
  follow the time of day, the battery level follows the state of charge.
- **Measured feed-in (optional):** If a separate meter measures the inverter, for
  example a Shelly Mini Gen3 with power metering, select its power in the card
  editor under “Measured feed-in”. The large number then shows the measured value
  with the setpoint below. The sign does not matter, values below 5 W count as 0.
  The measurement is only displayed, it is not used for the regulation.
- **House:** is calculated from grid power plus feed-in. Without a measurement the
  setpoint counts, so the value can be off for a moment after changes.
- **Mode:** Fixed = Fixed value, Plan = Schedule, Auto = Automatic.
- **Changing the mode:** Tap and confirm. This also applies to the type of a section
  and the pass-through switch.
- **Plan:** Tap a section in the timeline or via its time and change it below. The
  vertical line is the current time, the orange bar the period in which the solar
  minimum applies.
- **Explanations:** The small i next to an item shows what it does.
- **Changing values:** Tap the value and turn the wheel: swipe, or on a computer use
  the mouse wheel, drag or arrow keys. “Done” or a tap outside applies the value,
  “Cancel” discards it.
- **Solar minimum and battery protection:** Move the lines on the bars and confirm.
  For the solar minimum, the left one is “Stop below”, the right one “Start feed-in
  at”.
- **More values:** behind “Adjust” and “Fine tuning”.

## Modes

| Mode | Effect |
|---|---|
| Pause | the automation does not interfere |
| Off | power export is switched off |
| Fixed value | feeds in the configured value |
| Schedule | four sections, each with start and type (Fixed value, Automatic, Off) |
| Automatic | regulates to the target grid import based on the Shelly |

A section applies until the next one starts, also past midnight. If you need fewer
than four, give two sections the same values.

A section with Automatic has its own target, minimum and maximum. They are
independent of those of the Automatic mode. Tolerance, largest increase and time
between changes apply to all of them.

Solar minimum and battery lower limit apply to all three kinds of feed-in.

### Without a smart meter

Fixed value, schedule with fixed values, solar minimum and battery protection work
without a smart meter. Only the automatic mode needs one. Leave the field empty in the
blueprint and in the card. The card then hides “Auto”, “House” and “Grid import”.

Section 2 of the schedule is set to Automatic after the setup. Without a smart meter
it only feeds in its minimum, so change it to “Fixed value”. Instead of the Shelly,
any meter works that provides the total grid import in watts to Home Assistant.

## Settings and default values

Everything can be set in the dashboard and is kept after a restart.

| Setting | Default | Meaning |
|---|---|---|
| **Fixed value** | 200 W | power in this mode |
| **Schedule** | | |
| Section 1 | 06:00, 200 W | |
| Section 2 | 09:00, Automatic | |
| Section 3 | 17:00, 250 W | |
| Section 4 | 22:00, 100 W | |
| Automatic per section | 30 / 100 / 800 W | target / minimum / maximum |
| **Automatic** | | |
| Target grid import | 30 W | how much should come from the grid, 0 to 500 W |
| Minimum / maximum | 100 / 800 W | limits of the feed-in |
| Tolerance | 20 W | smaller deviations change nothing |
| Largest increase per step | 100 W | decreases are applied in full at once |
| Time between changes | 2 min | protects the Anker cloud and the battery |
| **Solar minimum** | | |
| Start feed-in at | 150 W | 0 W turns the check off |
| Stop below | 50 W | |
| Delay | 1 min | increase it if it switches too often |
| Active from / until | 08:00 / 19:00 | same times: around the clock |
| **Battery** | | |
| Lower limit | 15 % | the battery is not discharged below this |
| Release after + | 5 % | so again from 20 % |
| Charge priority limit | value from Anker | charging has priority up to this level |
| Pass solar power through below the limit | on | delivers at most what the sun supplies |
| Pass through from | 150 W | |

The script “Feed-in: copy automatic values to all sections” copies the values of the
Automatic mode to all four sections.

The script “Feed-in: set default values” resets everything and switches to “Pause”.

### Charge priority limit

The Solarbank evaluates this setting itself. Below the limit it may deliver less
than requested. The first value is adopted from Anker, after that the value from the
dashboard applies: changes in the Anker app are overwritten after about 10 minutes
at the latest, except in the “Pause” mode. Without a selected entity the limit is
left alone.

Outside the period for the solar minimum, the battery feeds in even without sun,
down to its lower limit.

## Limits of the Solarbank

- **At least 100 W:** The E1600 cannot do less. Values from 10 to 90 W are raised to
  100 W, 0 W switches the output off.
- **Slow:** Commands go through the Anker cloud and only take effect after about 1 to
  2 minutes. Short loads such as kettles are not compensated, exact zero feed-in is
  not possible.

## Troubleshooting

| Message or problem | Cause and solution |
|---|---|
| “Paused: automation does not interfere” | change the mode |
| “waiting for … W of sun” | solar minimum not reached |
| “battery … below lower limit” | the battery charges up to the release level first |
| “…, then … W” | the change comes after the minimum interval |
| “Shelly missing” | the value is kept for 5 minutes, then the minimum applies |
| “no smart meter” | Automatic is selected, but no smart meter is set. The minimum applies |
| “Anker not reachable, waiting” | check the “Anker Solix” integration |
| Status stays empty | the automation from step 6 is missing or disabled |
| Dashboard reports “Entity not found” | package not loaded, check steps 3 to 5 |
| “Custom element doesn't exist: einspeisung-card” | check the resource from step 8, clear the browser cache, restart the app |
| `www` newly created, card does not load | restart Home Assistant once |
| Card shows only the drawn scene | check the folder `/config/www/einspeisung/` with nine images, then reload |
| Card stays narrow on a computer | use the panel view, see step 8 |
| Blueprint is missing from the list | check the location, restart |
| Automation always stays in “Pause” status | package and blueprint are in different languages |
| Entities end in `_2` | name conflict, see step 2 |
| Automatic mode regulates in the wrong direction | check the sign of the Shelly |
| The value keeps jumping back and forth | an old automation is still active, step 7 |
| Anker does not accept a value | it is sent again every 10 minutes; check the schedule in the app |

## Back to the old version

Set the mode to “Pause” and switch the three old automations on.

## Updating

Replace all files, adjust the version number after `?v=` in the resource and restart
Home Assistant. Your own values are kept.

**Switching from German to English:** Replace package and blueprint with the ones
from the `en` folder and restart. The options have different names, so the mode goes
to “Pause” and the type of the four sections has to be chosen again once. All numbers
and times are kept, and so is your automation.

## Uninstalling

1. Delete the automation, dashboard card and resource.
2. Delete `/config/www/einspeisung-card.js`, the folder `/config/www/einspeisung/`,
   `/config/packages/anker_einspeisung.yaml` and
   `/config/blueprints/automation/anker/anker_einspeisung.yaml`.
3. Restart Home Assistant.

You remove the old version the same way via `/config/packages/anker_e1600.yaml` and
its three blueprints. It is kept for reference in the folder [`v1`](v1), in German
only.

## Tests

On every push, GitHub Actions loads everything into Home Assistant and checks the
control rules with simulated devices, in both languages. Locally (Python 3.13):

```bash
pip install -r tests/requirements.txt
python tests/validate.py
python tests/validate.py en
```

The files in `en` are generated from the German ones with `python tools/englisch.py`.

## Note

Tested with Home Assistant 2026.2.3 and simulated devices, not on real hardware.
Please keep an eye on it during the first days. Use at your own risk, no affiliation
with Anker, Shelly or Home Assistant. Licence: [MIT](LICENSE).

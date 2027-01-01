# Changelog

[Deutsch](CHANGELOG.md)

## 2.8.2 – 2027-01-01

- Card: the status now has the same colour as the large number, the setpoint is grey
- Package and blueprint are unchanged except for the version number.

## 2.8.1 – 2027-01-01

- Card: the battery in the image is now orange while it is locked and only red at 10 %
  or less
- Package and blueprint are unchanged except for the version number.

## 2.8.0 – 2027-01-01

- Card: small i symbol next to every item, a tap shows a short explanation
- Package and blueprint are unchanged except for the version number.

## 2.7.0 – 2026-12-31

- The smart meter is optional. Without one, fixed value, schedule with fixed values,
  solar minimum and battery protection work. Automatic then only feeds in its minimum.
- Card: without a smart meter, “Auto”, “House” and “Grid import” are hidden
- Demo: the smart meter can be switched off
- The package is unchanged except for the version number.

## 2.6.0 – 2026-12-31

- Card in German and English, follows the language of Home Assistant
- Package, blueprint and dashboard files also in English in the folder `en`
- English instructions and changelog, demo with language selection
- Fixed: `dashboard_einfach.yaml` could not be pasted (missing quotes in a title)
- The German package and blueprint are unchanged except for the version number.

## 2.5.0 – 2026-12-31

- Card: numbers are set with a wheel instead of plus, minus and keyboard input
- Card: “Start feed-in at”, “Stop below” and the battery lower limit can be moved
  directly on the bars, with confirmation
- Card: confirmation before changing the mode, the type of a section and the switch
  “Pass solar power through below the limit”
- Card: the page no longer jumps up on iPhone and iPad while scrolling
- Package: target grid import from 0 to 500 W in steps of 10 W (previously from
  -200 W in steps of 5 W). A stored negative value becomes 0 W on restart.
- The blueprint is unchanged except for the version number.

## 2.4.0 – 2026-12-29

- Card: realistic images to choose from (detached house, city apartment, bungalow),
  each for day, evening and night. The drawn scene can still be chosen.
- Card: your own photo as the image
- New folder `www/einspeisung` with the images, created with `tools/szenen`
- Package and blueprint are unchanged except for the version number.

## 2.3.1 – 2026-12-29

- Card: status and setpoint are level with the large watt number
- Package and blueprint are unchanged except for the version number.

## 2.3.0 – 2026-12-29

- Card: measured feed-in as an optional entity, for example from a Shelly Mini Gen3.
  Setpoint and measured value are shown separately, the house consumption is
  calculated from the measured value.
- Package and blueprint are unchanged except for the version number.

## 2.2.0 – 2026-12-28

- Charge priority limit can be set again (missing since 2.0.0). Select the entity in
  the automation. The current value is adopted from Anker.

## 2.1.0 – 2026-12-28

- Schedule: every automatic section has its own target, minimum and maximum. The
  previous shared values are adopted when updating.
- New script that copies the automatic values to all sections

## 2.0.0 – 2026-12-28

Rebuilt: one blueprint instead of three. Version 1 is in the folder `v1` and can stay
installed, but must not control the Solarbank at the same time.

### New
- Modes Pause, Off, Fixed value, Schedule and Automatic
- Schedule with four sections, each with a fixed value, Automatic or Off
- Solar minimum with two thresholds, delay and time window
- Battery protection around the clock, with solar power passed through
- Automatic mode averages six Shelly values and compensates deviations completely
- Minimum intervals between commands, no constant resending if a value is not accepted
- Graphical dashboard card `einspeisung-card`
- Devices are selected in the user interface, no YAML editing

### Changed
- Requires Home Assistant 2025.5 or newer
- The charge priority limit is no longer set

## 1.0.0 – 2026-12-27

### Minimaleinspeisung v7
- Readings are only taken after the 10-second pause
- Stops if switched off during the pause
- No change if sensors are unavailable
- No more oscillation: a change is at most as large as the deviation
- The maximum power is always respected
- The end time is exclusive, start = end turns the window off
- Commands only when the value has changed

### Leistungsabgabe v8
- The 5-minute check respects the configured waiting times
- The charge priority limit is only sent if it differs

### Mindestladung v7
- Adjustable hysteresis for switching back on
- Default times follow on from Leistungsabgabe (19:00–08:00)

### Package
- All helpers, a script for default values and three automations in one file

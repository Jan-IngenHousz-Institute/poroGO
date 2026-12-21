# poroGO

Leaf porometer with an optical CO2 readout. A leaf is clamped in a small chamber, and a piezo pump flushes the chamber
with room air. When the pump stops, the chamber is closed: transpiration raises the humidity, and photosynthesis lowers
CO2 (in the dark, respiration raises it). poroGO measures both changes.

- **RH and T:** BME280 sensor.
- **CO2:** read optically from a CO2-sensitive dye film with an AS7341 spectrometer and LED, using the same principle as
  the CO2Dot project. The board has no CO2 sensor chip.
- **Controller:** ESP32-C3 (ESP8685), USB serial at 115200 baud, one JSON line per command.

This describes the v1 board and its firmware. The v2 hardware (two boards, one per leaf side, ESP32-S3, battery,
rev A, December 2026) is in [kiCAD/poroGO_v2](kiCAD/poroGO_v2/README.md). Its firmware is not written yet.

An overview of this repository as a PDF: [docs/poroGO-repository-guide.pdf](docs/poroGO-repository-guide.pdf).

## Folder map

| Folder | Contents |
|---|---|
| `firmware/` | PlatformIO project for the ESP32-C3 (sensor drivers, pump, serial commands) |
| `script/` | Python package `porogo`, measurement notebook, analysis CLI. See [script/README.md](script/README.md) |
| `script/measurements/` | Saved runs, one folder per day (git-ignored) |
| `docs/` | Method, parameters, results log, proposals, figures |
| `kiCAD/` | PCB design. `poroGO_v2/`: v2 main and top boards, rev A, with BOMs (start with its README). `poroGO/`: v1 board, BOM, design review notes. `piezzoPWM/`: early pump driver board |
| `CAD/` | FreeCAD mechanical design. `CAD/casing/`: parametric casing (bottom, middle, lever, slider) and spring clip test parts, outputs in `out/casing/vN/` and `out/springtest/vN/`. Kept local (not in git) until the casing is finished |
| `.claude/skills/` | Claude Code skills: `/porogo-analyze`, `/porogo-report`, `/porogo-firmware` |

## Quick start

```bash
pip install -r script/requirements.txt          # Python setup
# measure: open script/notebooks/measure.ipynb in VS Code and run the cells
python script/analyze.py <run name>             # analyse a saved run
pio run -d firmware -e usb -t upload --upload-port <COMx>   # build and flash the firmware
```

## Documentation

| Document | What it covers |
|---|---|
| [docs/co2-method.md](docs/co2-method.md) | CO2 signal, dR/R0, calibration model, session protocol, results log |
| [docs/parameters-and-plots.md](docs/parameters-and-plots.md) | Raw values, calculated parameters, how to read the plots |
| [docs/proposal-bme280-alternative.md](docs/proposal-bme280-alternative.md) | Proposal: SHT45 (T/RH) + BMP581 (pressure) instead of BME280 |
| [script/README.md](script/README.md) | Script package layout and usage |
| [kiCAD/poroGO_v2/README.md](kiCAD/poroGO_v2/README.md) | v2 boards: files, ordering, BOMs, assembly order, firmware notes |
| [docs/poroGO-v2-requirements.md](docs/poroGO-v2-requirements.md) | v2 requirements checklist and every design decision |
| [kiCAD/poroGO/claude-review.txt](kiCAD/poroGO/claude-review.txt) | v1 PCB design review findings |

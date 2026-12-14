# poroGO

Leaf porometer with an optical CO2 readout. A leaf is clamped in a small chamber, and a piezo pump flushes the chamber
with room air. When the pump stops, the chamber is closed: transpiration raises the humidity, and photosynthesis lowers
CO2 (in the dark, respiration raises it). poroGO measures both changes.

- **RH and T:** BME280 sensor.
- **CO2:** read optically from a CO2-sensitive dye film with an AS7341 spectrometer and LED, using the same principle as
  the CO2Dot project. The board has no CO2 sensor chip.
- **Controller:** ESP32-C3 (ESP8685), USB serial at 115200 baud, one JSON line per command.

An overview of this repository as a PDF: [docs/poroGO-repository-guide.pdf](docs/poroGO-repository-guide.pdf).

## Folder map

| Folder | Contents |
|---|---|
| `firmware/` | PlatformIO project for the ESP32-C3 (sensor drivers, pump, serial commands) |
| `script/` | Python package `porogo`, measurement notebook, analysis CLI. See [script/README.md](script/README.md) |
| `script/measurements/` | Saved runs, one folder per day (git-ignored) |
| `docs/` | Method, parameters, results log, proposals, figures |
| `kiCAD/` | PCB design: `poroGO/` (main board, BOM, design review notes), `piezzoPWM/` (early pump driver board) |
| `CAD/` | FreeCAD mechanical design. `CAD/casing/`: parametric casing (bottom, middle, lever, slider) and spring clip test parts, outputs in `out/casing/vN/` and `out/springtest/vN/`. See [CAD/casing/README.md](CAD/casing/README.md) |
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
| [kiCAD/poroGO/claude-review.txt](kiCAD/poroGO/claude-review.txt) | PCB design review findings |
| [CAD/casing/README.md](CAD/casing/README.md) | Casing v5: parts, print settings, sensor head and dye, spring clip, spring test rounds, assembly |
| [CAD/casing/out/casing/v5/assembly_guide.pdf](CAD/casing/out/casing/v5/assembly_guide.pdf) | Illustrated casing assembly (1chamber, slider) |

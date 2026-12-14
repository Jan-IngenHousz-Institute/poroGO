# poroGO

Leaf porometer + optical CO2 sensor. Leaf is clamped in a small chamber; a piezo pump flushes it with room air.
Pump OFF = closed chamber: transpiration raises RH, photosynthesis lowers CO2 (dark: respiration raises it).

## Hardware / firmware (`firmware/`, PlatformIO, ESP32-C3)
- AS7341 spectrometer + LED (U1), BME280 T/P/RH (U3, no gas sensor), piezo pump via MT3608 boost (PWM GPIO21, inverted).
- No CO2 sensor chip: CO2 is read optically from a dye film (same principle as the CO2Dot repo, `../CO2Dot`).
- Serial 115200; text command + `\n`; reply = one JSON line ending in `\n`. Dot-path queries work: `env.RH`, `status.bme.T`.
- Commands: `hello`, `help`, `env` -> {T,P,RH}, `pump <0-100>` (bare `pump` = state), `spec`, `spec_raw`,
  `set_led,<mA>` (stays on until `set_led,0`), `spec_flash,<mA>,<n>` -> {dark,lit,diff}, `spec_flash_wave,<mA>,<nm>`,
  `spec_set_atime|astep|gain,<n>`, `spec_status`, `bme_status`, `status`, `i2c_scan`, `reboot`.
- AS7341 channel keys: f1_415 f2_445 f3_480 f4_515 f5_555 f6_590 f7_630 f8_680 clear nir.
  (`f6_640` is an AS7343 name -> KeyError on this board.)
- LED: 4 mA minimum, 2 mA steps, 20 mA max (`spec_flash,1` = 4 mA). Keep LED dose low: high dose bleaches the dye (CO2Dot saw +35 % drift).

## Scripts (`script/`, see `script/README.md`; parameters/plots: `docs/parameters-and-plots.md`)
- Package `script/porogo/`: `device.py` (PoroGO connection), `runs.py` (sessions, live run, save), `analysis.py` (load/summarize/plot).
- Measure: `script/notebooks/measure.ipynb`. Analyse: `python script/analyze.py <run>`. Skills: `/porogo-analyze`, `/porogo-report`, `/porogo-firmware`.
- Board USB id 16C0:0483 ("PoroGO") or Espressif default 303A (seen 2026-12-08 on COM3); `find_port` accepts both. Windows console needs `PYTHONIOENCODING=utf-8` for Δ in output.
- `script/notebooks/draft-measure-porogo-rh.ipynb` = first exploration notebook (kept for reference).
- `script/measurements/` is git-ignored: never commit runs unless the user names them (`git add -f`).
- Keep ONE serial connection open per run; re-opening the USB-CDC port can reset the board (pump goes off).
- Use `readline()` (replies end in `\n`), not fixed sleeps.
- Saving convention: `script/measurements/<YYYY-MM-DD>/<name>_<PROTOCOL>_<DDMMYY>.png/.csv`, never overwrite (`_2`, `_3`),
  PROTOCOL code is built from the schedule variables, CSV has `#` metadata header (`pd.read_csv(..., comment="#")`).
- User edits the notebook in VS Code: edits to the .ipynb on disk need File: Revert File to show. Prefer giving
  cell code in chat for small changes.

## Repo layout and docs
- `README.md` = folder map + doc index; `docs/poroGO-repository-guide.pdf` = same as a shareable PDF.
- `kiCAD/` (PCB, BOM, design review `kiCAD/poroGO/claude-review.txt`) and `CAD/` (FreeCAD): do not reorganise or edit
  unless the user asks.
- `CAD/casing/`: parametric casing `build_casing.py` + spring tests `spring_test.py` (run with freecadcmd; outputs in
  `out/casing/vN/`, `out/springtest/vN/`), see `CAD/casing/README.md`. The scripts make the geometry; every design
  must also be easy to change in FreeCAD: key values live in a Params sheet of a design FCStd whose cells drive
  parametric features (`CAD/casing/lever_design.FCStd` / `middle_design.FCStd`, made by `lever_design.py` /
  `middle_design.py`), and the build reads them back. Only the 1chamber casing is built (2chamber stopped 2026-12-07).
  Never hand-edit the generated parts themselves.
- Proposals live in `docs/` (`docs/proposal-bme280-alternative.md`: SHT45 + BMP581 instead of BME280).

## CO2 method and results
See `docs/co2-method.md` (signal, dR/R0, R=(A0-A)/(A-Ainf), A0/Ainf measurement, session protocol, run results).

## Working preferences
- Everything stays in this repo / Claude Code (no claude.ai project). Durable knowledge goes into `docs/`.
- Plan first, then apply, when asked. Compact explanations with comments in code.

# poroGO: parameters and plots

How every number in the poroGO analysis is measured or calculated, and how to read each plot.
Code: `script/porogo/analysis.py`. Run it with `python script/analyze.py <run>`.
Figures: regenerate with `python script/make_doc_figures.py` (data: run 2, `leaf01_test2`).
Background, protocol and results log: [co2-method.md](co2-method.md).

## 1. What is measured (raw values)

Every sample (about one per second during a session) stores one row:

| Column | Unit | How it is measured |
|---|---|---|
| `time_s` | s | Time since the start of the run. Pauses at the Enter prompts are removed. |
| `section`, `phase` | - | Where in the session the sample was taken (e.g. `leaf`, `leaf_closed`). |
| `pump_pct` | % | Pump power at that moment: 100 = flushing with room air, 0 = chamber closed. |
| `RH_pct`, `T_C` | % RH, °C | BME280 `env` command: relative humidity and temperature in the chamber. |
| `f7_630` | counts | Spectrometer channel at 630 nm, `diff` of `spec_flash,1` (LED on minus LED off). The dye's colour changes most here: the **CO2 signal**. |
| `f4_515` | counts | Channel at 515 nm, same flash. The dye barely changes here: the **reference**. |
| `ratio` | - | **S = f7_630 / f4_515**. Dividing cancels LED brightness, distance and film-thickness changes, which affect both channels. |

`spec_flash,1` reads the sensor with the LED off ("dark"), switches the LED on (1 mA requested, 4 mA driven), reads again
("lit") and switches it off. `diff = lit - dark` removes room light.

## 2. Calculated parameters

The run is cut into **phases**: stretches of constant pump state (a *flush* with the pump on, then a *closed* phase
with the pump off). A **cycle** is one flush followed by one closed phase.

| Parameter | Formula | Unit | Meaning |
|---|---|---|---|
| Phase end value | mean of the last 5 s of a phase (`--window` to change) | as the column | Value the phase settled to; averaging 5 s reduces noise. |
| **ΔRH** | RH end of closed phase − RH end of the flush before it | % RH | How much humidity built up while the chamber was closed. Leaf: transpiration. |
| **RH slope** | slope of a straight-line fit to RH over the whole closed phase | % RH / s | Rate of humidity rise = transpiration rate (uncalibrated). Less sensitive to the window choice than ΔRH. |
| **ΔR** | (S end of closed phase / S end of the flush before it − 1) × 100 | % | How much the CO2 signal moved while closed. |
| **R0** | S at the end of the first phase of a section | - | Baseline ("room air") of a section. Each section has its own, because placing the leaf or blank shifts the optics. |
| **ΔR/R0** | (S / R0 − 1) × 100 | % | Signal relative to the section's room-air baseline. Used in the time plots. |
| Section mean ± sd | mean and sample standard deviation of ΔR, ΔRH, slope over the cycles of a section | as above | The blanks' sd is the noise level. |

**Rule for a real effect:** a leaf value is trustworthy when it differs from both blanks by at least about 3× the
blank sd, with the same sign in every cycle.

Not yet calculated (needs calibration measurements, see co2-method.md section 3):
- **A** = −log10(S), an absorbance-like signal.
- **R = (A0 − A) / (A − A∞)**, proportional to CO2: R = α · pCO2. Needs A0 (0 ppm, soda lime) and A∞ (pure CO2).
- **ppm** = R / α. Needs one known CO2 level (e.g. a room CO2 meter).

## 3. Plots

### 3.1 Session overview (`<run>.png` when saved, `<run>_analysis.png` from analyze.py)

![Session overview](figures/fig1_session_overview.png)

- **Top, ΔR/R0 per section [%]:** the CO2 signal relative to each section's room-air baseline. Each section starts
  near 0 (dashed line + label). Look for a pattern that repeats with the pump cycles in the leaf section but not
  in the blanks.
- **Bottom, RH [%]:** humidity in the chamber.
- **Orange bands:** pump ON (flushing with room air). **White:** pump OFF (closed chamber).
- **What run 2 shows:** RH rises in every leaf closed phase and stays flat for the blank: transpiration is detected.
  The CO2 signal changes much less (about 0.1 %) and the spike at about 395 s is a single glitch.
- The first RH points after clamping the leaf are high (about 41 %): air from handling/breath; the first flush removes it.

### 3.2 One cycle: how ΔRH, RH slope and ΔR are obtained

![Cycle parameters](figures/fig2_cycle_parameters.png)

- **Orange:** the flush. **Grey:** the 5 s end windows. **Red bars:** the phase end values (means of the windows).
- **Bottom:** ΔRH = difference between the two red bars (+1.88 % RH in this cycle). The dashed line is the straight-line
  fit over the closed phase; its slope is the RH slope (+0.174 % RH/s).
- **Top:** S itself (not ΔR/R0). ΔR = relative difference between the red bars (+0.126 %). The scatter of S
  (about ±0.001, i.e. ±0.05 %) is the same size as the change, which is why many cycles are averaged.
- The first seconds of a closed phase still show the end of the flush; the film reacts with a delay
  (time constant about 20 s or more), so a 20 s closed phase only captures part of the CO2 response.

### 3.3 Two-state dye model (illustration)

![Dye model](figures/fig3_dye_model_illustration.png)

**Made-up numbers, not a measurement.** Shows why calibration with A0 and A∞ is worth doing:
- **Left:** the measured signal A curves and flattens towards A∞ as CO2 rises, so equal CO2 steps give smaller and
  smaller signal changes.
- **Right:** after converting with R = (A0 − A)/(A − A∞), the result is a straight line through zero. Its slope α
  converts R to ppm. α, A0 and A∞ depend on temperature and humidity, so they must be measured under the same
  conditions as the leaf runs.

### 3.4 Summary table (printed after each run and by analyze.py)

```
| section | n | ΔR [%]          | ΔRH [%RH]    | RH slope [%RH/s] |
| blank   | 3 | +0.025 ± 0.038  | -0.04 ± 0.10 | +0.009 ± 0.005   |
| leaf    | 5 | +0.128 ± 0.030  | +2.45 ± 0.48 | +0.133 ± 0.024   |
| blank2  | 3 | -0.032 ± 0.207  | +0.31 ± 1.22 | +0.048 ± 0.009   |
```
- `n` = number of cycles. Values = mean ± sample sd over cycles. The per-cycle rows are listed under "per cycle".
- Read it top-down: blanks define the noise, the leaf row is compared with them (rule in section 2).
- Run 2 reading: RH slope leaf ≈ 15× blank (clear). ΔR leaf − blank ≈ 0.10 % ≈ 3× blank sd (suggestive; may include
  a humidity effect on the film, see the open questions in co2-method.md).

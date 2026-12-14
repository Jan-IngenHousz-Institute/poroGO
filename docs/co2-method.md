# poroGO CO2 + RH method

## 1. CO2 signal (uncalibrated)
- A CO2-sensitive dye film changes colour with CO2 (two-state indicator). The LED lights it, the AS7341 reads the light back.
- `spec_flash,1` -> dark (LED off), lit (LED on), diff = lit - dark. Use `diff`.
- Signal channel `f7_630` (changes most), reference `f4_515` (dye barely changes there):
  **S = f7_630 / f4_515**. The ratio cancels LED brightness / distance / film thickness drift.
- Which sign means "more CO2" is not known yet -> breath test (breath ~40 000 ppm vs room ~450 ppm).

## 2. dR/R0 (relative change)
- R0 = mean S at the end of the first flush of a section (chamber full of room air = "ambient").
- **dR/R0 [%] = (S / R0 - 1) x 100** = how far the signal moved from ambient, in %.
- Each section (blank / leaf / blank2) has its own R0: clamping a leaf or moving the blank shifts the optics
  (run 1: -10.6 % jump at clamping, not CO2).
- Key number per cycle: **dR = (S at end of closed phase / S at end of the flush before it - 1) x 100**,
  averaged per section. A leaf effect is real when it differs from both blanks by >= ~3x the blank sd.
- dR/R0 is not proportional to CO2 and not ppm.

## 3. Proportional to CO2: R = (A0 - A) / (A - Ainf)
- A = absorbance-like signal, e.g. `A = -log10(S)`. A0 = signal at 0 ppm, Ainf = signal at saturating CO2.
- Derivation: A = (1-x)A0 + x*Ainf (x = converted dye fraction) -> R = x/(1-x) = (A0-A)/(A-Ainf).
  For 1:1 binding x = a*p/(1+a*p) -> **R = alpha * pCO2** (linear), ppm = R / alpha.
- alpha (and A0, Ainf) depend on temperature and RH -> measure under the same T/RH, same LED/gain/atime/astep, with the blank.
- **A0**: pump draws air through soda lime (or N2) until S plateaus (minutes); mean of last ~30 s.
- **Ainf**: pump draws pure CO2 (cartridge or baking soda + vinegar into a bag); check more CO2 changes nothing.
  Breath (~4 %) probably does not saturate.
- **Fit alternative** (needs an NDIR CO2 meter, e.g. Aranet4 / SCD41): blank + meter in a closed box, breathe in once,
  log A and ppm while it decays, fit `A = (A0 + Ainf*alpha*p) / (1 + alpha*p)` with scipy `curve_fit`
  (add a soda-lime zero point to pin A0). Gives A0, Ainf, alpha at once.
- Limit: with the leaf clamped the optics shift, so absolute ppm with a leaf needs A0/Ainf with the leaf;
  per-cycle changes within the leaf section stay valid.

## 4. Physical setup checklist
- Board powered 10-15 min before measuring; film equilibrated to room RH (CO2Dot waited 20-45 min after RH changes).
- Steady room CO2: ventilate, keep distance, do not breathe towards the setup; a room CO2 meter helps.
- Same shading/light every time; leaf in light; do not hold the casing (heat).
- Film response time ~20 s or more (slower at high RH): 20 s closed phases see only part of the CO2 response -> average many cycles.

## 5. Session protocol (current cell: blank -> leaf -> blank2)
| Section | Action before (Enter prompt) | Cycles | Pump ON / OFF |
|---|---|---|---|
| blank | no leaf, close chamber on inert blank | N_BLANK=3 | 60 s first flush, then 10 / 20 s |
| leaf | clamp leaf, leaf in light | N_LEAF=5 | 10 / 20 s (leaf: max 10 s ON, max 20 s OFF) |
| blank2 | remove leaf, close on blank | N_BLANK=3 | 10 / 20 s |
- PROTOCOL code e.g. `B60-3x10-20_L5x10-20`. Pauses are removed from the time axis; first flash is discarded.
- Next time: blank2 first flush 60 s (chamber is wet after the leaf), N_BLANK=5, N_LEAF=8.

## 6. Results log
### Run 1 (02.12.2026, 12:58) - long phases `ON150-OFF150-ON90-OFF180-ON90-OFF180-ON90-ON150`
- RH: leaf closed phases +8-10 % RH per 180 s, blank closed ~+2 % -> transpiration clearly detected.
- CO2 ratio: -10.6 % step when the leaf was clamped and constant = optical, not CO2. End blank at -8 % (blank re-placed).
  Within-leaf changes ~0.3-0.5 %, not distinguishable at that scale. First reading outlier (-15 %).

### Run 2 (02.12.2026) - cycles `B60-3x10-20_L5x10-20` (+ blank2)
| Section | dR per cycle | dRH per cycle |
|---|---|---|
| blank | +0.025 +/- 0.032 % | -0.04 +/- 0.08 % |
| leaf | +0.128 +/- 0.027 % (all 5 positive) | +2.45 +/- 0.43 % |
| blank2 | -0.032 +/- 0.169 % (noisy, chamber still wet) | +0.31 +/- 1.00 % |
- RH: clear leaf detection (~30x blank sd).
- CO2 signal: leaf differs from blank by ~0.10 % (~3-4x blank sd, consistent sign) -> suggestive, not proven.
  Could be CO2 or a humidity effect on the film (largest dRH cycle had the largest dR).
- Re-analysed with `script/analyze.py` (sample sd): blank +0.025 ± 0.038 %, leaf +0.128 ± 0.030 %, blank2 -0.032 ± 0.207 %.
  RH slope in closed phases: leaf +0.133 ± 0.024 %RH/s vs blank +0.009 %RH/s.
- blank2's large sd comes from one spike at ~395 s (glitch), not general noise.

### Fake-leaf RH series, casing v5 PLA (09.12.2026) - 3 x (10 s ON, 10 s OFF), Kapton + wet paper, D1.6 holes
- Closed-phase RH slope, %RH/min (mean ± sd, 9 phases per leaf), blocks / mixed order: 0 holes 0.1 ± 1.7 / 5.1 ± 2.3,
  2 holes 29.6 ± 1.6 / 29.9 ± 4.2, 4 holes 37.5 ± 1.7 / 36.5 ± 7.9, 8 holes 53.2 ± 2.6 / 44.2 ± 6.8. Leak negligible (0 holes ≈ 0, exhaust stays open); blocks
  separate cleanly; not proportional to area; mixed order scatters (carry-over, sensor +2-3 °C).
  Report `docs/reports/2026-12-09_v5_rh_fakeleaf.pdf`, data `script/measurements/series/v51ch_pla_fakeleaf_block.csv` / `_mixed.csv` (pump off between runs).
- Real-leaf estimate (calculation, not measured): a textbook C3 leaf loses 4.3 mmol m⁻² s⁻¹ (Nobel, *Physicochemical
  and Environmental Plant Physiology*, via [BioNumbers 100675](https://bionumbers.hms.harvard.edu/bionumber.aspx?id=100675);
  measured example 2.9 in [PMC3135938, table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC3135938/table/tbl1)).
  That is ~100x the 8-hole fake leaf (0.035-0.052). In the v5 chamber (933 mm³ air, 189 mm² window) it would raise
  RH by 77-113 %/s, so the chamber saturates in < 1 s, about the BME280 response time. But the real leaf in Run 2
  (02.12, earlier casing) rose only 0.13 %RH/s: lab leaves may transpire far less than the textbook value
  (low light, closed stomata).

### Fake-leaf RH series, casing v7 2chamber PLA (14.12.2026) - 3 x (10 s flush, 10 s measuring phase), same leaves
- Slope in the measuring phase, %RH/min (mean ± sd, 9 phases per leaf, `python script/compare_series.py`):

  | leaf | v5 1ch, pump off | v7, pump off | v7, pump off, pump ON between runs | v7, 20 % flow, in a box |
  |---|---|---|---|---|
  | 0 holes | 0.1 ± 1.7 | 6.1 ± 2.2 | 2.4 ± 0.8 | 3.5 ± 1.5 |
  | 2 holes | 29.6 ± 1.6 | 15.0 ± 4.1 | 15.1 ± 7.1 | 20.1 ± 1.8 |
  | 4 holes | 37.5 ± 1.7 | 21.2 ± 4.4 | 28.7 ± 1.0 | 27.8 ± 1.2 |
  | 8 holes | 53.2 ± 2.6 | 21.7 ± 10.0 | 19.4 ± 14.9 | 39.2 ± 2.0 |
  | leaf - 0 holes, / v5 (2/4/8) | 1 | 0.30 / 0.40 / 0.29 | 0.43 / 0.70 / 0.32 | 0.56 / 0.65 / 0.67 |
- With the pump off, v7 does see the leaf (the flow model said ~0): RH starts to rise 2-3 s after the pump stops
  (v5: 1 s), slope ~0.4-0.56 of v5, about the air-volume ratio 983/1745 mm³.
- Carry-over: with the pump off between runs the 0-hole leaf read 6.1 (decaying 10.8 -> 3.7 within the first run,
  right after the 4/8-hole test runs); with the pump on between runs 2.4, steady. The rest may come from the leaf
  edge / seal.
- With the pump off, some closed phases stay flat (no rise) for the 2- and 8-hole leaves (8 holes: 4 of 9, incl. the
  first phase of all 3 runs), never for 4 holes. Cause unknown (paper contact behind the holes, leaf seating?).
- Low flow (20 % duty) instead of pump off: every phase works, 2 < 4 < 8 separate cleanly, start delay 1.2-1.7 s.
  But this series ran under a 3 L box that was not at steady state (T 20.1 -> 24.9 °C, flush-end RH 43.7 -> 32.3 %
  over 16 min), and box and flow changed together. Next: 20 % flow without the box; box runs only after T settles.
- The pump-ON RH level shows no leaf (< 0.3 %RH between 2/4/8 holes). The chamber pressure drops ~0.5 hPa when the
  pump stops (flow model: ~2.5 Pa at 50 mL/min), so the pump flow is probably far above 50 mL/min: measure it.
- Data: `script/measurements/series/v72ch_pla_fakeleaf_block.csv` (pump off), `..._block_pumpon.csv`,
  `..._box_low20.csv`; figures `v72ch_block_pumpon_vs_off_analysis.png`, `v72ch_box_low20_vs_open_analysis.png`.
  v5 series renamed `v51ch_pla_fakeleaf_block.csv` / `_mixed.csv` (pump off between runs).

## 7. Open questions / next tests
1. Breath test (blank, breathe at inlet during a closed phase) -> sign of "more CO2".
2. RH-only control: damp tissue in the chamber, no leaf, dRH ~2.5 % -> dR from humidity alone.
3. Light vs dark leaf (foil): CO2 effect flips sign (uptake vs respiration), RH stays positive -> proves CO2.
4. A0 (soda lime) and Ainf (pure CO2) or meter-based fit -> R proportional to CO2, ppm with alpha.
5. Real leaf in v5: measure the closed-phase slope first. If it saturates (> ~10 %RH/s): mask a smaller window,
   enlarge the volume, or switch to flow-through (pump on, RH in vs out).

## Reference: CO2Dot repo (`../CO2Dot`)
- Same firmware commands (BME68x with gas instead of pump). Calibration against LI-6800 (MQTT), IR lamp + Peltier for T.
- Calibration settings: led 4 mA, atime 100, astep 999, gain 5 (~278 ms), F7 diff >= ~3000.
- Scripts: `Scripts/calibration_utils.py` (jig), `Scripts/Li-Control/co2dot_calib*.py` (protocols 1-3, two-state model),
  `Scripts/260619_CO2Dot_calibration.ipynb` (linear regression, step-response tau), `Scripts/261201_CO2Dot_calibration_2.ipynb`.

# Flow model: chamber air, flushing and the closed-phase signal

Tool: `CAD/flow/` (README there). Built 2026-12-12. Results below: casing v5 1chamber, v6 2chamber, v7 2chamber,
pump 50 mL/min (assumed), voxel 0.25 mm. Status: **model only; v5 checked against data, v6 partly, v7 not yet.**
Overview figure for presentations: `CAD/flow/out/flow_compare_v5_v6_v7.png` (pump-ON flow through the head of each
design, same colour scale, with the leaf-signal numbers). Per design: `CAD/flow/out/<design>/flow_map.png`,
`age_map.png`, `cycles.png`.

## 1. What it computes
| Step | Physics | Output |
|---|---|---|
| Geometry | chamber-air STL from `build_casing.py` + exhaust boxes (design JSON) -> voxels | air volume, wetted area per surface (body, PCB, parts, foam, dye) |
| Pump ON | steady Stokes flow (staggered grid; Re ~30 in the duct, < 1 in the chamber) | pressure drop, flow map, age of air, dead zones, flush t95 |
| Transport | 3D advection + diffusion of H2O (25 mm²/s) and CO2 (16 mm²/s); leaf = flux on the window top | probe values at the BME280 and over the dye |
| Walls | water uptake into each surface: semi-infinite Fickian slab, uptake strength K·√Dp × roughness (materials.json) | loss of signal, memory between cycles |
| Pump OFF | diffusion only; exhaust end and pump hole open to room air (optional restrictor / check valve) | closed-phase signal |
| Schedule | the measurement protocol (e.g. ON-10-5-10-5-10-5), 1 s BME280 lag | the readouts below |

Readouts are normalised to the **sealed ideal** (no leak, no wall uptake, well mixed) = 1:
- `slope`: closed-phase slope at the probe, as `porogo.analysis.closed_slopes` measures it (first 2 s skipped).
- `pulse`: peak above the pump-ON level in the flush after a closed phase / closed time.
- `recovery`: share of the vapour accumulated while closed that passes the probe when flushed out.
- `on`: steady pump-ON leaf signal at the probe / (E·A/Q) (flow-through mode, like an open gas-exchange system).

## 2. Checks (`python CAD/flow/validate.py`)
- Square duct 2×2 mm: pressure gradient -18 / -6 / -1.5 % vs the exact solution at 4 / 8 / 16 cells across.
  The 1.2 mm channels have ~5 cells at h 0.25, so pressure drops are ~10 % low (irrelevant: a few Pa).
- Mean age of air at the outlet = V/Q exactly (transport is mass-conservative).
- Grid: v7 at h 0.35 vs 0.25 changes pulse 0.465 -> 0.461, slope -0.042 -> -0.043, dp 2.24 -> 2.45 Pa.
- **Against data:** an absolute check needs the leaf flux E, which is not known independently. The ratio v6/v5 with
  the same 8-hole fake leaf is: measured 13 ± 6 / 53 %RH/min ≈ 0.24; model 0.00 without memory and 0.11-0.19 with
  300 s of set-up time for v6 (v5 with 300 s / without set-up time). So the model gets the direction right and explains most of the v6 value only through wall
  memory (3.3). Not validated yet.

## 3. Results (h 0.25; Bambu PETG Basic FDM body, v5 Bambu PLA Basic)
| | v5 1ch | v6 2ch | v7 2ch |
|---|---|---|---|
| air volume (mm³, incl. exhaust) | 983 | 1386 | 1745 |
| pressure drop at 50 mL/min (Pa) | 1.6 | 2.3 | 2.5 |
| V/Q (s); flush t95 at the BME280 (s) | 1.2; 2.3 | 1.7; 1.1 | 2.1; 3.0 |
| dead zones (age > 3 V/Q) | none | none | none |
| closed RH slope at BME / ideal | **0.57** | **0.00** | **-0.04** |
| flush pulse at BME / closed time | 0.57 | 0.00 | **0.47** |
| pump-ON leaf signal at BME / (E·A/Q) | 0.05 | 0.00 | **1.00** |
| CO2 in the air at the dye, closed slope / ideal | 1.5 | 1.1 | 1.2 |
| same through the ~20 s film response | 0.4-0.5 | 0.11 | 0.11 |

### 3.1 v7 works, but not with the closed-phase slope
The BME280 now sits **downstream** of the leaf, ~20 mm of channel away. Diffusion over that distance takes ~10-15 s,
so in a 5 s closed phase the BME280 sees nothing (slope ~0, slightly negative). The leaf shows up instead
- as a raised RH while the pump runs (pump-ON level = E·A/Q, 100 % of ideal, hardly affected by the walls), and
- as a pulse at the start of the next flush (47 % of the closed-phase accumulation as a peak; ~67 % as an integral).

**For the v7 runs on Monday: `closed_slopes` will read ~0 even if everything works.** Read the pump-ON RH
(leaf vs blank / no-holes) and the flush pulse instead. Longer closed phases (≥ 20 s) bring the slope back.

**Measured 2026-12-14 (v7 PLA, fake leaves, `docs/co2-method.md` results log): the model is wrong here.**
- Closed slope at the BME280 = 0.4-0.56 of v5 (model: -0.04 of ideal vs 0.57 for v5), RH rises 2-3 s after the
  pump stops (model: ~10-15 s diffusion delay). Something moves the vapour faster than diffusion over ~20 mm
  (residual flow after the pump stops? BME280 self-heating convection?).
- Pump-ON RH level: no leaf signal (< 0.3 %RH), model 1.00 of E·A/Q. The chamber overpressure is ~50 Pa at 100 %
  (model 2.5 Pa at 50 mL/min), so Q is probably much larger than the assumed 50 mL/min: measure it before re-running.
- Low flow (20 % duty) in the measuring phase works best so far (slope ~0.6-0.7 of v5, all phases consistent).
  Not modelled yet: run the schedule with a low-flow phase once Q(duty) is known.

### 3.2 v6: the BME280 cannot see the leaf directly
Upstream of the leaf with the pump on, and too far away by diffusion when it is off. The model gives 0 for every
readout.

### 3.3 The measured v6 signal is probably wall memory (hypothesis)
If the fake leaf sits in place with the pump off before the run, the walls take up water. During the closed phases
it comes back out into the still sensor cavity. With a 300 s set-up time the model gives a v6 closed slope of 0.16 of
ideal, decaying from cycle to cycle (0.23 / 0.14 / 0.10). That is ~11-19 % of v5 against the measured ~24 %, so it
explains most of the measured value; without set-up time the model gives 0. **Test:** run a no-holes leaf straight
after the 8-hole leaf. A closed-phase rise that stays and decays points to memory, not the leaf.

### 3.4 Materials and process (v7, `optimize.py`, h 0.35, flush-pulse readout)
Figure: `CAD/flow/out/optimize_v7_2chamber/stage_a.png` (water signal with uncertainty, wall uptake water vs CO2,
CO2 signal). Range = data uncertainty (section 4).

| Body (process) | pulse (range) | water into walls | data |
|---|---|---|---|
| aluminium (CNC) | 0.70 | 0 % | no bulk uptake |
| COC (CNC) | 0.69 (0.67-0.70) | 2 % | recalled |
| Bambu PPS-CF (FDM) | 0.65 (0.61-0.68) | 9 % | datasheet, D assumed |
| PP (FDM) | 0.65 (0.57-0.68) | 9 % | recalled |
| **PETG Basic + aluminium pocket insert** | **0.63 (0.61-0.65)** | 10 % | datasheet |
| **PETG Basic tuned + FEP film in the pocket** | **0.63 (0.61-0.64)** | 12 % | datasheet |
| PETG + parylene C (FDM) | 0.62 (0.51-0.67) | 13 % | recalled |
| **PETG Basic + PP pocket insert / FEP film in the pocket** | **0.61 / 0.61 (0.59-0.63)** | 13 % | datasheet |
| POM (CNC) | 0.55 (0.37-0.64) | 26 % | recalled |
| PETG Basic, tuned (≤ 0.12 mm, +5 % flow) | 0.51 (0.46-0.56) | 31 % | datasheet |
| **PETG Basic, FDM std (now)** | **0.47 (0.41-0.52)** | **37 %** | datasheet |
| ASA (FDM); PETG + epoxy coat | 0.46; 0.45 (0.23-0.60) | 38-40 % | recalled |
| Bambu PET-CF (FDM) | 0.44 (0.38-0.50) | 41 % | datasheet |
| Formlabs High Temp (SLA) | 0.42 (0.29-0.53) | 43 % | 24 h datasheet |
| PLA Basic, tuned / std (FDM) | 0.41 / 0.35 | 45 / 52 % | datasheet |
| PC (CNC / FDM) | 0.38 / 0.25 | 48 / 63 % | paper |
| PMMA (CNC) | 0.38 (0.18-0.55) | 49 % | recalled |
| Formlabs BioMed Clear (SLA) | 0.24 (0.14-0.38) | 64 % | 24 h datasheet |
| cast polyurethane (silicone mould) | 0.23 (0.10-0.44) | 66 % | proxy (PU coatings) |
| cast epoxy (silicone mould) | 0.20 (0.11-0.32) | 70 % | 24 h datasheet |
| Formlabs Clear (SLA) | 0.17 (0.10-0.27) | 74 % | 24 h datasheet |

- **SLA and cast resins are worse than PETG for water.** Their 24 h water absorption is 2-7x PETG's (0.21-0.90 %
  vs 0.13 %). Only Formlabs High Temp comes close. The ranking resins < PETG is robust (outside the error bars,
  except High Temp).
- **Where the water goes:** `CAD/flow/out/v7_2chamber/uptake_map.png`, `uptake_balance.png` (`uptake.py`). Almost all
  wall uptake happens in the leaf-window pocket: its floor and side walls, and the manifold edges next to it. The PCB,
  components and foam take < 0.3 % in a 5 s closed phase (they sit far from the leaf). The inlet duct takes almost
  nothing (upstream of the leaf).
- **Window-pocket liner / insert (2026-12-12):** surface class `pocket` = body faces in the leaf window + 2 mm, from
  the pocket floor to the frame foam (`pocket_boxes` in the design JSON). It holds 83-86 % of the PETG body uptake
  (h 0.35 / 0.25). Lining only the pocket raises the pulse from 0.47 to 0.61 (FEP film) - 0.63 (aluminium insert),
  i.e. 60-70 % of the way to a full aluminium body (0.70). The error bars shrink (0.59-0.65) because most of the
  uncertain PETG uptake is gone. Maps: `out/v7_2chamber/uptake_map_liner.png`. What is left: a strip just outside
  the box at the front manifold (x ≈ 195.5-196) and the rim of the dye recess -> an insert a bit larger than the box
  would gain more. FEP uses < 0.01 % (upper bound), so the FEP result is a lower bound.
- **Carbon-fibre filaments:** Bambu PET-CF absorbs slightly more than PETG Basic (0.37 vs 0.32 % at 55 %RH, TDS V3.0)
  -> no gain. Bambu PPS-CF (0.05 %, TDS V1.0) would match a PP body (0.65), but needs an X1E/H2-class printer and its
  water diffusivity is unknown.
- Even with no wall uptake the pulse stays at ~0.70: the vapour spreads out on its way to the BME280 (geometry,
  not material).
- The pump-ON level (0.82-1.00) depends much less on the material than the pulse. **It is the robust readout.**
- **CO2:** < 1 % of the leaf CO2 goes into the walls for every body (cast polyurethane 0.7 %, the highest). The CO2
  signal in the air at the dye is the same for all materials. The dye film's ~20 s response is the limit: a 5 s closed
  phase gives ~11 % of ideal.
- Ports do not matter at 5 s closed phases: an exhaust capillary (D0.3-1 × 5-10 mm) or a check valve on the pump path
  changes the result by < 1 %. A D0.5 × 10 restrictor would cost ~100 Pa.

## 4. Assumptions and limits
- **Material data:** water uptake of PETG and PLA from the Bambu PETG Basic / PLA Basic TDS V2.0 (saturated water
  absorption 0.32 % / 0.43 % at 25 °C, 55 %RH; density 1.25 / 1.24 g/cm³), PC from a paper. Water diffusivity in the
  plastic is not on the TDS: PETG uses PET data (Park 2012), PLA and the other materials use recalled values (`q: R`
  in materials.json). The ranking is plausible; the exact values are not.
- **Resins with only a 24 h water value (ASTM D570):** for short closed phases the 24 h immersion value sets the wall
  uptake directly: in the sqrt(t) regime w24 = w_sat (4/L) sqrt(D t/pi), so w_sat sqrt(D), the quantity the model
  needs, follows from w24 without knowing D. Checked against the two sourced materials: PC 0.83x, PETG 1.5x. Error
  bars: datasheet x0.7-1.4, 24 h value x0.5-2, recalled x0.33-3 on the uptake strength.
  Sources: Formlabs Clear V5 0.90 %, High Temp 0.21 % (Formlabs TDS); BioMed Clear 0.54 % and ResinLab EP1026T3 cast
  epoxy 0.78 % (TDS values seen in search results, sheets not opened); cast PU (Smooth-Cast 300): no value on the TDS,
  polyurethane coating 0.6-0.8 % used.
  Sources: [PETG Basic TDS](https://www.additive-x.com/shop/mpattachments/file/viewonline/id/580/product_id/2330),
  [PLA Basic TDS](https://cdn.shopify.com/s/files/1/0380/5149/files/Bambu_PLA_Basic_Technical_Data_Sheet.pdf).
- FDM roughness factors (2.0 std, 1.5 tuned) are inferred, not measured. The dye film is not counted as a sink.
- Liners: water passing through the film into the PETG behind it is neglected; edge gaps of a film or insert are not
  modelled. New sources: [Bambu PET-CF TDS V3.0](https://cdn.shopify.com/s/files/1/0224/5205/files/Bambu_PET-CF_Technical_Data_Sheet.pdf),
  [Bambu PPS-CF TDS V1.0](https://www.additive-x.com/shop/mpattachments/file/viewonline/id/918/product_id/2730),
  Chemours FEP film datasheet (< 0.01 %, via research notes).
- Pump flow 50 mL/min and an open pump path when OFF (~D1 × 2 mm) are assumptions. **Measure the flow** and do a blow
  test of the MZB1001.
- No leaks through FDM walls, foam or seats are modelled. Gaps below ~0.25 mm (e.g. dye-to-lip contact) are not
  resolved.
- Isothermal: BME280 self-heating (+2-3 °C seen) is not modelled.
- Absolute numbers need the leaf flux E. Ratios between designs and materials are more reliable than absolute values.

## 5. Next (calibration with the v7 runs)
1. Measure the pump flow (soap film / bag) -> `--Q`.
2. v7 fake leaves 0/2/4/8 holes: compare the pump-ON RH and the flush pulse with the model. Fit E per leaf from v5
   (same leaves).
3. Memory test (3.3) on v6 or v7.

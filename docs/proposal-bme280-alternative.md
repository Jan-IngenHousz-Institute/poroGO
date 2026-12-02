# Proposal: replace the BME280 with SHT45 (T/RH) + BMP581 (pressure) on poroGO

*December 2026*

## Summary

poroGO measures transpiration from how fast RH rises in the closed leaf chamber, and it needs air temperature for
the vapour-pressure calculation and for the CO2 dye correction. All three environment values (T, RH, P) now come from
the BME280 (U3), a general-purpose combined sensor. I propose splitting it into two dedicated sensors:

- **SHT45-AD1B** (Sensirion) for T and RH: 3x tighter RH accuracy, 5x tighter temperature accuracy, and specified for
  condensing conditions, which a closed chamber near saturation can reach.
- **BMP581** (Bosch) for pressure: 3x tighter absolute accuracy than the BME280, lower noise and low drift. We need
  pressure to give CO2 in ppm and conductance in mol m⁻² s⁻¹.

The two parts cost together about €7–8, against about €4 for the BME280.

## 1. Temperature and humidity: SHT45

| Parameter | [BME280](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme280-ds002.pdf) [1] | [SHT45](https://sensirion.com/resource/datasheet/sht4x) [2] | Source |
|---|---|---|---|
| RH accuracy (typ., 25 °C) | ±3 %RH (20–80 %RH, incl. hysteresis) | ±1.0 %RH | [1] Table 2; [2] Table 1, Fig. 5 |
| RH accuracy over temperature | – | ≤ ±1.75 %RH typ., 0–80 °C | [2] Fig. 9 |
| RH hysteresis | ±1 %RH | 0.8 %RH | [1] Table 2; [2] Table 1 |
| RH noise / repeatability | 0.02 %RH RMS (max. oversampling) | 0.08 %RH (3σ, high repeatability mode) | [1] Table 2; [2] Table 1 |
| RH resolution | 0.008 %RH | 0.01 %RH | [1] Table 2; [2] Table 1 |
| RH response time (τ63, 1 m/s air) | 1 s | 4 s | [1] Table 2; [2] Table 1 |
| RH long-term drift | 0.5 %RH/year | < 0.2 %RH/year | [1] Table 2; [2] Table 1 |
| Condensing conditions | Non-condensing only; reconditioning procedure after exposure | Fully functional in condensing environment; on-chip heater removes condensed water | [1] Table 2 note 1, §7.8–7.9; [2] p. 1, §4.9 |
| T accuracy (typ.) | ±0.5 °C (0–65 °C) | ±0.1 °C | [1] Table 4; [2] Table 2 |
| T repeatability | 0.005 °C RMS noise | 0.04 °C (3σ, high) | [1] Table 4; [2] Table 2 |
| T long-term drift | – | < 0.03 °C/year | [2] Table 2 |
| Package | LGA-8, 2.5 × 2.5 mm | DFN-4, 1.5 × 1.5 mm | [1] §7; [2] §5 |
| I2C address | 0x76 / 0x77 | 0x44 | [1] §6.2; [2] p. 1 |
| Calibration | factory trimmed | individually calibrated, NIST-traceable; ISO 17025 certificate available (SHT43) | [2] §2, §2.4 |
| Price, 1 pc (DigiKey, Dec 2026) | ≈ $4.0 | $5.54 ($4.52 at 25 pcs) | [5], [6] |

Noise is about the same on both parts, so the short-term RH slope will look equally smooth. The gain is in **accuracy,
temperature, high-humidity operation and drift**.

**Why this matters for poroGO**

- **Leaf conductance needs absolute values.** To get transpiration and conductance from the RH slope we need the
  vapour pressure deficit, which depends on the absolute RH and on T. At 25 °C and 50 %RH the VPD is about 1.58 kPa:
  - ±3 %RH (BME280) gives ±0.095 kPa, which is **±6 % of VPD**. ±1 %RH (SHT45) gives **±2 %**.
  - Saturation vapour pressure changes about 6 %/°C, so ±0.5 °C (BME280) gives about ±3 % and ±0.1 °C (SHT45)
    gives about ±0.6 %.
- **The closed chamber gets very humid.** Leaf closed phases raise RH by 8–10 % per 180 s (see `docs/co2-method.md`),
  and longer phases or wet leaves reach the top of the range. The BME280 is specified only for non-condensing
  conditions and needs a reconditioning bake after exposure ([1] §7.8–7.9). The SHT45 keeps working when condensing,
  and short heater pulses during the pump-ON flush clear water and creep ([2] §4.9).
- **The CO2 dye depends on temperature**, so a better T reading also improves the CO2 correction.
- **Self-heating.** Bosch notes that the BME280 temperature "depends on the PCB temperature, sensor element
  self-heating ... and is typically above ambient" ([1] Table 4 note 7). That error goes straight into RH and VPD.
  The SHT45's average current is 0.4 µA ([2] p. 1), so it barely heats itself.

## 2. Pressure: BMP581

**What pressure is for.** The CO2 dye responds to the CO2 *partial pressure*, so converting it to ppm means dividing by
air pressure. Conductance in mol m⁻² s⁻¹ needs pressure too, to turn vapour pressure into a mole fraction. Without a
sensor we would have to assume 1013 hPa. Weather moves pressure about ±3 % (roughly 980–1040 hPa), which gives
**about ±12 ppm at 400 ppm**. Relative CO2 changes (ΔR) are not affected.

**Comparison of current pressure sensors** (typical values)

| Parameter | [BME280](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme280-ds002.pdf) [1] | **[BMP581](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf)** [3] | [LPS22DF](https://www.st.com/resource/en/datasheet/lps22df.pdf) [4] |
|---|---|---|---|
| Absolute accuracy | ±1 hPa | **±0.30 hPa** (−5–65 °C, incl. TCO); ±0.5 hPa max | ±0.2 hPa (−20–65 °C) |
| Relative accuracy | ±0.12 hPa | ±0.06 hPa per 10 kPa step | ±0.01 hPa |
| Noise (RMS) | 0.2 Pa | **0.08 Pa** (high-resolution mode) | 0.34 Pa |
| Temperature coefficient of offset (TCO) | ±1.5 Pa/K | ±0.5 Pa/K | ±0.45 Pa/°C |
| Long-term drift | ±1 hPa/year | ±0.1 hPa/year | 0.1 hPa/year |
| Solder drift | −0.5 / +2.0 hPa | ±0.3 hPa | ±0.15 hPa |
| Package | LGA-8, 2.5 × 2.5 mm | LGA-10, 2.0 × 2.0 mm | HLGA-10, 2.0 × 2.0 mm |
| I2C address | 0x76 / 0x77 | 0x46 / 0x47 | 0x5C / 0x5D |
| Price, 1 pc | ≈ $4.0 | ≈ €2.50 (Mouser/DigiKey EU) [7] | – |
| Source | [1] Table 3 | [3] Table 1, p. 1 | [4] Table 2 |

I also looked at the Bosch [BMP390](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp390-ds002.pdf)
(±0.5 hPa) [8] and Infineon [DPS368](https://www.infineon.com/dgdl/Infineon-DPS368-DS-v01_00-EN.pdf) (±1 hPa) [9] and
dropped them as less accurate. I dropped the TDK [ICP-20100](https://invensense.tdk.com/products/smartpressure/icp-20100/)
[10] because it is end-of-life.

**Why the BMP581:**

- Pressure error on CO2 at 400 ppm: about ±0.4 ppm with the BME280 and about **±0.1 ppm with the BMP581**. Both are far
  below the dye's own noise, so the main gain is having a pressure value at all once the BME280 is gone.
- It has the **lowest noise** (0.08 Pa) and good short-term stability (±1.5 Pa) of the parts compared. If the sensor
  sits inside the chamber, that is enough to see a pressure step when the pump switches, which gives a pump and seal
  check. This still has to be tested.
- It is a Bosch part like the BME280, with an open-source Bosch driver.
- The LPS22DF (ST) is an equal alternative for absolute accuracy and serves as the second source.

## 3. Trade-offs and what the change needs

1. **SHT45 responds more slowly** (τ63 = 4 s vs 1 s). The closed phases last 90–180 s, so the RH slope is only delayed
   by a few seconds. In the closed chamber without airflow, diffusion slows both sensors anyway.
2. **SHT45 heater current.** The highest heater setting draws up to about 75 mA ([2] §4.9) and may run at most 10 % of
   the time. The 3.3 V LDO (AP7312, 150 mA/channel) is already tight, so use only the 20 mW or 110 mW setting until the
   LDO is upgraded.
3. **BMP581 is not specified for condensing air.** For the ppm conversion, room pressure is enough, so place it outside
   the chamber. It only needs to be inside for the pump/seal check.
4. **PCB.** Two footprints instead of one: DFN-4 for the SHT45 ([2] §5.3) and LGA-10 for the BMP581, both on 3.3 V and
   the existing I2C bus. The BMP581 SDO pin must not float ([3] §5.6): tie it to GND for address 0x46. Put the
   SHT45 in the chamber air path, away from the ESP and the LDO. The addresses (SHT45 0x44, BMP581 0x46, AS7341 0x39,
   BME280 0x76) don't clash.
5. **Firmware.** Two small drivers (Sensirion `embedded-sht` [2] §1, Bosch BMP5 API). The serial `env` command keeps its
   `T`, `RH` and `P` keys, so the scripts don't change. `P` should also be saved in the run CSVs, which it isn't yet.

**Low-risk option:** fit the SHT45 and BMP581 on the next board revision and keep the BME280 populated on the first
boards. Since all addresses differ, we can compare the sensors in the same chamber runs before removing the BME280.

## 4. Proposed validation

- Run blank closed-chamber sessions with both sets of sensors and compare the RH slope and offset.
- Compare RH and T against a reference (for example the LI-6800 used for CO2Dot calibration) at 2–3 RH levels.
- Compare pressure against a local weather station or the LI-6800 pressure reading, and log P with the pump ON and OFF
  to see whether the pump step is visible.

## References

1. Bosch Sensortec, *BME280 Combined humidity and pressure sensor – Data sheet*, BST-BME280-DS001-24, rev. 1.24,
   Feb. 2024. <https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme280-ds002.pdf>
2. Sensirion, *Datasheet SHT4x – 4th Gen. Relative Humidity and Temperature Sensor*, version 7.3, June 2026.
   <https://sensirion.com/resource/datasheet/sht4x>
3. Bosch Sensortec, *BMP581 Barometric Pressure Sensor – Datasheet*, BST-BMP581-DS004-13, rev. 1.13, April 2025.
   <https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf>
4. STMicroelectronics, *LPS22DF Datasheet*, DS13316 rev. 3, April 2025.
   <https://www.st.com/resource/en/datasheet/lps22df.pdf>
5. DigiKey, SHT45-AD1B-R2. <https://www.digikey.com/en/products/detail/sensirion-ag/SHT45-AD1B-R2/16360966>
6. DigiKey, BME280. <https://www.digikey.com/en/products/detail/bosch-sensortec/BME280/6136306>
7. Mouser EU, BMP581. <https://eu.mouser.com/en/ProductDetail/262-BMP581>
8. Bosch Sensortec, *BMP390 Digital pressure sensor – Datasheet*, BST-BMP390-DS002, rev. 1.7, March 2021.
   <https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp390-ds002.pdf>
9. Infineon, *DPS368 Digital XENSIV barometric pressure sensor – Datasheet*, v1.1, July 2019.
   <https://www.infineon.com/dgdl/Infineon-DPS368-DS-v01_00-EN.pdf>
10. TDK InvenSense, *ICP-20100 product page* (datasheet DS-000416; marked end-of-life).
    <https://invensense.tdk.com/products/smartpressure/icp-20100/>

**Datasheet downloads at a glance**

| Part | Maker | Datasheet |
|---|---|---|
| BME280 (current) | Bosch Sensortec | [bst-bme280-ds002.pdf](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme280-ds002.pdf) |
| SHT45 (proposed) | Sensirion | [SHT4x datasheet](https://sensirion.com/resource/datasheet/sht4x) |
| BMP581 (proposed) | Bosch Sensortec | [bst-bmp581-ds004.pdf](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf) |
| LPS22DF (second source) | STMicroelectronics | [lps22df.pdf](https://www.st.com/resource/en/datasheet/lps22df.pdf) |
| BMP390 | Bosch Sensortec | [bst-bmp390-ds002.pdf](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp390-ds002.pdf) |
| DPS368 | Infineon | [Infineon-DPS368-DS.pdf](https://www.infineon.com/dgdl/Infineon-DPS368-DS-v01_00-EN.pdf) |

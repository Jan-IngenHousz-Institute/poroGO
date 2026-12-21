# poroGO v2: requirements checklist for both boards

Yasar Ates, 17 December 2026. Final state 21 December 2026: rev A, released with both boards. Each line lists a
requirement, the parts that meet it and how it was checked. Boards: [kiCAD/poroGO_v2](../kiCAD/poroGO_v2/README.md).

**Sources**
- The original board plan: branch `porogo-v2`, commit b503b7a, `docs/poroGO-v2-board-plan/poroGO-v2-board-plan.md`.
  This checklist supersedes it where they differ.
- Decisions made after the plan:
  - Both boards get two CO2 LEDs and a DG4157E switch to choose between them. The plan had D3 as DNP with no switch.
    Ludovico agreed on 17 December because the 0 Ω DNP bypass is kept as a backup.
  - Proven circuits from v1, the Ambyte and the Ambit are copied exactly.
  - 17 December: board size stays 193 × 30 mm, the antenna edge is OK, and the battery is a casing topic.
    Current focus is the PCB only; the casing comes later.
  - 17 December, user review (five users, student to professor): six PCB changes approved and applied. They are the
    charge LED next to the status LED, silkscreen labels with an S/N box, I2C test pads, B.Cu kept over the top SHT45,
    and the Ambit 5 V switch on IO9. A sixth change, black soldermask, was dropped the same day: the boards stay green as on v1.
  - 18 December, review 5 (user): main battery connector J102 and Ambit B J402 move to the underside (same spots),
    the hall sensor U505 moves to the bottom edge, the top PAR sensor U3 moves to the centre line, and "Yasar Ates"
    replaces the S/N box on both boards. Parts on both sides of the main board are OK. Also decided: no conformal
    coating (regular green PCB), the flat cables are already in hand, and routing follows the original poroGO
    (`kiCAD/poroGO`) and the Ambyte board. Placement is approved by the user first; routing starts after that.
  - 18 December, routing: the main board grows from 30 to 35 mm (y 61 to 96, 2.5 mm more on each long side) to make
    room for the routing. The ESP32 stays where it is.
  - 19 to 21 December: both boards routed and checked. All main-board bolts are M3; their heads rest on the casing,
    not on the PCB.
- References: the v1 board `kiCAD/poroGO` (read only), the Ambyte, the Ambit and the actoPulserX4-48V (for the DG4157E).

**Status**

| Mark | Meaning |
|---|---|
| ✅ | In the schematic, checked |
| ✏️ | Differs from the plan on purpose |

Ref numbers: main board = `kiCAD/poroGO_v2/poroGO_bottomv2`, top board = `kiCAD/poroGO_v2/poroGO_topv2`.

---

## 1. System (both boards)

| # | Requirement | Status |
|---|---|---|
| S1 | Two boards. The main board sits under the leaf and the top board above it, joined by a 10-pin 0.5 mm flat flex cable. | ✅ main J403 / ✅ top J1 (pin order reversed, see Q2) |
| S2 | Each leaf side has its own chamber (AS7343L, BME280, SHT45, CO2 LEDs, 1.8 V LDO) and its own pump. | ✅ both |
| S3 | ✏️ Two CO2 LEDs per chamber: D2 for reflection and D3 for transmission. A DG4157E selects one. S comes from the AS734x GPIO, with a 10k pull-up to 1.8 V, so D2 is the default. A 0 Ω DNP resistor bypasses the switch to D2. | ✅ main (U506) / ✅ top (U6) |
| S4 | The CO2 LED anodes are on 3.3 V. The AS734x LDR pin is limited to 3.6 V. | ✅ both. v1 had 5 V. |
| S5 | Three I2C lines, with all pull-ups (2.2k) on the main board. Line 0 is the main chamber, hall sensor, charger and aux port. Line 1 is the top chamber. Line 2 is the PAR sensor. | ✅ main / ✅ top: R5–R8 DNP |
| S6 | The pump drivers are identical to v1: MT3608 to 20 V, LM7321, Q201 push-pull, the same values. | ✅ both, checked pin by pin against v1 |
| S7 | 0603 hand-solder footprints. | ✅ both |
| S8 | Every fitted part has an MPN and a manufacturer. | ✅ both. D201 = 1N5819W (Shenzhen Slkormicro), Q201 = ZXTC4591AMCQTA (Diodes Inc), from the v1 BOM (18 Dec). The ICs carry a datasheet URL; passives, D201 and Q201 are looked up by MPN. |
| S9 | Green soldermask as on v1, white silkscreen, ENIG, on both boards | ✅ (17 Dec: black was considered for chamber reflections and dropped. v1 and all CO2 runs used green, CO2 is a ratio to blanks, and black can cost extra.) |

## 2. Main board

### Power
| # | Requirement | Refs | Status |
|---|---|---|---|
| M1 | USB-C HRO TYPE-C-31-M-12 with 5.1k CC resistors (v1) | J101, R101, R102 | ✅ |
| M2 | USB PTC fuse MF-PSML200/6-2 | F101 | ✅ |
| M3 | USB ESD IP4234CZ6 wired as v1: a pass-through, with connector D+ on pin 1 and ESP D+ on pin 3, connector D− on pin 6 and ESP D− on pin 4 | U101 | ✅ (changed 17 Dec) |
| M4 | MP2731 charger with power path, Ambyte circuit. Charge LED, ILIM, NTC divider, D+/D− resistors DNP as on the Ambyte | U102, L101, C101–C105, D101, R103–R110 | ✅ |
| M5 | Battery: Sullins 4-pin connector, 100k NTC, PTC, slide switch, 470 µF tantalum | J102, F102, SW101, C106 | ✅ |
| M6 | Switched battery-level divider. Enable on IO42, ADC on IO16. | Q101, R111–R113, C107 | ✅ |
| M7 | 3.3 V from a MIC5219 LDO | U103, C108, C112 | ✅ |
| M8 | 5 V for the Ambits: MT3608 boost to 6.0 V, then a SIA461DJ/MIC6211/AP431 post-regulator to 5.0 V, with 470 µF | U104–U106, Q102, C111–C119, R114–R120 | ✅. The Ambyte circuit is unchanged and its rail is always on. The Ambit ports are switched after it (M27). |
| M9 | Pump 1, a v1 copy. PWM1 on IO47. | U201, U202, Q201, P201 … | ✅ |

### MCU and user interface
| # | Requirement | Refs | Status |
|---|---|---|---|
| M10 | ESP32-S3-WROOM-1-N16R2 with EN RC (10k / 1 µF) and decoupling | U301, R301, C301–C304 | ✅ |
| M11 | Reset and boot buttons, TL3301 | SW301, SW302, R302 | ✅ |
| M12 | Indicator LED IN-PI554FCH on IO45 | D301 | ✅ |
| M13 | Capacitive switch, a 10 mm pad with 510 Ω, on IO11 | E301, R303 | ✅ |
| M14 | Two 1×14 1.27 mm pin headers, DNP, carrying 28 pads | J301, J302 | ✅ |
| M15 | Test pads TX0, RX0, GND, 3V3, plus SDA1, SCL1, SDA2, SCL2 (I2C lines 1 and 2 to the top board) | TP301–TP308 | ✅ TP305–308 added 17 Dec, so you can probe the top-board buses without the cable |
| M16 | Pin map as the plan, plus IO9 = AMB_EN (M27). IO6/35/36/37 go to the headers; IO3/10/46 stay unconnected. | | ✅ checked by script |

### Ports
| # | Requirement | Refs | Status |
|---|---|---|---|
| M17 | Two Ambit ports, Molex 503480-0800, pin order as the Ambyte–Ambit connector board: 5V, 5V, GND, GND, reset_EN, Txd, Rxd, BOOT | J401, J402 | ✅ |
| M18 | Ambit A UART IO40/41 with BOOT on IO5. Ambit B UART IO17/18 with BOOT on IO7. Shared reset_EN on IO1. All have 10k pull-ups. | R401–R403 | ✅ |
| M19 | Aux port, JST SH 6: GND, 3V3, SDA0, SCL0, IO2, IO8 | J404 | ✅ |
| M20 | Flat cable to the top board, Molex 503480-1000. Pins: 1 GND, 2 PWM2, 3 VSYS, 4 GND, 5 3V3, 6 SDA1, 7 SCL1, 8 GND, 9 SDA2, 10 SCL2 | J403 | ✅ |
| M27 | ✏️ Ambit 5 V switch (closes Q4). V+5V goes through the P-FET Q401 to V+5V_AMB (J401/J402 pins 1, 2). R410 (100k) holds the gate at the source, so the switch is off. The N-FET Q402 pulls the gate low when IO9 (AMB_EN) is high. R411 (100k) holds AMB_EN low, so the Ambits stay off at boot until the firmware turns them on. The switch sits on the output side because a disabled MT3608 still passes VIN to its output. | Q401 DMG2305UX (as Q101), Q402 2N7002 (2N7002-7-F), R410, R411 | ✅ schematic + PCB 17 Dec, checked by script. Firmware: set IO9 high before talking to the Ambits. |

### Chamber and sensors
| # | Requirement | Refs | Status |
|---|---|---|---|
| M21 | AS7343L at 0x39 on line 0. 1.8 V from an XC6206 with 1 µF + 1 µF, and 2 × 2.2 µF at the AS7343 as on v1 (no 22 Ω). Same as the top board. | U501, U502, C501–C504 | ✅ (Q3 closed) |
| M22 | ✏️ D501 (D2) and D502 (D3) both fitted. DG4157E U506 (SC-70-6, DG4157EDL-T1-GE3) with 100 nF. LED_SEL from U502 GPIO with a 10k pull-up to 1.8 V. 0 Ω DNP bypass to D501. Same wiring as the top board. | U506, R503, R504, C509 | ✅ checked by script |
| M23 | BME280 at 0x76: SDO to GND, CSB to 3V3, 10 µF. Identical to v1. | U503, C505 | ✅ checked pin by pin against v1 |
| M24 | SHT45-AD1B at 0x44, 10 µF + 100 nF (as on the top board) | U504, C506, C507 | ✅ |
| M25 | TMAG5273A1 hall sensor at 0x35 on line 0. TEST pin to GND. INT on IO14 with a 10k pull-up. 100 nF. | U505, R502, C508 | ✅ |
| M26 | Charger INT on IO15 with a 10k pull-up | R104 | ✅ |

### PCB (main board)
| # | Requirement | Status |
|---|---|---|
| P1 | ✏️ Outline: 183 × 35 mm rectangle plus the v1 chamber tab (10 × 15 mm), 193 mm in total. The plan had 30 mm; 35 mm since 18 Dec. | ✅ x 23.4–216.5, y 61.0–96.0 |
| P2 | Seven M3 holes (3.2 mm) as in the plan figure, all bolts M3. Pump holes MH201–205 kept from v1 (4.0 mm outlet + four 1.7 mm). | ✅ H1–H7. ✏️ H5/H6 moved 0.45 mm back to clear v1's C203. Copper cleared under the bolt heads where routing allowed; the heads rest on the casing, so this is not required. |
| P3 | ✏️ Parts on the top side (F.Cu), except battery connector J102 and Ambit B connector J402 on the underside (review 5, 18 Dec) | ✅ |
| P4 | Block order from the back: USB → LED, buttons, capacitive switch → ESP32 across the board with headers on both sides → charger, battery, switch, 3.3 V → 5 V and aux J404 → pull-ups → connector line J401 / J403 / J402 with the test pads → pump → hall → chamber | ✅ Some parts sit up to 4 mm outside their block (6 mm for the battery connector). Round 4 (17 Dec) moved the Ambit connectors into the J403 line. |
| P5 | Antenna flush with a long edge. Copper-free under the antenna plus 2 mm each side, on all layers. | ✅ project footprint `ESP32-S3-WROOM-1_EdgeAntenna`, whose keepout is 22 × 6 mm instead of KiCad's 48 × 21 mm |
| P6 | Pump section and chamber at their v1 positions. Boost converters and the charger kept away from the chamber end. | ✅. ✏️ D502 is 0.8 mm forward and C508 is 3 mm up, both clear of H7. |
| P7 | SHT45: no copper under the sensor except its pads | ✅ rule area with no pour and no vias, on all layers |
| P8 | Board matches the schematic (parity) and DRC passes | ✅ 21 Dec: 0 errors, 0 unconnected, 0 parity issues. Three warnings left, all intended: Q102, J301 and J302 differ from their library footprints. |
| P9 | Placement approved by the user before routing | ✅ review rounds 1–5 and the user review (17–18 Dec), then routed (19–21 Dec) |
| P10 | Connector directions: the cable goes in on the mounting-pad side, as on the Ambit boards. The three flat-cable connectors stand in one line at J403's x: J403 in the centre, J401 (Ambit A, top side) right next to it at y 71.3, J402 (Ambit B) directly under J401 on the underside (18 Dec, review 5b). All open toward the front (+x, chamber end), the opposite of top J1. 4 mm in front of J401/J402 and 1 mm behind all three (latch) are kept free. Aux J404 opens out of the bottom edge, behind J402. The USB opening faces the back. | ✅ (round 4, 17 Dec; Ambit A/B stacked 18 Dec). Slide switch SW101 kept as on the Ambyte (19 Dec). |
| P11 | Battery connector J102 outline = Sullins SWR201-S04-SA drawing (9.9 × 4.6 mm, pin row 1.7 mm from the back face), body on the board | ✅ fixed 17 Dec, library footprint too |
| P12 | Both indicator LEDs at the back, in one row, so one light window shows status and charging. Charge LED D101 sits next to status LED D301, with R103 beside it. MP_VREF and STAT run back from the charger. | ✅ 17 Dec |
| P13 | Silkscreen for users: board name "poroGO v2 MAIN", "rev A 2026-12" and "JII-YA" (S/N box removed 18 Dec; name text changed from "Yasar Ates" 18 Dec). Labels: USB, PWR, BOOT, RST, STAT, CHG, + BAT, AMBIT A, AMBIT B, TOP BOARD, AUX, TX/RX/GND/3V3, SDA1/SCL1/SDA2/SCL2 and PUMP. Pin-1 dots at J401/J402/J403. Test pads show their function instead of a reference. | ✅ 17 Dec. No label overlaps a pad, a part or other text. |
| P14 | Ambit switch placed next to its 5 V source (C119), outside the cable keep-outs. I2C test pads as a 2 × 2 block where lines 1/2 pass between the ESP32 and J403. | ✅ 17 Dec |
| P15 | Review 5 (18 Dec): battery connector J102 on the underside, same spot, latch still at the bottom edge (pin 1 now at x 91.4), "+ BAT" on B silk. Ambit B J402 on the underside, opening +x, "AMBIT B" + pin-1 dot on B silk. Review 5b: J401 (F) moved from the top edge to y 71.3 (0.5 mm from J403) and J402 (B) stacked directly under it; the pull-ups R403 and R406-R409 moved to the top edge in line with R404/R405/R401. Hall U505 at the bottom edge, same x 193.4 (magnet goes on the bottom-edge side of the top part), C508 above it. | J102, J401, J402, U505, C508, R403, R406-R409 | ✅ DRC 0 errors, parity 0, board-to-board pin check passes |

## 3. Top board

| # | Requirement | Refs | Status |
|---|---|---|---|
| T1 | Chamber spectrometer AS7343L on line 1 (same footprint as the AS7341) | U1 | ✅ value + MPN AS7343 (the symbol drawing is the pin-compatible AS7341 one) |
| T2 | PAR spectrometer AS7343L on line 2, facing up under a diffuser. LDR not connected, GPIO to GND. | U3 | ✅ value AS7343, GPIO to GND, on the up-facing side (B.Cu); on the board centre line (y 78.5) and 3 mm forward (x 200.2) since 18 Dec, C21 with it |
| T3 | BME280 at 0x76 on line 1 with 10 µF. Identical to v1. | U2, C20 | ✅ checked pin by pin against v1 |
| T4 | SHT45 at 0x44 with 10 µF + 100 nF | U5, C15, C16 | ✅ |
| T5 | 1.8 V XC6206 with 1 µF + 1 µF, and 2 × 2.2 µF at the AS734x (v1) | U4, C17, C18, C9, C10 | ✅ same as the main board (Q3 closed) |
| T6 | D2 + D3 with the DG4157E: A = LDR, B1 = D2 (default), B0 = D3, S = LED_SEL with a 10k pull-up to 1.8 V, V+ = 3V3 with 100 nF, R1 0 Ω DNP bypass | U6, R1, R2, C19 | ✅ checked pin by pin from the netlist (17 Dec) |
| T7 | Pump 2, a v1 copy. PWM pull-up 10k. Pump power from VSYS over the cable. | U201 … P201 | ✅ checked pin by pin against v1 |
| T8 | Flat cable connector Molex 503480-1000 replacing the 8-pin JST J1. Its pinout must meet J403 pin for pin through the chosen cable (see Q2). | J1 | ✅ on the up side, pin order reversed for the same-side cable; board-to-board pin check passes |
| T9 | No I2C pull-ups fitted (main board has them) | R5–R8 DNP | ✅ |
| T10 | MPN, Manufacturer and Datasheet on every part | | ✅ D201/Q201 as on the main board (S8), 18 Dec |
| T11 | PCB: delete the 8 leftover footprints J1, R1, R2, C16, C15, U3, C14, C13, then update from the schematic | | ✅ re-placed 17 Dec, parity 0. DRC: 8 GND thermal-spoke errors in tight spots, fixed during routing. |
| T12 | Copper at least 0.5 mm from the board edge, as on the main board (the rule was 0.01 mm, so the pours ran to the milled edge) | U3, C21, C17 | ✅ fixed 17 Dec: rule 0.5 mm, pours 0.53 mm; U3 + C21 0.5 mm and C17 0.25 mm inward |
| T13 | Measured leaf patch: the top chamber covers it, so it is dark during a measurement | | ✅ intended (user 17 Dec), no window in the top board |
| T14 | 3D bodies for the AS7343L and SHT45 (both boards), for placement checks | U1, U3, U5 / U502, U504 | ✅ simple bodies from the datasheet sizes; no vendor model at hand |
| T15 | SHT45: no copper under the sensor on F.Cu, In1 and In2. The up-side B.Cu GND pour stays over it, so no light reaches the dark chamber through bare FR4. | U5 | ✅ 17 Dec |
| T16 | Silkscreen on the up side (B, the side seen when the casing is open): "poroGO v2 TOP", "rev A 2026-12", "JII-YA" (below U3, was "Yasar Ates" until 18 Dec; S/N box removed 18 Dec), PAR at U3, and MAIN with a pin-1 dot at J1. Leaf side: PUMP. | | ✅ 17 Dec, 18 Dec |

## 4. Checked against v1 (the original single board)

All three were compared pin by pin from the netlists (17 December):
- **BME280:** identical on both boards. GND 1/7, CSB 3V3, SDI SDA, SCK SCL, SDO GND (0x76), VDDIO/VDD 3V3.
- **AS734x (chamber):** VDD 1.8 V, SCL, GND, LDR to the LED cathode, PGND, SDA, INT not connected. These are identical to v1. GPIO now drives the LED switch; v1 left it unconnected.
- **Pump block:** all 26 parts are the same value, the same connection and the same footprint type, on both boards. The only changes are hand-solder pads, and the pump supply is VSYS instead of USB V+.

Intended differences from v1:
- 3.3 V LED anodes; v1 had 5 V.
- AS7343L instead of AS7341.
- XC6206 instead of v1's AP7312.
- Ambit port pin order from the Ambyte connector board. v1's J1 was DNP with Rxd/Txd not connected.

## 5. Open questions

| # | Question |
|---|---|
| Q1 | ✅ Closed 17 Dec: AS7343L confirmed by Ludovico. Order code AS7343L-DLGM (7" reel; AS7343L-DLGT = 13" reel), set on main U502 and top U1/U3. The old placeholder AS7343-DLGM was the 14-channel AS7343. |
| Q2 | ✅ Closed 17 Dec: same-side contact FFC in an S-bend (J403 → top J1, 12.4 mm). Top J1 pin order reversed (main pin 1 ↔ top pin 10). |
| Q3 | ✅ Closed 17 Dec: v1 supply (2 × 2.2 µF, no 22 Ω) on both boards, for identical chambers. |
| Q4 | ✅ Closed 17 Dec: switch on the Ambit 5 V output, enabled by IO9 (AMB_EN), off by default (M27). |
| Q5 | ✅ Closed 21 Dec: IO47/IO48 are fine for the pump PWM. They are not in the ESP32-S3 power-up glitch table (chip datasheet v2.2, Table 2-2), and on the N16R2 module they are 3.3 V pins (only N16R16VA runs them at 1.8 V). The pump circuit is a v1 copy (S6): the PWM is RC-filtered (R211/C208/R212/C204) into the MT3608 FB through R210, so the pin needs a full 3.3 V swing, as on v1 (C3 GPIO21). Pump supply: pin low = 21.8 V (pump 100 %), pin high 3.3 V = boost idle (pump off), floating at boot with the 10k pull-up = about 5.8 V; a 1.8 V pin would leave 11 V (pump never off). Firmware: drive IO47/IO48 high at start, as v1 does. |

## 6. Notes for the quick-start and assembly docs (from the user review)

- **Charging and the power switch:** SW101 disconnects the battery from the charger, so with the switch OFF and
  USB plugged in, the board runs from USB and the battery does **not** charge. To charge, switch ON with USB in.
  This is the proven Ambyte circuit, so it is documented, not changed.
- **LEDs:** STAT (D301, RGB) is the firmware status LED. CHG (D101) is the charger LED, driven by the MP2731 itself.
- **AS7343L supply risk:** each device needs three (main U502, top U1, top U3). Stock was thin on 17 Dec: DigiKey
  about 234, RS "intend to remove", Avnet 112 weeks lead time. Buy the parts for all planned devices early.
- **Flat cable:** the 10-pin FFC runs in an S-bend from J403 to top J1. If the casing hinges the top board, the
  cable bends every time the chamber opens. The cables are already in hand (18 Dec); check the bend with the casing.
- **Assembly order** (agree with whoever assembles): the top board has parts on both sides. Solder the B side
  first (U3, C21, J1: three parts). After that the board no longer lies flat on a hotplate, so do the leaf side
  (F) with hot air or in a reflow oven. The main board has two parts on the underside since 18 Dec: battery
  connector J102 (through-hole, hand-solder last) and Ambit B J402 (SMD, solder it by hand after the F side).
- **No conformal coating** (decided 18 Dec): regular green PCB, as v1.

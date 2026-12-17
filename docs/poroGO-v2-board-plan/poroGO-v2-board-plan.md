# poroGO v2 electronics plan

Yasar Ates, 16 December 2026. Revised 17 December 2026 with the decisions of Ludovico Caracciolo.

Nothing is ordered yet. The part numbers are proposals and the board layouts are a starting placement.

## Summary

poroGO v1 is one board with an ESP32-C3. It measures RH and CO2 on the lower side of a clamped leaf and runs from USB only.

v2 measures both leaf sides, runs from a battery, and reads two Ambits:

- **Two boards.** The main board is under the leaf and the top board is above it. A flat flex cable connects them. Each side has its own chamber sensors and its own pump, so transpiration and assimilation can be measured per leaf side.
- **MCU, battery and rails from the Ambyte.** ESP32-S3 module, MP2731 charger, battery connector, power switch, indicator LED, 3.3 V and 5 V regulators. These circuits are proven and their firmware exists.
- **Two Ambit ports.** Each port has its own UART and the same 8-pin flat cable as the Ambit.
- **One spectrometer type.** All three spectrometers are AS7343L. One reads the CO2 dye on the main board, one reads the dye on the top board, and one faces up and measures PAR the way the miniQin does.
- **Hall sensor.** It sits on the main board after the pump and detects when the clamp closes, so a measurement can start on its own.
- **User interface.** One capacitive switch next to the ESP32 and one indicator LED.
- **Access for debugging.** An aux port for an external sensor, and two unpopulated pin headers that bring out most ESP32 pins.

## Changes from the 16 December draft

| Topic | Draft | Now |
|---|---|---|
| Spectrometers | AS7341, 3 pieces | AS7343L, 3 pieces. Same footprint, and the same part as on the Ambit. |
| Top board | Pump and chamber sections copied from the main board | The current top board layout stays. Added: the PAR sensor, the BME280 beside the SHT45, and the flat-cable connector. |
| Second LED D3 | On both boards, chosen by an analog switch | Main board only, in parallel with D2, not fitted (DNP). No switch. |
| External port | ActoPulser LED panel | Two Ambit ports. The ActoPulser port, its buffers and its level shifter are dropped. |
| 3.3 V | TPS63802 buck-boost | MIC5219 LDO, as on the Ambyte |
| 5 V | MT3608 boost, switched, for LEDs and ActoPulser logic | MT3608 boost with post-regulator, as on the Ambyte, for the Ambits |
| Battery level | Optional divider | Switched divider, as on the Ambyte |
| User interface | 3 touch pads, 1 status LED, 4 progress LEDs | 1 capacitive switch, 1 indicator LED |
| ESP32 pins | 6 test pads | Test pads, plus two 1x14 pin headers at 1.27 mm (DNP) |
| I2C | Three buses | Three lines, unchanged. New pins. |

The C12 / C14 conflict with the M2 lid screw is gone. It came from copying the main chamber onto the top board.

Three source notes in the draft's parts table were wrong and are corrected below. The Ambyte LED is an Inolux IN-PI554FCH, not an SK6812. The Ambyte buttons are through-hole, not TL3301. v1 makes 1.8 V with an AP7312, not an XC6206.

## Decided

These are the answers to the seven points of the draft.

1. **Battery.** Yes, a 1S LiPo of about 2000 mAh on the 4-pin connector of the Ambyte. The NTC is 100k, which the Ambyte charger circuit is drawn for, not 10k as in the draft. Charging is over USB-C only, without the Ambyte's solar input.
2. **Board size.** 193 x 30 mm is the starting point.
3. **ActoPulser.** Dropped. The two Ambit ports take its place.
4. **Humidity.** Both sensors in each chamber, BME280 and SHT45.
5. **Cable between the boards.** Flat flex cable, 10 pins.
6. **PAR.** AS7343L facing up on the top board, read and calibrated as on the miniQin.
7. **Part list.** Updated in the next section.

## Still open

- **Current of two Ambits.** Not measured. It sets the runtime and the load on the 5 V rail. Measure it on an Ambyte.
- **5 V rail always on.** The Ambyte has no enable for it. One spare GPIO as an enable would save battery while no Ambit measures.
- **Pump PWM pins.** Check IO47 and IO48 against the power-up glitch table in the ESP32-S3 datasheet.
- **Board size.** The back of the board carries fewer parts than in the draft, so the board may get shorter during placement.

## Proposed parts

"From v1" means the part is on the current poroGO board. "From Ambyte" means it is on the Ambyte board.

| Function | Proposed part | Qty | Source |
|---|---|---|---|
| MCU | Espressif ESP32-S3-WROOM-1-N16R2 | 1 | from Ambyte |
| Spectrometer (CO2 dye x2, PAR x1) | ams-OSRAM AS7343L | 3 | from Ambit |
| RH / T / pressure, fast | Bosch BME280 | 2 | from v1 |
| RH / T, accurate | Sensirion SHT45 | 2 | new |
| Clamp detection | TI TMAG5273A1 hall sensor + small magnet | 1 | new |
| CO2 LED | ams-OSRAM LS R976-NR-1 | 2 fitted (D2 on each board), 1 DNP (D3) | from v1 |
| Battery | 1S LiPo, about 2000 mAh, with 100k NTC. Final size set by the casing. | 1 | new |
| Battery connector | Sullins SWR201-NRTN-S04-SA-WH, 4 pin, 2 mm | 1 | from Ambyte |
| Charger with power path | MPS MP2731GQC | 1 | from Ambyte |
| Power switch | C&K OS102011MA1Q slide switch | 1 | from Ambyte |
| PTC fuse (battery, USB) | Bourns MF-PSML200/6-2 | 2 | battery fuse from Ambyte, USB fuse new |
| 3.3 V regulator | Microchip MIC5219-3.3YM5 | 1 | from Ambyte |
| 1.8 V regulator | Torex XC6206P182 | 2 | new |
| Boost converter (2x 20 V pump, 1x 6 V) | MT3608 | 3 | from v1 / Ambyte |
| 5 V post-regulator | Vishay SIA461DJ P-MOS, Microchip MIC6211 op amp, Diodes AP431 reference | 1 each | from Ambyte |
| Bulk capacitor (5 V, battery line) | KEMET T495X477K010ATE100, 470 uF | 2 | from Ambyte |
| Pump driver amplifier | TI LM7321 | 2 | from v1 |
| Piezo pump | Murata MZB1001T02 | 2 | from v1 |
| Indicator LED | Inolux IN-PI554FCH | 1 | from Ambyte |
| USB-C connector | HRO TYPE-C-31-M-12 | 1 | from v1 / Ambyte |
| USB ESD protection | Nexperia IP4234CZ6 | 1 | from v1 |
| Ambit connector | Molex 503480-0800, 0.5 mm, 8 pin | 2 | from Ambit |
| Board-to-board connector | Molex 503480 series, 0.5 mm, 10 pin + flat flex cable | 2 | new |
| Aux connector | JST SH, 6 pin | 1 | new |
| ESP32 pin headers | 1x14, 1.27 mm | 2 DNP | new |
| Reset / boot buttons | E-Switch TL3301 | 2 | new |

Resistors and capacitors are standard 0603 parts.

## System overview

![System overview](fig1_system.png)

Rails by colour:

| Colour | Rail |
|---|---|
| Red | USB 5 V |
| Orange | Battery / system rail, 3.0 to 4.4 V |
| Blue | 3.3 V |
| Light blue | 1.8 V |
| Purple | 5 V for the Ambits |
| Green | 20 V pump drive |

## Design decisions

| Topic | Choice | Reason |
|---|---|---|
| MCU | ESP32-S3-WROOM-1-N16R2 | Enough GPIO for three I2C lines, two Ambit UARTs, two pumps and the capacitive switch. Native USB, no USB-UART chip. Same module as the Ambyte, so its circuits and firmware modules can be reused. |
| CO2 | AS7343L + dye film + red LED per chamber | The method works on v1. The channels change: v1 uses 630 nm over 515 nm, and the closest AS7343L channels are 640 nm and 515 nm. The dye needs a new calibration. |
| LEDs for CO2 | D2 (reflection) on both boards. D3 (transmission) on the main board only, in parallel with D2, DNP. | D3 keeps the transmission option open without a switch. If both are fitted they share the AS7343L LED current, so fit one or the other for a clean comparison. The LED anodes go to 3.3 V, because the LED pin of the AS7341 tolerates 3.6 V at most. Check the same limit for the AS7343L. |
| Chambers | Same sensors on both leaf sides, each board with its own placement | The top board is already drawn and stays as it is. The two chambers are not mirror copies, so each needs its own calibration. |
| RH, T, pressure | BME280 + SHT45 in each chamber | The BME280 responds in about 1 s, which 5 to 10 s RH slopes need. It also gives pressure for a pump and seal check. The SHT45 is slower, about 4 s, but more accurate for absolute RH and VPD. |
| PAR | AS7343L on the top board, facing up, under a diffuser, read as on the miniQin | PAR is a weighted sum of the 12 filter channels. Each channel is first divided by gain and integration time. The weights come from a linear regression against a reference PAR sensor and are stored on the device. The fit depends on the diffuser, so poroGO needs its own. |
| I2C | Three lines, pull-ups on the main board | The AS7343L has one fixed address (0x39) and there are three of them. The ESP32-S3 has two hardware I2C controllers, so firmware switches one controller between two lines or runs one line in software. |
| Clamp detection | TMAG5273 hall sensor on the main board, after the pump, + magnet in the lever | It reads field strength, so firmware can tell open, closed and "leaf inside". Its interrupt can wake the MCU. |
| Battery charging | MP2731 charger with power path, Ambyte circuit | The device runs from USB and charges at the same time. The battery covers pump and WiFi peaks, so a 0.5 A laptop USB port is enough. |
| Power switch | Slide switch in the battery line, as on the Ambyte | It disconnects the battery from the board for storage. |
| 3.3 V | MIC5219 LDO, as on the Ambyte | One proven part. It droops when the battery is nearly empty. |
| 5 V | MT3608 boost to 6 V, then a P-MOS post-regulator to 5.0 V, as on the Ambyte | This is the supply the Ambits already run from. The post-regulator removes the boost ripple. |
| Pumps | One piezo pump per board, 20 V driver as v1 | Each side flushes its own chamber. |
| User interface | One capacitive switch next to the ESP32, one indicator LED | The switch works through the casing wall, so there is no hole and no water path. The LED is off during spectral readings. |
| Ambit ports | Two 8-pin 0.5 mm flat cables, one UART each | The connector pin order is the one of the Ambyte-Ambit connector board, so the same cables fit: 5 V, 5 V, GND, GND, reset_EN, Txd, Rxd, BOOT. With one UART per port, firmware can read both Ambits at the same time. |
| Aux port | 6-pin JST SH: GND, 3.3 V, I2C, 2 analog inputs | For an external sensor, for example a reference quantum sensor during the PAR calibration. |
| ESP32 pin headers | Two 1x14 headers, 1.27 mm, not populated | They sit beside the module, level with its side pads, which have the same 1.27 mm pitch. They bring out 28 of the 40 pads. |
| Board-to-board | 10-pin 0.5 mm flat flex cable | A flat cable bends better through the lever hinge than single wires. Pins: GND, PWM2, VSYS, GND, 3.3 V, SDA1, SCL1, GND, SDA2, SCL2. |
| Antenna | Module across the board, antenna flush with a long edge, copper-free block only under the antenna | No trace passes near the antenna, and nothing sits in front of it. In the casing, that edge gets a plastic wall only, with no metal or battery next to it. |
| Assembly | 0603 hand-solder footprints, main board parts on one side | Assembled in the lab with a hotplate and reflow oven. |

## Power

```
USB-C 5 V -> PTC fuse -> ESD -> MP2731 charger --+-- system rail 3.0-4.4 V
                                     |           |
 battery 1S LiPo -> PTC -> slide switch          +-- MIC5219 -> 3.3 V -> MCU, sensors, CO2 LEDs, indicator LED
                     |                           |                    -> 1.8 V LDO on each board -> AS7343L
                     +-> battery level divider   +-- MT3608 -> 6 V -> post-regulator -> 5.0 V -> Ambit A, Ambit B
                                                 +-- MT3608 -> 20 V -> pump 1
                                                 +-- flat cable -> top board MT3608 -> 20 V -> pump 2
```

Estimated battery current. The pump current is not measured yet, and the Murata datasheet gives no value.

| Load | Typical | Peak |
|---|---|---|
| ESP32-S3, radio idle | 60 mA | 355 mA (WiFi transmit) |
| Two pumps, about 50 % duty | 160 mA | 320 mA |
| Sensors and CO2 LED pulses | 10 mA | 45 mA |
| Indicator LED, dimmed | 2 mA | 20 mA |
| **Total without Ambits** | **about 230 mA** | **about 0.75 A** |
| Two Ambits | to measure | to measure |

With 2000 mAh this gives about 8 h of continuous measuring without Ambits. Two Ambits shorten it.

## Pin map (ESP32-S3)

Functions that also exist on the Ambyte keep their Ambyte pin, so its firmware modules can be reused. RX and TX are named from the ESP32 side. The Ambyte schematic names them from the Ambit side, so its `Txd1` is RX here.

| GPIO | Use | As on the Ambyte |
|---|---|---|
| 39 / 38 | I2C line 0, SDA / SCL: main chamber, hall sensor, charger, aux port | yes |
| 21 / 4 | I2C line 1, SDA / SCL: top board chamber | yes |
| 12 / 13 | I2C line 2, SDA / SCL: PAR sensor | |
| 40 / 41 / 5 | Ambit port A: RX / TX / BOOT | yes |
| 17 / 18 / 7 | Ambit port B: RX / TX / BOOT | yes |
| 1 | reset_EN, shared by both Ambits | yes |
| 47 / 48 | Pump 1 / pump 2 PWM | |
| 11 | Capacitive switch | |
| 45 | Indicator LED data | yes |
| 14 / 15 | Hall interrupt / charger interrupt | |
| 16 / 42 | Battery level input / divider enable | yes |
| 2 / 8 | Aux analog inputs | |
| 20 / 19 | USB D+ / D- | yes |
| 0 | Boot button | yes |
| 43 / 44 | Debug serial TX / RX, on test pads | |
| 6, 35, 36, 37 | Spare, on the pin headers | |
| 3, 9, 10, 46 | Spare, not on the headers | |

I2C addresses on line 0: AS7343L 0x39, SHT45 0x44, BME280 0x76, TMAG5273 0x35, MP2731 0x4B. A sensor on the aux port must not use one of these.

## Board layouts

These placements are a first proposal. The final positions come out of the KiCad workflow described below.

### Main board

![Main board block layout](fig2_bottom_board_layout.png)

193 x 30 mm, all parts on one side. From the back:

1. USB-C with fuse and ESD protection.
2. Indicator LED, reset and boot buttons, and the capacitive switch next to the ESP32.
3. The ESP32-S3 module across the board, with a pin header footprint on each side.
4. Charger, battery connector, power switch, aux port and 3.3 V regulator.
5. The 5 V supply between the two Ambit connectors, one at each long edge.
6. I2C pull-ups, test pads and the connector to the top board.
7. The pump section, unchanged from v1.
8. The hall sensor.
9. The chamber section: AS7343L, D2, D3 (DNP), BME280, SHT45 and the 1.8 V regulator.

The antenna sits at one long edge. Only the area under it, plus 2 mm on each side, is copper-free on all layers. Traces from the back to the front run in a 4.5 mm channel beside the far end of the module.

### Top board

![Top board block layout](fig3_top_board_layout.png)

The side facing the leaf keeps the current layout: pump 2 with its 20 V driver, the chamber sensors and the 1.8 V regulator. Two things change there. The spectrometer becomes an AS7343L, and a BME280 joins the SHT45 in the chamber window. The I2C pull-ups are on the main board.

The side facing up carries the flat-cable connector, in the place of the JST connector, and the PAR sensor under a diffuser window in the lid.

## KiCad workflow to test

We want to try a new way of working on the main board, together. If it works, the top board follows the same way.

1. **Project.** Yasar adds the existing v2 KiCad files to the repo. Claude builds the main board project from them and from the Ambyte, v1 and Ambit circuits. ERC must pass.
2. **Outline.** Claude draws the board outline and the mounting holes.
3. **First placement.** Claude loads all parts on the board and places them as in the figure.
4. **Manual moves.** Yasar or Ludovico moves the parts in KiCad and saves the file.
5. **Proposal.** Claude reads the saved positions and proposes changes that improve the board or make routing easier. Nothing moves until the proposal is accepted.
6. **Routing.** Claude routes the accepted placement. DRC must pass and the board must match the schematic.
7. **Review.** We list what worked and what did not, and decide whether this becomes a reusable skill.

KiCad 10 runs ERC, DRC and the schematic comparison from the command line, so every step can be checked. No autorouter is installed. How to route is decided in step 5, once the placement is known.

## Risks

- **Pump current.** Not measured. It sets the battery runtime and the margin of the 20 V boost.
- **PAR.** The value is only as good as the calibration with the final diffuser.
- **Capacitive switch.** The casing wall over it must be 1.5 mm or thinner, with no air gap. Test this on the first casing print.
- **Heat next to the chamber.** The boost converters and the charger stay away from the chamber end, because they would bias the temperature and RH readings.
- **Casing.** It needs a longer and wider body, a plastic-only wall at the antenna edge, a battery pocket, a slide switch opening, two slots for the Ambit cables, a light pipe, the magnet in the lever, and the flat cable path through the hinge.

## Next steps

1. Measure the Ambit current on an Ambyte and choose the battery pack.
2. Datasheet check of the new parts: AS7343L, SHT45, TMAG5273, XC6206, flat-cable connectors.
3. Main board in KiCad with the workflow above.
4. Top board: AS7343L, BME280, PAR sensor and flat-cable connector.
5. Casing update for the longer board, the battery and the Ambit cables.
6. Firmware: three I2C lines, two Ambit UARTs, charger, capacitive switch, hall wake-up, PAR weights. The LED current setting in the AS7343 driver is still marked as unverified against the datasheet.
7. First boards: measure pump, Ambit and battery current, sensor response times and the capacitive switch.

The figures are drawn by `make_figures.py` in this folder. To change a block, edit its position there and run the script.

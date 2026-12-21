# poroGO v2 main board (rev A)

The main board sits under the leaf. It has the ESP32-S3, USB-C with battery charging, pump 1, the lower-leaf chamber,
two Ambit ports and the connector to the top board. Overview, ordering and assembly: [../README.md](../README.md).

![Top side](doc/main_board_3d_top.png)
![Underside](doc/main_board_3d_bottom.png)

## Files

| File | Contents |
|---|---|
| `poroGO_bottomv2.kicad_pro`, `.kicad_sch`, `.kicad_pcb`, `.kicad_dru` | KiCad 10 project. The `.kicad_dru` holds the AISLER rules. |
| `lib/` | Project footprints (`poroGO_alt.pretty`), symbols (`poroGO_alt.kicad_sym`) and 3D models |
| [doc/main_schematic_v2.pdf](doc/main_schematic_v2.pdf) | Schematic |
| [doc/assembly_top.pdf](doc/assembly_top.pdf), [doc/assembly_bottom.pdf](doc/assembly_bottom.pdf) | Assembly drawings, bottom view mirrored |
| [../bom/poroGO_v2_bom_main.csv](../bom/poroGO_v2_bom_main.csv) | Parts list |

Board: 193 x 35 mm, 4 copper layers, 1.6 mm. Seven M3 holes (H1 to H7). The bolt heads rest on the printed casing,
not on the PCB.

## Circuit blocks

| Block | Parts | Notes |
|---|---|---|
| USB-C | J101, F101, U101 | 5.1k CC resistors, PTC fuse, ESD pass-through as on v1 |
| Charger and battery | U102 MP2731, J102, SW101, F102, C106 | Power-path charger from the Ambyte. Battery connector J102 is on the underside. |
| 3.3 V | U103 MIC5219 | |
| 5 V for the Ambits | U104 MT3608 to 6.0 V, then Q102, U105, U106 to 5.0 V. Q401 switch on IO9. | Ambyte circuit. The Ambit ports stay off until IO9 goes high. |
| Battery level | Q101, R111 to R113 | Divider switched by IO42, read on IO16 |
| MCU | U301 ESP32-S3-WROOM-1-N16R2 | Antenna on the board edge with a copper-free keep-out |
| Buttons, LEDs, touch | SW301, SW302 (reset, boot), D301 status RGB LED, D101 charge LED, E301 touch pad | D101 is driven by the charger itself |
| Pump 1 | U201 MT3608, U202 LM7321, Q201, P201 (Murata MZB1001T02) | v1 circuit with the same values, up to 21.8 V |
| Chamber | U502 AS7343L, D501/D502 CO2 LEDs, U506 LED switch, U501 1.8 V LDO, U503 BME280, U504 SHT45 | D501 (reflection) is the default LED. R504 (0 ohm, DNP) bypasses the switch. |
| Hall sensor | U505 TMAG5273A1 | On the bottom edge, for the casing magnet |

## Connectors

| Ref | Part | Pins |
|---|---|---|
| J101 | USB-C, HRO TYPE-C-31-M-12 | Power and USB to the ESP32 |
| J102 | Sullins SWR201-NRTN-S04-SA-WH, underside | Battery with 100k NTC |
| J401 | Molex 503480-0800 | Ambit A: 1 5V, 2 5V, 3 GND, 4 GND, 5 reset_EN, 6 TxD, 7 RxD, 8 BOOT |
| J402 | Molex 503480-0800, underside | Ambit B, same pin order |
| J403 | Molex 503480-1000 | Top board: 1 GND, 2 PWM2, 3 VSYS, 4 GND, 5 3V3, 6 SDA1, 7 SCL1, 8 GND, 9 SDA2, 10 SCL2 |
| J404 | JST SH 6-pin | Aux: GND, 3V3, SDA0, SCL0, IO2, IO8 |
| J301, J302 | 1 x 14, 1.27 mm, not fitted | Spare ESP32 pins |
| Test pads | | TX, RX, GND, 3V3, SDA1, SCL1, SDA2, SCL2 |

## ESP32-S3 pin map

| IO | Net | Use |
|---|---|---|
| 0 | BOOT | Boot button |
| 1 | AMB_RST | reset_EN of both Ambit ports |
| 2, 8 | AUX_A1, AUX_A2 | Aux port J404 |
| 4, 21 | SCL1, SDA1 | I2C line 1, top chamber |
| 5, 7 | AMBA_BOOT, AMBB_BOOT | BOOT of Ambit A and B |
| 6, 35, 36, 37 | IO6, IO35 to IO37 | Spare, on the headers |
| 9 | AMB_EN | Ambit 5 V switch, high = on |
| 11 | TOUCH | Touch pad E301 |
| 12, 13 | SDA2, SCL2 | I2C line 2, PAR sensor on the top board |
| 14 | HALL_INT | Hall sensor interrupt |
| 15 | CHG_INT | Charger interrupt |
| 16 | VBAT_ADC | Battery voltage |
| 17, 18 | AMBB_RX, AMBB_TX | Ambit B UART |
| 38, 39 | SCL0, SDA0 | I2C line 0: chamber, hall sensor, charger, aux port |
| 40, 41 | AMBA_RX, AMBA_TX | Ambit A UART |
| 42 | BAT_MEAS_N | Battery divider: low = on. For off, set the pin as input, R111 then holds the P-FET gate at VBAT. |
| 45 | LED_DIN | Status RGB LED |
| 47 | PWM1 | Pump 1, inverted (high = off) |
| 48 | PWM2 | Pump 2 on the top board, inverted |

IO3, IO10 and IO46 are not connected. All I2C pull-ups (2.2k) are on this board.

I2C addresses on line 0: AS7343L 0x39, BME280 0x76, SHT45 0x44, TMAG5273 0x35, MP2731 charger 0x4B.

## Use notes

- SW101 disconnects the battery. With the switch off and USB plugged in, the board runs from USB and the battery
  does not charge. Switch on with USB plugged in to charge.
- STAT (D301) is the firmware status LED. CHG (D101) belongs to the charger.

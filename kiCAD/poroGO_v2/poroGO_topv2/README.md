# poroGO v2 top board (rev A)

The top board sits above the leaf with its parts facing down toward it. It has the upper-leaf chamber, pump 2 and a
PAR sensor that looks up through a diffuser. Power, I2C and the pump PWM come from the main board over the FFC.
Overview, ordering and assembly: [../README.md](../README.md).

![Leaf side](doc/top_board_3d_top.png)
![Up side](doc/top_board_3d_bottom.png)

## Files

| File | Contents |
|---|---|
| `poroGO_topv2.kicad_pro`, `.kicad_sch`, `.kicad_pcb`, `.kicad_dru` | KiCad 10 project. The `.kicad_dru` holds the AISLER rules. |
| `poroGO_top.pretty/`, `poroGO_top.kicad_sym`, `3dmodels/` | Project footprints, symbols and 3D models |
| [doc/poroGO_top_schematic.pdf](doc/poroGO_top_schematic.pdf) | Schematic |
| [doc/assembly_top.pdf](doc/assembly_top.pdf), [doc/assembly_bottom.pdf](doc/assembly_bottom.pdf) | Assembly drawings, bottom view mirrored |
| [../bom/poroGO_v2_bom_top.csv](../bom/poroGO_v2_bom_top.csv) | Parts list |

Board: 60 x 25 mm, 4 copper layers, 1.6 mm. Four M2 holes (MH1 to MH4). The leaf side is F, the up side is B.
The board has no window: the top chamber covers the measured leaf patch, so the patch is dark during a measurement.

## Circuit blocks

| Block | Parts | Notes |
|---|---|---|
| Chamber (leaf side) | U1 AS7343L, D2/D3 CO2 LEDs, U6 LED switch, U4 1.8 V LDO, U2 BME280, U5 SHT45 | Same circuit as the main-board chamber. D2 is the default LED, R1 (0 ohm, DNP) bypasses the switch. |
| PAR sensor (up side) | U3 AS7343L, C21 | On the board centre line. LDR not connected, GPIO to GND. |
| Pump 2 | U201 MT3608, U202 LM7321, Q201, P201 (Murata MZB1001T02) | v1 circuit with the same values. Supply is VSYS from the main board. |
| I2C pull-ups | R5 to R8 | Not fitted. The main board has the pull-ups. |

U1, U2 and U5 are on I2C line 1 (AS7343L 0x39, BME280 0x76, SHT45 0x44). U3 is alone on line 2 (0x39).

The B.Cu ground pour stays over the SHT45 so no light reaches the dark chamber through bare FR4.

## Connector J1 (Molex 503480-1000, up side)

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | SCL2 | 6 | 3V3 |
| 2 | SDA2 | 7 | GND |
| 3 | GND | 8 | VSYS (pump 2 boost input) |
| 4 | SCL1 | 9 | PWM (pump 2, inverted) |
| 5 | SDA1 | 10 | GND |

The order is the reverse of main J403, because the FFC has its contacts on the same side at both ends. Top pin 10
meets main pin 1. R213 pulls PWM high, so pump 2 stays off when the cable is out.

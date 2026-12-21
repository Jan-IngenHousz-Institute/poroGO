# poroGO v2 boards (rev A)

Two PCBs for the poroGO leaf porometer, December 2026. The main board sits under the leaf and the top board above
it. A 10-pin 0.5 mm flat flex cable (FFC) joins them. Each leaf side has its own chamber with an AS7343L spectral
sensor, two CO2 LEDs, a BME280 and an SHT45, and each side has its own piezo pump.

Status on 21 Dec 2026: both boards are routed and pass DRC, ERC and the schematic-to-PCB check. 12 of each board
were ordered from AISLER on 21 Dec 2026. They are not yet built or tested.

![Main board, top side](poroGO_bottomv2/doc/main_board_3d_top.png)

## Folders

| Path | Contents |
|---|---|
| [poroGO_bottomv2/](poroGO_bottomv2/README.md) | Main board (the lower board, hence the folder name): KiCad 10 project, project libraries, schematic and assembly PDFs |
| [poroGO_topv2/](poroGO_topv2/README.md) | Top board: same |
| [bom/](bom/) | Parts lists (CSV) |
| [docs/poroGO-v2-requirements.md](../../docs/poroGO-v2-requirements.md) | Requirements checklist with every design decision |

These are the only v2 files. The other folders in `kiCAD/` are older designs and not part of v2: `poroGO/` is the
v1 single board (ESP32-C3) and `piezzoPWM/` an early pump driver board.

## The two boards

| | Main board | Top board |
|---|---|---|
| Size | 193 x 35 mm | 60 x 25 mm |
| Copper layers | 4, board 1.6 mm | 4, board 1.6 mm |
| Fitted parts | 128, two of them on the underside | 45, three of them on the up side |
| Mounting holes | 7 x M3 | 4 x M2 |

Both boards have green solder mask, white silkscreen and an ENIG finish, as on v1.

## Ordering

Bare boards go to AISLER. Upload `poroGO_bottomv2/poroGO_bottomv2.kicad_pcb` and `poroGO_topv2/poroGO_topv2.kicad_pcb`
as they are. The design rules in each `.kicad_dru` are AISLER's 4-layer limits.

Parts come from the BOM files. They are semicolon CSV in UTF-8 and open directly in Excel.

| File | Use |
|---|---|
| [bom/poroGO_v2_bom_combined.csv](bom/poroGO_v2_bom_combined.csv) | One complete device (1 main + 1 top board). Columns Qty main, Qty top, Qty per set. 173 parts per set. |
| [bom/poroGO_v2_bom_main.csv](bom/poroGO_v2_bom_main.csv) | Main board only, 128 parts |
| [bom/poroGO_v2_bom_top.csv](bom/poroGO_v2_bom_top.csv) | Top board only, 45 parts |

Every fitted line has a manufacturer part number. Lines marked DNP are not fitted and have quantity 0. The BOM covers only
what is soldered to the boards. The FFC, the battery and the casing are ordered separately.

Order the AS7343L (AS7343L-DLGM) early. Each device needs three (main U502, top U1 and U3), and stock was low in
December 2026.

## Assembly

- The top board has parts on both sides. Solder the up side (B) first: U3, C21 and J1. After that the board no
  longer lies flat on a hotplate, so do the leaf side (F) with hot air or in a reflow oven.
- The main board has two parts on the underside. Battery connector J102 is through-hole, solder it by hand last.
  Ambit B connector J402 is SMD, solder it by hand after the top side.
- Each board folder has `doc/assembly_top.pdf` and `doc/assembly_bottom.pdf`. The bottom view is mirrored.
- The FFC runs in an S-bend from main J403 to top J1. Both connectors take a same-side contact cable, so the pin
  order on top J1 is reversed (main pin 1 meets top pin 10).

## Firmware notes

- Pump 1 is on IO47 (PWM1) and pump 2 on IO48 (PWM2, over the cable). Both are inverted as on v1. A high pin turns
  the boost down and the pump off, a low pin gives the full 21.8 V drive. Drive both pins high at start.
- The Ambit ports are off at boot. Set IO9 (AMB_EN) high before talking to an Ambit.
- Battery level: IO42 low switches the divider on, read it on IO16. For off, set IO42 as an input.
- I2C line 0 (SDA IO39, SCL IO38) has the main chamber, the hall sensor, the charger and the aux port. Line 1
  (SDA IO21, SCL IO4) has the top chamber. Line 2 (SDA IO12, SCL IO13) has the PAR sensor on the top board. All
  pull-ups (2.2k) are on the main board.
- The full pin map is in the [main board README](poroGO_bottomv2/README.md#esp32-s3-pin-map).

## Opening the projects

Use KiCad 10. Each project folder carries its own footprint and symbol libraries, so nothing has to be installed.
DRC lists a few "footprint differs from library" warnings. They are intended: on the main board Q102, J301 and J302
were edited on the board, and the top board has five footprints copied from v1.

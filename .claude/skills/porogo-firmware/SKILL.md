---
name: porogo-firmware
description: Build and flash the poroGO ESP32-C3 firmware with PlatformIO, then check the board answers on serial (hello, help, env). Use when the user changes firmware code, asks to build/flash/upload the firmware, or the board needs reflashing.
---

# Build and flash poroGO firmware

PlatformIO is not on PATH: use `~/.platformio/penv/Scripts/pio.exe` (Git Bash) as `PIO`.
Project: `firmware/` (envs: `usb` = default, native USB-CDC; `uart` = external USB-UART on GPIO20/21).

## Steps
1. Make sure nothing holds the serial port (notebook `dev.close()`, close serial monitors).
2. Build: `"$PIO" run -d firmware -e usb` - on errors, fix and rebuild; show the user the relevant error lines.
3. Find the port: `"$PIO" device list` (board USB id 16C0:0483, product "PoroGO", or Espressif 303A - seen both in bootloader and in normal use, e.g. COM3 "USB Serial Device").
4. Upload only after the user confirms (it replaces the firmware on their board):
   `"$PIO" run -d firmware -e usb -t upload --upload-port <COMx>`
   - If upload cannot connect: hold BOOT, tap RESET, release BOOT (download mode), retry.
   - After upload the board resets by watchdog (`board_upload.after_reset = watchdog_reset`); wait ~3 s.
5. Verify from Python (repo root):
   ```
   PYTHONIOENCODING=utf-8 python -c "import sys; sys.path.insert(0,'script'); from porogo import PoroGO; d=PoroGO(); print(d.port, d.cmd('hello'), d.env(), d.cmd('help.keys()')); d.close()"
   ```
   Expected: `{'device': 'PoroGO', ...}`, an env reading, and the command list (includes `pump`).
6. If a command was added or changed: update the command list in `CLAUDE.md` and `fill_help()` in
   `firmware/src/app/commands.cpp` (keep them in sync).

## Notes
- Opening the port toggles DTR/RTS; platformio.ini keeps `monitor_dtr = 0`, `monitor_rts = 0` because toggles can
  put the C3 into download mode. Python opens with DTR on / RTS off (works with this board).
- Do not commit unless the user asks.

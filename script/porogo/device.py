"""Serial connection to the poroGO board.

Protocol: 115200 baud, text command + '\\n', reply = one JSON line ending in '\\n'.
The port is opened ONCE and kept open: re-opening the USB-CDC port can reset the board (pump goes off).

    with PoroGO() as dev:            # autodetect port, or PoroGO("COM3")
        dev.env()                    # {'T': .., 'P': .., 'RH': ..}
        dev.pump(100); dev.pump(0)
        dev.co2_signal()             # (signal, reference) diff counts from one LED flash
"""
from __future__ import annotations

import json
import time
from typing import Any, Dict, Optional, Tuple

import serial
from serial.tools import list_ports

BAUD = 115200
BOARD_VIDS = (0x16C0, 0x303A)        # firmware sets USB_VID=0x16C0 ("PoroGO"); 0x303A = Espressif default


def _open(port: str, timeout: float) -> serial.Serial:
    ser = serial.Serial(port, BAUD, timeout=timeout)
    ser.dtr, ser.rts = True, False
    time.sleep(0.3)
    ser.reset_input_buffer()
    return ser


def find_port(timeout: float = 3.0) -> Optional[str]:
    """First serial port that answers 'hello' with a JSON reply. Ports with the board's USB id are tried first."""
    ports = sorted(list_ports.comports(), key=lambda p: p.vid not in BOARD_VIDS)
    for p in ports:
        try:
            with _open(p.device, timeout) as ser:
                ser.write(b"hello\n")
                line = ser.readline().decode(errors="replace").strip()
                if line.startswith("{") and "device" in json.loads(line):
                    return p.device
        except (serial.SerialException, OSError, ValueError):
            continue
    return None


class PoroGO:
    """One open connection to the board. Use as a context manager so the pump is switched off at the end."""

    SIG_REF = {"AS7341": ("f7_630", "f4_515"), "AS7343": ("f6_640", "f4_515")}   # CO2 signal / reference channels

    def __init__(self, port: Optional[str] = None, timeout: float = 5.0):
        self.port = port or find_port()
        if not self.port:
            raise RuntimeError("poroGO not found: check the USB cable and that no other program has the port open")
        self.ser = _open(self.port, timeout)
        self._model: Optional[str] = None

    # -- basic I/O --------------------------------------------------------------------------------
    def cmd(self, text: str) -> Optional[Dict[str, Any]]:
        """Send one command, return the parsed JSON reply (None on timeout)."""
        self.ser.reset_input_buffer()
        self.ser.write(f"{text}\n".encode())
        line = self.ser.readline().decode(errors="replace").strip()
        return json.loads(line) if line.startswith(("{", "[")) else (line or None)

    def close(self) -> None:
        try:
            self.pump(0)                 # never leave the pump running
        finally:
            self.ser.close()

    def __enter__(self) -> "PoroGO":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    # -- device functions -------------------------------------------------------------------------
    def env(self) -> Optional[Dict[str, float]]:
        return self.cmd("env")

    def pump(self, duty: float) -> Optional[Dict[str, Any]]:
        return self.cmd(f"pump {duty:g}")

    @property
    def model(self) -> str:
        if self._model is None:
            self._model = (self.cmd("spec_status") or {}).get("model", "AS7341")
        return self._model

    @property
    def channels(self) -> Tuple[str, str]:
        """(signal, reference) channel names for this spectrometer."""
        return self.SIG_REF.get(self.model, self.SIG_REF["AS7341"])

    def spec_flash(self, led_ma: int = 1) -> Optional[Dict[str, Any]]:
        """Dark read, LED on, lit read, LED off -> {'dark','lit','diff'}. 1 mA is driven as the 4 mA minimum."""
        return self.cmd(f"spec_flash,{led_ma}")

    def co2_signal(self, led_ma: int = 1) -> Optional[Tuple[int, int]]:
        """(signal, reference) diff counts from one flash, None if the read failed."""
        fl = self.spec_flash(led_ma)
        if not isinstance(fl, dict) or "diff" not in fl:
            return None
        sig, ref = self.channels
        return fl["diff"][sig], fl["diff"][ref]

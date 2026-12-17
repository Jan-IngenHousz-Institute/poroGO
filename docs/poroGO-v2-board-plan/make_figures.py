"""Draws the three figures of poroGO-v2-board-plan.md.

    python make_figures.py

Needs matplotlib only. Writes fig1_system.png, fig2_bottom_board_layout.png and
fig3_top_board_layout.png next to this file.

Layout blocks are (label, x centre, y centre, width, height, kind, font size) in mm, in the
KiCad frame of the v1 board (x to the front, y down). To move a block, edit its numbers.
The pump section, the chamber and the top board were read back from the figures of the
16 December draft; everything else is a starting placement.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

HERE = Path(__file__).resolve().parent
REVISION = "plan 2026-12-17, not built yet"

BOARD = "#214d38"
KIND = {
    "sensor": "#d25454", "led": "#d25aaa", "power": "#e2862c", "passive": "#aca6a0",
    "pump": "#549a4c", "conn": "#70aea8", "usb": "#929492", "module": "#7b7b7b",
    "antenna": "#e6bc50", "button": "#5a8ae0", "touch": "#c8a228", "back": "#4b779f",
}
HIGHLIGHT = "#ffe04d"


# ---------------------------------------------------------------- layout helpers

def block(ax, b, dnp=False, new=False, z=3, scale=1.0):
    label, x, y, w, h, kind, fs = b
    face = KIND[kind]
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, facecolor=face, lw=1.0,
                           edgecolor="black", zorder=z, alpha=0.45 if dnp else 1))
    if dnp:
        ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, facecolor="none", lw=1.4,
                               edgecolor="white", linestyle=(0, (3, 2)), zorder=z + 1))
    if new:
        ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, facecolor="none", lw=2.4,
                               edgecolor=HIGHLIGHT, zorder=z + 1))
    if label:
        dark_face = kind in ("module", "back") or dnp
        ax.text(x, y, label, ha="center", va="center", fontsize=fs * scale, zorder=z + 2,
                color="white" if dark_face else "black", linespacing=1.25, clip_on=True)


def holes(ax, items):
    for x, y, d in items:
        ax.add_patch(Circle((x, y), d / 2, facecolor="white", edgecolor="black", lw=0.9, zorder=6))


def frame(ax, x0, x1, y0, y1, colour):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor="none", edgecolor=colour,
                           lw=1.6, linestyle="--", zorder=5))


def axes_mm(ax, xlim, ylim):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.grid(True, color="#e8e8e8", lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=8)


# ---------------------------------------------------------------- shared part tables

# Pump section of the main board (v1 driver), from the draft figure.
PUMP_MAIN = [
    ("", 150.46, 82.33, 3.21, 1.51, "pump", 6), ("", 150.51, 76.93, 3.31, 1.51, "pump", 6),
    ("", 150.51, 79.63, 3.31, 1.61, "pump", 6), ("", 153.63, 88.43, 5.01, 2.36, "pump", 6),
    ("", 153.86, 82.33, 3.40, 1.51, "pump", 6), ("", 153.91, 79.63, 3.31, 1.61, "pump", 6),
    ("", 153.91, 85.16, 3.31, 1.51, "pump", 6), ("L201", 156.89, 75.42, 5.11, 4.54, "pump", 6.5),
    ("", 161.33, 83.65, 3.40, 1.51, "pump", 6), ("", 161.33, 86.01, 3.40, 1.51, "pump", 6),
    ("U201", 161.99, 79.91, 4.16, 3.50, "pump", 6.5), ("", 161.99, 76.32, 3.40, 1.61, "pump", 6),
    ("", 162.94, 73.24, 5.11, 2.65, "pump", 6), ("", 164.92, 83.65, 3.40, 1.51, "pump", 6),
    ("", 165.02, 88.85, 3.40, 1.51, "pump", 6), ("", 165.02, 86.35, 1.51, 3.31, "pump", 6),
    ("", 168.61, 88.85, 3.40, 1.51, "pump", 6), ("", 168.23, 85.26, 1.51, 3.41, "pump", 6),
    ("", 170.22, 79.39, 1.51, 3.41, "pump", 6), ("", 170.64, 85.64, 1.61, 3.41, "pump", 6),
    ("", 173.06, 77.93, 3.40, 1.61, "pump", 6), ("U202", 173.53, 82.18, 4.16, 3.50, "pump", 6.5),
    ("", 172.91, 86.35, 1.61, 3.31, "pump", 6), ("", 173.81, 74.62, 3.03, 2.36, "pump", 6),
    ("", 176.93, 84.22, 1.51, 3.41, "pump", 6), ("P201", 178.21, 78.54, 3.69, 6.24, "conn", 6.5),
]

# Top board as Yasar drew it ("now"), from the draft figure.
PUMP_TOP = [
    ("", 170.49, 82.29, 3.05, 1.57, "pump", 6), ("", 170.58, 79.59, 3.05, 1.57, "pump", 6),
    ("", 173.63, 74.02, 3.05, 1.57, "pump", 6), ("", 173.89, 79.59, 3.05, 1.57, "pump", 6),
    ("", 173.89, 82.29, 3.05, 1.57, "pump", 6), ("", 173.89, 85.12, 3.05, 1.48, "pump", 6),
    ("L201", 178.51, 79.02, 3.22, 4.61, "pump", 7.5), ("", 179.03, 83.64, 2.35, 4.44, "pump", 6),
    ("U201", 182.03, 80.11, 3.48, 4.18, "pump", 7.5), ("", 181.25, 83.81, 1.57, 3.05, "pump", 6),
    ("", 182.90, 86.90, 3.48, 2.09, "pump", 6), ("", 183.29, 77.06, 3.05, 1.57, "pump", 6),
    ("", 183.77, 84.55, 2.96, 1.57, "pump", 6), ("", 183.82, 82.94, 3.05, 1.48, "pump", 6),
    ("", 186.08, 85.34, 1.48, 2.96, "pump", 6), ("", 186.08, 88.38, 1.48, 2.96, "pump", 6),
    ("", 187.65, 85.34, 1.48, 2.96, "pump", 6), ("", 187.65, 88.38, 1.48, 2.96, "pump", 6),
    ("", 189.61, 85.64, 1.57, 3.05, "pump", 6), ("", 192.35, 86.38, 3.05, 1.57, "pump", 6),
    ("U202", 193.53, 83.42, 4.18, 3.48, "pump", 7.5), ("", 193.79, 74.58, 3.66, 3.22, "pump", 6),
    ("", 194.01, 77.63, 3.05, 1.48, "pump", 6), ("", 194.01, 79.15, 3.05, 1.39, "pump", 6),
    ("", 194.01, 80.63, 3.05, 1.39, "pump", 6), ("P201", 198.23, 78.54, 3.66, 6.27, "pump", 7.5),
]
CHAMBER_TOP_KEPT = [
    ("1.8 V\nLDO", 203.59, 78.98, 3.74, 3.31, "power", 6.5),
    ("D2", 209.16, 75.24, 1.83, 3.31, "led", 6.5),
    ("SHT45", 211.90, 83.20, 1.92, 2.35, "sensor", 4.6),
    ("", 201.02, 82.59, 1.39, 2.87, "passive", 6), ("", 201.63, 68.92, 1.39, 2.87, "passive", 6),
    ("", 205.50, 68.49, 1.31, 2.87, "passive", 6), ("", 205.63, 82.42, 1.39, 2.87, "passive", 6),
    ("", 209.16, 84.20, 3.22, 1.39, "passive", 6), ("", 211.60, 77.76, 3.22, 1.39, "passive", 6),
    ("", 214.21, 83.12, 1.31, 3.22, "passive", 6),
]
CHAMBER_TOP_NEW = [
    ("AS7343L", 212.42, 75.24, 3.48, 2.44, "sensor", 5.6),
    ("BME\n280", 208.85, 80.95, 2.74, 2.93, "sensor", 5.2),
    ("", 212.30, 80.30, 3.22, 1.39, "passive", 6),
]


# ---------------------------------------------------------------- figure 2: main board

X0, X1, Y0, Y1 = 23.4, 206.5, 63.5, 93.5          # rectangle; the chamber tab is added to it
MAIN_OUTLINE = [(X0, Y0), (X1, Y0), (X1, 71.03), (216.5, 71.03), (216.5, 86.0), (X1, 86.0),
                (X1, Y1), (X0, Y1)]
MAIN_HOLES = [(26.37, 66.48, 3.2), (26.37, 90.51, 3.2), (108.39, 66.48, 3.2), (108.39, 90.51, 3.2),
              (148.43, 68.94, 3.2), (148.43, 88.0, 3.2), (199.67, 78.49, 3.2),
              (158.45, 70.26, 1.7), (158.45, 86.72, 1.7), (174.90, 70.26, 1.7), (174.90, 86.72, 1.7),
              (166.67, 78.49, 4.0)]
MAIN_BACK = [
    ("USB-C", 27.98, 78.54, 8.98, 10.22, "usb", 8),
    ("fuse\nESD\nCC", 35.21, 78.54, 4.54, 10.78, "power", 6.5),
    ("indicator\nLED", 40.93, 66.86, 6.2, 5.0, "led", 6.5),
    ("RESET", 43.6, 89.80, 11.4, 6.3, "button", 7.5), ("BOOT", 55.4, 89.80, 11.4, 6.3, "button", 7.5),
    ("capacitive\nswitch", 54.6, 77.2, 10.0, 10.0, "touch", 7.5),
    ("", 64.66, 80.05, 1.61, 9.84, "passive", 6), ("", 85.27, 80.05, 1.61, 9.84, "passive", 6),
    ("aux\nSH 6", 92.6, 65.95, 8.0, 4.9, "conn", 6.8),
    ("MP2731\ncharger\n+ L\n+ STAT", 94.6, 80.29, 10.2, 16.4, "power", 7),
    ("battery\n4-pin", 101.6, 66.75, 9.2, 6.5, "conn", 7),
    ("3.3 V\nMIC5219", 104.2, 74.9, 7.2, 6.2, "power", 6.6),
    ("fuse,\n470 uF,\nbatt.\nlevel", 104.2, 83.2, 7.2, 8.4, "passive", 6.4),
    ("ON/OFF", 101.6, 91.15, 9.0, 4.7, "button", 6.8),
    ("5 V for the Ambits\n\nMT3608 boost 6 V\n+ post-regulator\n+ 470 uF", 118.3, 78.5, 15.6, 14.4, "power", 7),
    ("Ambit A\nFFC 8", 118.3, 66.25, 9.0, 5.5, "conn", 7),
    ("Ambit B\nFFC 8", 118.3, 90.75, 9.0, 5.5, "conn", 7),
    ("I2C\npull-ups\n(3 lines)", 133.2, 70.2, 9.6, 8.6, "passive", 6.8),
    ("test pads", 133.2, 83.6, 9.6, 6.2, "passive", 6.8),
    ("J1\nFFC 10\nto top\nboard", 143.13, 78.78, 5.0, 9.6, "conn", 6.2),
]
MODULE = [("antenna", 75.0, 66.55, 18.0, 6.05, "antenna", 7.5),
          ("ESP32-S3\nmodule\n(across)", 75.0, 79.25, 18.0, 19.5, "module", 8.5)]
HEADERS = [("", 62.45, 79.25, 2.1, 17.8, "passive", 6), ("", 87.60, 79.25, 2.1, 17.8, "passive", 6)]
HALL = [("hall", 193.43, 76.03, 4.07, 3.31, "sensor", 6.5),
        ("", 190.36, 76.03, 1.32, 3.12, "passive", 6), ("", 196.64, 76.03, 1.42, 3.12, "passive", 6)]
CHAMBER_MAIN = [
    ("1.8 V LDO", 202.55, 69.74, 6.24, 5.49, "power", 6.2),
    ("D2", 209.22, 75.23, 1.80, 3.59, "led", 6),
    ("AS7343L", 212.43, 75.23, 3.50, 2.46, "sensor", 4.4),
    ("BME\n280", 208.75, 82.66, 2.74, 2.93, "sensor", 4.8),
    ("SHT\n45", 212.43, 82.61, 1.99, 2.27, "sensor", 4.6),
    ("", 205.34, 79.20, 1.42, 3.22, "passive", 6), ("", 205.34, 83.22, 1.42, 3.12, "passive", 6),
    ("", 212.43, 78.45, 3.12, 1.32, "passive", 6), ("", 214.56, 82.61, 1.32, 3.22, "passive", 6),
]
D3_DNP = ("D3", 203.45, 75.23, 1.80, 3.59, "led", 6)


def draw_main(ax, scale=1.0):
    ax.add_patch(Polygon(MAIN_OUTLINE, closed=True, facecolor=BOARD, edgecolor="black", lw=1.4, zorder=2))
    for x in (64.0, 84.0):                         # antenna keepout, 2 mm on each side
        ax.add_patch(Rectangle((x, Y0), 2.0, 7.5, facecolor="#8a5a4a", edgecolor="#d24a3a",
                               hatch="////", lw=0.8, alpha=0.75, zorder=3))
    for b in MAIN_BACK + PUMP_MAIN + HALL + CHAMBER_MAIN + MODULE:
        block(ax, b, scale=scale)
    for b in HEADERS:
        block(ax, b, dnp=True)
    for hx in (62.45, 87.60):                      # header pins, 14 at 1.27 mm
        for i in range(14):
            ax.add_patch(Circle((hx, 79.25 + (i - 6.5) * 1.27), 0.33, facecolor="white",
                                edgecolor="black", lw=0.4, zorder=6))
    block(ax, D3_DNP, dnp=True, scale=scale)
    holes(ax, MAIN_HOLES)


def figure2():
    fig = plt.figure(figsize=(22.5, 11.2), dpi=100)
    ax = fig.add_axes([0.03, 0.515, 0.955, 0.42])
    axes_mm(ax, (18, 220), (98.5, 54))
    draw_main(ax)
    frame(ax, 147.0, 180.5, 66.4, 90.7, "white")
    frame(ax, 198.4, 216.9, 66.4, 90.7, "#f5cf57")
    ax.annotate("", (X0, 56.8), (216.5, 56.8), arrowprops=dict(arrowstyle="<->", lw=1.1))
    ax.text(112, 56.2, "193 mm (incl. chamber tab), 30 mm wide", ha="center", fontsize=9)
    ax.text(75, 62.3, "antenna at the long edge, keepout only here", color="red", ha="center", fontsize=8)
    thin = dict(arrowstyle="-", lw=0.8)
    out = dict(arrowstyle="->", lw=0.9)
    for x in (62.45, 87.6):
        ax.annotate("pin header\n(DNP)", (x, 88.2), (x, 96.2), ha="center", va="center", fontsize=7.5,
                    arrowprops=thin, zorder=8)
    for name, y_edge, y_tip, y_text in (("A", 63.4, 60.4, 59.2), ("B", 93.6, 96.0, 96.9)):
        ax.annotate("", (118.3, y_tip), (118.3, y_edge), arrowprops=out)
        ax.text(118.3, y_text, f"cable to Ambit {name}", ha="center", va="center", fontsize=8)
    ax.text(163.7, 95.6, "pump section (v1 driver, unchanged)", ha="center", fontsize=8)
    ax.text(207.6, 95.6, "chamber section", ha="center", fontsize=8)
    ax.annotate("hall sensor, after the pump", (193.4, 74.3), (190.5, 61.0), ha="center",
                fontsize=8, va="center", arrowprops=out)
    fig.text(0.03, 0.955, "Main board, starting placement: 193 x 30 mm. Blocks are rough; "
             "final positions are set in KiCad.", fontsize=13, fontweight="bold")

    zx = fig.add_axes([0.03, 0.04, 0.385, 0.40])
    axes_mm(zx, (20, 110), (96, 60))
    draw_main(zx, 0.95)
    blue = "#7fd8f2"
    zx.annotate("", (91, 91.6), (61.6, 91.6), arrowprops=dict(arrowstyle="-|>", color=blue, lw=2.4), zorder=9)
    zx.annotate("", (91, 84.8), (61.6, 84.8),
                arrowprops=dict(arrowstyle="-|>", color=blue, lw=1.8, linestyle="--"), zorder=9)
    zx.text(75, 62.4, "antenna flush with the board edge", ha="center", fontsize=8)
    zx.set_title("Zoom: antenna keepout, pin headers and routing", loc="left", fontsize=11.5, fontweight="bold")

    cx = fig.add_axes([0.43, 0.04, 0.225, 0.40])
    axes_mm(cx, (187, 219), (94.5, 62.5))
    draw_main(cx, 1.35)
    cx.text(210.6, 69.4, "D3 (DNP) is wired\nin parallel with D2", ha="left", va="center", fontsize=8)
    cx.annotate("", (203.6, 73.4), (210.4, 69.6), arrowprops=out, zorder=9)
    cx.text(193.4, 80.2, "hall sensor reads the\nmagnet in the lever", color="white", ha="center", va="center",
            fontsize=8, zorder=9)
    cx.set_title("Zoom: hall sensor and chamber", loc="left", fontsize=11.5, fontweight="bold")

    notes = (
        "Antenna (Espressif guidance and module footprint)\n"
        "- Red hatched block: no tracks, vias, pours or parts on any layer.\n"
        "- Nothing in front of the antenna. It sits at the board edge, so that\n"
        "  space is outside the board.\n"
        "- Back-to-front traces use the 4.5 mm channel beside the module's far end\n"
        "  (solid blue, top layer). More can run under the module on the inner or\n"
        "  bottom layers (dashed), with solid GND on In1 in between.\n"
        "- Casing: plastic wall only at that edge. No metal, screws or battery.\n"
        "\n"
        "Pin headers (not fitted)\n"
        "- Two 1x14, 1.27 mm headers, level with the module's side pads, which\n"
        "  have the same pitch. They bring out pads 1-14 and 27-40.\n"
        "  Pads 15-26 (far end) have no header.\n"
        "\n"
        "Dashed white outline = footprint only, part not fitted (DNP).\n"
        "\n"
        "Open: which long edge faces outward in the casing. Pick the one away\n"
        "from the hand and the lever."
    )
    fig.text(0.672, 0.43, notes, fontsize=9.4, va="top", linespacing=1.5)
    fig.savefig(HERE / "fig2_bottom_board_layout.png")
    plt.close(fig)


# ---------------------------------------------------------------- figure 3: top board

TOP_OUTLINE = [(165, 66), (206.5, 66), (206.5, 71), (214.5, 71), (216.5, 73), (216.5, 84), (214.5, 86),
               (206.5, 86), (206.5, 91), (165, 91)]
TOP_HOLES = [(167.18, 88.34, 2.4), (204.24, 88.34, 2.4), (178.42, 70.23, 1.7), (178.42, 86.73, 1.7),
             (194.92, 70.23, 1.7), (194.92, 86.73, 1.7), (186.69, 78.50, 4.0)]
WINDOW = (206.8, 215.4, 72.9, 85.0)
J1_TOP = ("J1\nFFC 10", 168.25, 71.5, 6.2, 9.8, "back", 8)
PAR_TOP = ("PAR sensor\nAS7343L\n+ caps", 202.1, 70.25, 7.2, 6.7, "back", 7)


def figure3():
    fig = plt.figure(figsize=(21, 7.5), dpi=100)
    left = fig.add_axes([0.025, 0.105, 0.465, 0.775])
    right = fig.add_axes([0.52, 0.105, 0.465, 0.775])
    for ax in (left, right):
        axes_mm(ax, (160, 222), (97, 60))
        ax.add_patch(Polygon(TOP_OUTLINE, closed=True, facecolor=BOARD, edgecolor="black", lw=1.6, zorder=2))
        wx0, wx1, wy0, wy1 = WINDOW
        ax.add_patch(Rectangle((wx0, wy0), wx1 - wx0, wy1 - wy0, facecolor="none", edgecolor="#8fd0ef",
                               lw=1.6, linestyle="--", zorder=4))
        holes(ax, TOP_HOLES)

    for b in PUMP_TOP + CHAMBER_TOP_KEPT:
        block(left, b)
    for b in CHAMBER_TOP_NEW:
        block(left, b, new=True)
    jx, jy, jw, jh = J1_TOP[1:5]
    left.add_patch(Rectangle((jx - jw / 2, jy - jh / 2), jw, jh, facecolor="none", edgecolor="#9fc3e6",
                             lw=1.4, linestyle=":", zorder=4))
    left.text(jx, jy, "J1 on the\nother side", color="#cfe3f5", ha="center", va="center", fontsize=7, zorder=5)
    left.annotate("CO2 dye spectrometer:\nAS7343L, was AS7341", (212.6, 73.9), (213.5, 64.5), ha="center",
                  fontsize=8.5, arrowprops=dict(arrowstyle="->", lw=0.9), zorder=9)
    left.annotate("BME280 added beside the SHT45\n(position to be set in KiCad)", (208.6, 82.5), (213.0, 92.6),
                  ha="center", va="center", fontsize=8.5, arrowprops=dict(arrowstyle="->", lw=0.9), zorder=9)
    left.text(186, 93.2, "pump 2 and its 20 V driver: unchanged", ha="center", fontsize=8.5)
    left.set_title("Side facing the leaf: the current layout, kept.\n"
                   "Yellow outline = changed or added.", loc="left", fontsize=12, fontweight="bold")

    for _, x, y, w, h, _, _ in PUMP_TOP + CHAMBER_TOP_KEPT + CHAMBER_TOP_NEW:
        right.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, facecolor="none", edgecolor="#a9bdb2",
                                  lw=0.8, linestyle=":", zorder=3))
    for b in (J1_TOP, PAR_TOP):
        block(right, b, new=True, z=7)
    right.annotate("10-pin flat cable to the main board,\nreplaces the JST SH 8", (168.2, 66.5), (172.0, 62.4),
                   ha="center", va="center", fontsize=8.5, arrowprops=dict(arrowstyle="->", lw=0.9), zorder=9)
    right.annotate("PAR sensor (I2C line 2) under\nthe diffuser window in the lid", (202.1, 66.8), (202.5, 62.4),
                   ha="center", va="center", fontsize=8.5, arrowprops=dict(arrowstyle="->", lw=0.9), zorder=9)
    right.annotate("keep the leaf window\nclear (clear lid)", (211.2, 84.9), (213.5, 92.8), ha="center",
                   va="center", fontsize=8.5, arrowprops=dict(arrowstyle="->", lw=0.9), zorder=9)
    right.set_title("Side facing up (seen through the board, not mirrored).\n"
                    "Blue = parts on this side, dotted = parts on the leaf side.", loc="left",
                    fontsize=12, fontweight="bold")
    fig.text(0.025, 0.025, "Top view, mm, same KiCad frame as the main board: the top board sits over x 165 to 216. "
             "Dashed blue = leaf / chamber window. White circles = mounting and pump holes.", fontsize=10)
    fig.savefig(HERE / "fig3_top_board_layout.png")
    plt.close(fig)


# ---------------------------------------------------------------- figure 1: system

FILL = {"conn": "#d0e8e4", "power": "#fde3c8", "mcu": "#d9d9d9", "sensor": "#f7cdcf",
        "pump": "#d5ecd0", "ui": "#e3d7f1", "ext": "#ffffff"}
RAIL = {"vbus": "#d62728", "vsys": "#ff7f0e", "v33": "#1f77b4", "v18": "#17becf",
        "v5": "#9467bd", "v20": "#2ca02c", "i2c": "#333333", "sig": "#8c8c8c"}


def figure1():
    W, H = 2280, 1400
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")

    def box(x0, y0, x1, y1, text, kind, bold=False, fs=9.2, dashed=False):
        ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=5",
                                    facecolor=FILL[kind], edgecolor="black", lw=1.2, zorder=4,
                                    linestyle="--" if dashed else "-"))
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, text, ha="center", va="center", fontsize=fs, zorder=5,
                fontweight="bold" if bold else "normal", linespacing=1.35)

    def zone(x0, y0, x1, y1, title):
        ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=6",
                                    facecolor="#f7f7f7", edgecolor="#555555", lw=2, linestyle="--", zorder=1))
        ax.text(x0 + 18, y0 + 30, title, fontsize=13, fontweight="bold", va="center", zorder=5)

    def wire(pts, rail, arrow=True, dashed=False, lw=2.6):
        style = "--" if dashed else "-"
        xs, ys = zip(*pts)
        if arrow:
            ax.plot(xs[:-1], ys[:-1], color=RAIL[rail], lw=lw, ls=style, zorder=3, solid_capstyle="butt")
            ax.annotate("", pts[-1], pts[-2], zorder=3,
                        arrowprops=dict(arrowstyle="-|>", color=RAIL[rail], lw=lw, ls=style,
                                        shrinkA=0, shrinkB=0, mutation_scale=13))
        else:
            ax.plot(xs, ys, color=RAIL[rail], lw=lw, ls=style, zorder=3, solid_capstyle="butt")

    def tag(x, y, text, rail, rot=0, bg="#f7f7f7"):
        ax.text(x, y, text, color=RAIL[rail], fontsize=9, fontweight="bold", ha="center", va="center",
                rotation=rot, zorder=6, bbox=dict(facecolor=bg, edgecolor="none", pad=1.2))

    ax.text(18, 30, f"poroGO v2 - system overview ({REVISION})", fontsize=17, fontweight="bold", va="center")
    zone(220, 110, 1545, 1365, "MAIN BOARD (lower leaf side)")
    zone(1620, 110, 2255, 745, "TOP BOARD (upper leaf side)")
    zone(1620, 800, 2255, 1365, "External")

    # left side: inputs
    box(30, 182, 185, 300, "USB-C cable\n(charger / PC)", "ext")
    box(30, 433, 198, 607, "Battery 1S\nLiPo ~2000 mAh\nwith 100k NTC\n(4-pin plug)", "ext")
    box(250, 168, 435, 314, "J2 USB-C\nF1 PTC 2 A\nU2 IP4234 ESD", "conn")
    box(250, 433, 465, 580, "P1 battery connector\nF2 PTC (as Ambyte)\nSW1 slide switch\n(OS102011, in BATT line)", "conn", bold=True, fs=8.8)
    box(502, 175, 745, 356, "MP2731 charger\n+ power path\nI2C line 0, 0x4B\nINT -> IO15, STAT LED\n(Ambyte circuit,\nno solar input)", "power")
    box(502, 600, 745, 690, "Battery level\nswitched divider\nIO16, enable IO42", "mcu", bold=True)
    box(250, 720, 465, 880, "Test pads\nTX0 RX0 GND\n3V3 VSYS 5V\n\nRESET / BOOT buttons", "mcu")
    box(502, 720, 745, 880, "I2C pull-ups\nlines 0 / 1 / 2\n(all on this board)", "mcu")

    # regulators
    box(825, 155, 1085, 260, "MIC5219 LDO\n3.3 V\n(Ambyte circuit)", "power", bold=True)
    box(825, 390, 1085, 490, "XC6206 LDO\n1.8 V (AS7343L)", "power")
    box(825, 602, 1085, 702, "MT3608 #1 boost\n+20 V (pump 1)", "power")
    box(825, 985, 1085, 1135, "5 V for the Ambits\nMT3608 #3 boost, 6 V\n-> P-MOS post-regulator\n-> 5.0 V, 470 uF\n(Ambyte circuit)", "power", bold=True)

    # right column of the main board
    box(1165, 140, 1513, 282, "ESP32-S3-WROOM-1\nN16R2\nUSB D+/D- IO20/19", "mcu", bold=True, fs=10.5)
    box(1165, 292, 1513, 348, "2 pin headers 1x14, 1.27 mm (DNP)", "mcu", bold=True, dashed=True, fs=8.8)
    box(1165, 370, 1513, 510, "Chamber (I2C line 0)\nAS7343L 0x39 + CO2 dye\nBME280 0x76, SHT45 0x44\nLED D2; D3 in parallel, DNP", "sensor", bold=True, fs=8.8)
    box(1165, 526, 1513, 596, "Hall sensor TMAG5273 0x35 (line 0)\nafter the pump, INT -> IO14", "sensor", fs=8.8)
    box(1165, 614, 1513, 690, "LM7321 driver -> pump 1\nPWM1 IO47", "pump")
    box(1165, 708, 1513, 800, "Capacitive switch IO11\nIndicator LED IN-PI554FCH, IO45", "ui", bold=True, fs=8.8)
    box(1165, 822, 1513, 952, "J1 FFC 10p (0.5 mm), to the top board\n1 GND  2 PWM2  3 VSYS  4 GND  5 3V3\n6 SDA1  7 SCL1  8 GND  9 SDA2  10 SCL2", "conn", fs=8.6)
    box(1165, 974, 1513, 1078, "Ambit port A, FFC 8p (0.5 mm)\nRX IO40, TX IO41, BOOT IO5\nreset_EN IO1 (shared)", "conn", bold=True, fs=8.8)
    box(1165, 1096, 1513, 1200, "Ambit port B, FFC 8p (0.5 mm)\nRX IO17, TX IO18, BOOT IO7\nreset_EN IO1 (shared)", "conn", bold=True, fs=8.8)
    box(1165, 1222, 1513, 1330, "Aux port JST SH 6\nGND 3V3 SDA0 SCL0\nAN1 IO2, AN2 IO8", "conn")

    # top board
    box(1653, 165, 2221, 305, "Chamber (I2C line 1)\nAS7343L 0x39 + CO2 dye, LED D2\nBME280 0x76, SHT45 0x44", "sensor", bold=True)
    box(1653, 330, 2221, 460, "PAR sensor AS7343L 0x39 (I2C line 2)\nfacing up, under a diffuser\nread as on the miniQin, needs calibration", "sensor", bold=True)
    box(1653, 485, 2221, 590, "MT3608 #2 + LM7321 -> pump 2\nfrom VSYS, PWM2 IO48 (R213 pull-up)", "pump")
    box(1653, 615, 2221, 715, "XC6206 LDO 1.8 V\n(for both AS7343L)", "power")

    # external
    box(1653, 850, 2221, 952, "Casing: magnet in the lever, PAR diffuser, light pipe,\nthin wall over the capacitive switch, battery pocket,\nslide-switch opening, two Ambit cable slots", "ext", fs=8.8)
    box(1653, 974, 2221, 1078, "Ambit A\n(own ESP8685 MCU, AS7343L, MLX90632, ADPD6000)", "ext", bold=True)
    box(1653, 1096, 2221, 1200, "Ambit B\n(same board)", "ext", bold=True)
    box(1653, 1222, 2221, 1330, "Optional aux sensor\n(for example a reference quantum sensor)", "ext")

    # power wiring
    wire([(185, 241), (250, 241)], "vbus")
    wire([(435, 241), (502, 241)], "vbus"); tag(468, 222, "VBUS", "vbus")
    wire([(198, 506), (250, 506)], "vsys")
    wire([(465, 506), (623, 506), (623, 356)], "vsys"); tag(543, 488, "BATT (switched)", "vsys")
    wire([(465, 560), (600, 560), (600, 600)], "vsys", lw=1.6)
    wire([(745, 241), (778, 241)], "vsys", arrow=False)
    wire([(778, 205), (778, 1062)], "vsys", arrow=False, lw=4)
    tag(760, 540, "VSYS 3.0-4.4 V", "vsys", rot=90)
    for y in (207, 652, 1060):
        wire([(778, y), (825, y)], "vsys")
    wire([(778, 852), (1165, 852)], "vsys"); tag(950, 852, "VSYS to J1", "vsys")
    wire([(1085, 205), (1165, 205)], "v33"); tag(1126, 188, "3.3 V", "v33")
    wire([(1112, 205), (1112, 1276)], "v33", arrow=False)
    for y in (405, 560, 754, 920, 1276):
        wire([(1112, y), (1165, y)], "v33")
    wire([(955, 260), (955, 390)], "v33")
    wire([(1085, 455), (1165, 455)], "v18"); tag(1136, 440, "1.8 V", "v18")
    wire([(1085, 652), (1165, 652)], "v20"); tag(1134, 636, "+20 V", "v20")
    wire([(1085, 1026), (1165, 1026)], "v5"); tag(1140, 1009, "5 V", "v5")
    wire([(1140, 1026), (1140, 1148), (1165, 1148)], "v5")

    # signals and cables
    wire([(402, 168), (402, 82), (1339, 82), (1339, 140)], "sig", lw=1.8)
    tag(870, 82, "USB D+/D-   (also to the MP2731 through 2k, not fitted, as on the Ambyte)", "sig", bg="white")
    wire([(1513, 887), (1582, 887), (1582, 235)], "sig", arrow=False)
    for y, rail, dashed in ((235, "i2c", True), (395, "i2c", True), (537, "sig", False), (665, "sig", False)):
        wire([(1582, y), (1653, y)], rail, dashed=dashed)
    ax.text(1562, 520, "FFC 10p through the hinge", rotation=90, ha="center", va="center", fontsize=9.5, fontweight="bold")
    wire([(1513, 1026), (1653, 1026)], "sig")
    wire([(1513, 1148), (1653, 1148)], "sig")
    wire([(1513, 1276), (1653, 1276)], "sig", lw=1.6)
    for y in (1012, 1134):
        ax.text(1583, y - 4, "FFC 8p", ha="center", va="bottom", fontsize=8.5, fontweight="bold",
                bbox=dict(facecolor="white", edgecolor="none", pad=0.8), zorder=6)

    # legend
    legend = [("vbus", "VBUS 5 V (USB)"), ("vsys", "VSYS / battery 3.0-4.4 V"), ("v33", "3.3 V"), ("v18", "1.8 V"),
              ("v5", "5 V for the Ambits"), ("v20", "+20 V pump"), ("i2c", "I2C (dashed)"), ("sig", "signals / cables")]
    for i, (rail, text) in enumerate(legend):
        y = 940 + i * 33
        ax.plot([252, 300], [y, y], color=RAIL[rail], lw=3, ls="--" if rail == "i2c" else "-", zorder=4)
        ax.text(312, y, text, fontsize=9.2, va="center", zorder=4)
    ax.text(252, 1268, "Bold boxes = new or changed vs the draft of 16 December.\n"
            "Dashed box = footprint only, not fitted (DNP).\n"
            "CO2 LED anodes are on 3.3 V: the AS7343L drives the cathode side.", fontsize=9.2, va="center", linespacing=1.5)
    fig.savefig(HERE / "fig1_system.png")
    plt.close(fig)


if __name__ == "__main__":
    figure1()
    figure2()
    figure3()
    print("written:", *(p.name for p in sorted(HERE.glob("fig*.png"))))

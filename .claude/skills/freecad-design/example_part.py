"""freecad-design example: a mounting plate made like by hand, starting from the origin.

Run headless (FreeCAD 1.x):  freecadcmd example_part.py
  Windows: "C:/Program Files/FreeCAD 1.1/bin/freecadcmd.exe" example_part.py
Output: PD_OUT (folder, default the system temp folder) / example_plate.FCStd; log: PD_LOG or <PD_OUT>/example_plate.log
Copy this file as the start of a new part script: keep the structure (start_gui -> Body -> one sketch + one feature
per design intent -> recompute -> check_body -> style -> save -> os._exit).

Part frame: back end X = 0, centred on Y = 0 (left / right features are drawn once and Mirrored), bottom face Z = 0.
"""
import os
import sys
import tempfile
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)                                  # pd_tools.py next to this script
from pd_tools import Sketch, pad, pocket, mirror, text_pocket, check_body, start_gui, style  # noqa: E402

Gui = start_gui()                                         # before any document: keeps the Part Design look
import FreeCAD as App                                     # noqa: E402
from FreeCAD import Vector as V                           # noqa: E402

OUT = os.environ.get("PD_OUT") or tempfile.gettempdir()
LOG = os.environ.get("PD_LOG") or os.path.join(OUT, "example_plate.log")
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

# ---------------------------------------------------------------- design values (mm): the only numbers to change
L, W, T, R = 60.0, 40.0, 4.0, 4.0                         # plate length (X), width (Y), thickness, corner radius
HOLES = [(6.0, 14.0), (54.0, 14.0), (6.0, -14.0), (54.0, -14.0)]   # M3 screw holes (x, y)
HOLE_D, CSK_D = 3.4, 6.4                                  # clearance hole, countersink top diameter (90 deg)
SLOT = (25.0, 35.0, 12.0)                                 # cable slot x0, x1, inner edge |y| (both sides)
CHAMFER = 1.0                                             # 45 deg chamfer on the front top edge
LABEL, LABEL_SIZE, LABEL_DEPTH = "DEMO", 6.0, 0.4
FONTS = ["C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/Library/Fonts/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"]


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    with open(LOG, "a") as f:
        f.write(s + "\n")


def build(doc):
    b = doc.addObject("PartDesign::Body", "Mounting_plate")   # (Body and feature names must differ)
    s = Sketch(b, "Plate_sketch", "XY", 0.0)              # base: rounded rectangle on the bottom face
    s.rrect(0.0, L, -W / 2, W / 2, R)
    pad(b, "Plate", s, T, Z)
    s = Sketch(b, "Screw_holes_sketch", "XY", T)          # holes: circles on the top face, through all
    for i, (x, y) in enumerate(HOLES):
        s.circle(x, y, HOLE_D, f"h{i + 1}_")
    pocket(b, "Screw_holes", s, direction=-Z, through=True)
    s = Sketch(b, "Countersinks_sketch", "XY", T)         # 90 deg countersink = pocket with a -45 deg taper
    for i, (x, y) in enumerate(HOLES):
        s.circle(x, y, CSK_D, f"h{i + 1}_")
    pocket(b, "Countersinks", s, (CSK_D - HOLE_D) / 2, -Z, taper=-45.0)
    s = Sketch(b, "Cable_slot_sketch", "XY", T)           # drawn once on the +Y side ...
    s.rect(SLOT[0], SLOT[1], SLOT[2], W / 2 + 1.0)
    slot = pocket(b, "Cable_slot", s, direction=-Z, through=True)
    mirror(b, "Cable_slot_mirrored", [slot])              # ... and mirrored to -Y (XZ plane)
    s = Sketch(b, "Front_chamfer_sketch", "XZ", 0.0)      # chamfer = triangle (side view) pocketed across
    c = CHAMFER
    s.polygon([(L - c, T), (L, T - c), (L + 1, T - c), (L + 1, T + 1), (L - c, T + 1)])
    pocket(b, "Front_chamfer", s, W + 2, symmetric=True)
    font = next((f for f in FONTS if os.path.exists(f)), None)
    if font:                                              # engraved text: ShapeString + Pocket (editable words)
        text_pocket(b, "Label", LABEL, font, LABEL_SIZE, "XY", T, L / 2, 0.0, LABEL_DEPTH, -Z)
    else:
        log("no font found: label left out")
    return b


try:
    os.makedirs(OUT, exist_ok=True)
    doc = App.newDocument("example_plate")
    body = build(doc)
    doc.recompute()
    r = check_body(body)
    log("check:", r)
    style(body, (0.25, 0.5, 0.85))
    path = os.path.join(OUT, "example_plate.FCStd")
    doc.saveAs(path)
    log("saved", path, "OK" if r["ok"] else "CHECK FAILED")
except Exception:
    log(traceback.format_exc())
    os._exit(1)
os._exit(0 if r["ok"] else 2)                             # always os._exit: the offscreen GUI keeps the process alive

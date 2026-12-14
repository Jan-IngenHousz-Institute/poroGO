---
name: freecad-design
description: Design or change a part in FreeCAD so a person can edit it by hand - each part starts from the origin and is built only from fully constrained sketches with Pad / Pocket (+ Mirrored, Pipe, ShapeString text), made by a headless build script and checked. Starts by asking for inputs (images, KiCad files, datasheets e.g. springs / screws, existing CAD, sizes). Use when the user asks to design, model, draw, make or change a part / casing / bracket / enclosure / holder in FreeCAD, to turn a design into Pad/Pocket form, or to carry over an edit they made in FreeCAD.
---

# FreeCAD design: parts made like by hand

Goal: a part the user can open in FreeCAD and change without Claude - double-click a sketch, change a named
dimension, close it, the part follows. Files in this folder: `pd_tools.py` (helper), `example_part.py` (tested
template: plate from the origin with holes, countersinks, mirrored slot, chamfer, text), `check_file.py`
(fresh-process check of saved files).

## 1. Ask first (one AskUserQuestion round, then follow-ups only if needed)
Ask what the part is for, then for every input that fixes a size - do not guess sizes that a file can give:
- **Images**: photos, hand sketches, screenshots, drawings with dimensions (read them; ask for a scale if none).
- **KiCad files**: `.kicad_pcb` (board outline, mounting holes, component heights, connectors). Get a 3D board with
  `kicad-cli pcb export step --subst-models --force -o board.step <board>.kicad_pcb` and fit the part to it.
- **Datasheets**: springs (wire D, coil D, legs, free angle, rate), screws / heat-set inserts / nuts, magnets,
  bearings, connectors, sensors, displays. Take the sizes from the datasheet, note the source in the script.
- **Existing CAD**: STEP / STL / FCStd of mating parts or an older version (the reference to compare against).
- **Sizes and fits**: key dimensions, tolerances / clearances, wall thickness, which values they want to change later.
- **Frame and making**: which face is the bottom and which end the back (= the origin, see 2), symmetric or not,
  how it is made (3D print: nozzle, material, orientation; CNC; laser), mating parts, labels / marks.
Then write a short plan (parts, frame, feature list in order, checks, file names / folder) and **wait for "yes"**
before writing any file. Never overwrite the user's files unless they agree for that case (else `_2`, `_3`).

## 2. Design rules (every part)
- **Start from the origin, in the part's own frame**: back end at X = 0, centred on Y = 0 when it is symmetric
  (left / right features drawn once and Mirrored on the XZ plane), bottom face at Z = 0. The first sketch starts
  there. If the geometry is easier in a world / assembly frame (e.g. PCB coordinates), call
  `set_origin(<part origin in world coordinates>)` and keep passing world coordinates: the sketches are still
  placed and dimensioned from the part origin. Assemblies place each part with a Link whose Placement = that point.
- **Only Sketch -> Pad / Pocket**, plus Mirrored for pairs, Additive / Subtractive Pipe only for a curved path,
  ShapeString + Pocket for text. Chamfers, countersinks, lead-ins = Pocket with a taper (`taper=-45`) or a
  triangle sketch pocketed across - not Fillet / Chamfer dress-ups (they break when a sketch changes). No fixed
  base solids (imported shapes) in the Body.
- **One feature per design intent**, named for what it is (`Screw_holes`, `Cable_slot`, `Grip_chamfer`); its
  sketch `<Feature>_sketch`. Body and feature names must differ (FreeCAD renames to `Plate001`).
- **Sketches fully constrained**, dimensions named and in real mm (the helper does it: `x0`, `length_x`,
  `diameter`, `centre_x`, `radius`, `p<i>_x` ...). Pass full-precision values (rounding to 0.0001 left faces
  0.00004 apart and booleans failed silently).
- **No spreadsheet / expressions** unless the user asks for a parametric (Params sheet) design.
- Design values at the top of the script (one block of named constants with units and comments).
- **One folder per version**, side by side: `<Part>/v1/`, `v2/`, ... Before the first new version, move the
  user's existing design (FCStd, STL, FCBak) into `v1/` as it is (moved, not renamed or edited; ask them to close
  it in FreeCAD first). A new version = a new folder holding everything it needs: FCStd, STL / STEP, build script,
  `pd_tools.py` copy, log. The script writes only into its own folder and reads older versions via `../vN/`
  (e.g. for the comparison); never put new files next to an old version. Exception: one shared script that builds
  several versions stays at the top and writes into `vN/` (e.g. `CAD/casing/make_padpocket.py` -> `out/casing/v5/`, `v6/`, run by `build_casing.py`).
  Include the folder layout in the plan.

## 3. Build script (headless)
Copy `example_part.py` next to the project's CAD files and adapt it; copy `pd_tools.py` along (or add this folder
to `sys.path`). Structure: `start_gui()` (offscreen GUI so the file keeps the Part Design look) -> Body ->
sketch + feature per intent -> `doc.recompute()` -> `check_body()` -> `style()` -> `saveAs` -> `os._exit`.
Run: `freecadcmd script.py` (Windows: `"C:/Program Files/FreeCAD 1.1/bin/freecadcmd.exe"`; macOS:
`/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd`; Linux: `freecadcmd` or `FreeCAD.AppImage freecadcmd`).
Helper (`pd_tools.py`): `Sketch(body, name, "XY"|"XZ"|"YZ", at)` or `custom=(origin, U, W)` with `rect`,
`rrect`, `circle`, `loop` (lines + arcs), `polygon`, `face` (any flat face with islands), `tombstone`,
`round_top_slot`, `bend_path`; features `pad`, `pocket` (`symmetric`, `through`, `taper`), `mirror`,
`sub_pipe`, `text_pocket`; `check_body`, `set_origin`, `start_gui`, `style`.

Headless know-how:
- End every script with `os._exit(code)` (an offscreen GUI keeps the process alive; a plain exit can run the
  script twice). Wrap the body in try/except and write a log file (print output can be hidden).
- XZ sketch normal is -Y, YZ is +X; the helper sets Pad / Pocket `Reversed` from a global direction vector.
- `body.newObject` does not make a Mirrored the Tip: set `body.Tip` after every feature (the helper does).
- Pocket `TaperAngle` > 0 widens with depth; < 0 narrows (chamfer / countersink).
- ShapeString text like a CAD engraving: `ScaleToSize = False`, `Justification = "Middle-Center"`; it can sit in
  the Body, attached to an origin plane, and be the Pocket profile.
- Compare shapes with fuzzy booleans (`a.cut(b, 1e-4)`): exact booleans fail on faces that coincide.
- A file reopened in the process that saved it can give null link shapes: check in a fresh process
  (`CHECK_FILES="a.FCStd;b.FCStd" freecadcmd check_file.py`).
- The FreeCAD MCP / GUI is for looking (screenshots, inspection); make changes through the script.

## 4. Checks before handing over
- `check_body`: every sketch fully constrained, no feature errors, one valid solid, starts at the origin.
- Against the reference (old version, imported STEP, intended shape): extra / missing volume small and explained.
- Fit: no overlap with mating parts / PCB / components (`common().Volume`), clearances as asked, walls >= the
  minimum for the process; for prints, no unsupported flat roofs where the user wants no supports.
- `check_file.py` in a fresh process on the saved part(s) and assembly: links valid, parts in place, no overlaps.

## 5. Carry over an edit the user made in FreeCAD
Read it with a read-only script: list the Body's features; for each new sketch dump geometry + constraints and
support face, Pocket / Pad `Type`, `Length`, `UpToFace`, taper, Chamfer edges and sizes; diff the shape against
the version before (an `.FCBak` copy or the old file: `new.cut(old)`, `old.cut(new)` with piece bounding boxes).
Describe it in words + numbers, ask about odd values (e.g. 1.965 vs 2.0), plan, then rebuild it as named
Pad / Pocket features (a Chamfer becomes a triangle-sketch pocket) and check: no difference to the user's shape.

## 6. Hand over
Short report: the folder layout (`v1/`, `v2/` ...) and files (full paths), the feature tree in order (what each feature is), which sketch / dimension to
change for the likely edits, the assembly Placements, check results with numbers, what was left out and why.
Tell the user to close and reopen files that were open in FreeCAD. Do not commit unless asked.

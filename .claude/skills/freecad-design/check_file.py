"""freecad-design: check saved FCStd files in a FRESH FreeCAD process (a file reopened in the process that wrote it
can show null shapes for links). Read only: nothing is saved.

Run:  freecadcmd check_file.py            with CHECK_FILES = "a.FCStd;b.FCStd" (environment), log in CHECK_LOG
Per file: every PartDesign Body (check_body: sketches fully constrained, one valid solid, starts at the origin) and
every App::Link (target file, valid, volume, Placement); with 2 or more links, the overlap of every pair (mm3).
"""
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pd_tools import check_body  # noqa: E402
import FreeCAD as App  # noqa: E402
import Part  # noqa: E402

FILES = [f for f in os.environ.get("CHECK_FILES", "").split(";") if f.strip()]
LOG = os.environ.get("CHECK_LOG")


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    if LOG:
        with open(LOG, "a") as f:
            f.write(s + "\n")


ok = True
try:
    for path in FILES:
        d = App.openDocument(path.strip())
        d.recompute()
        log("==", os.path.basename(path))
        for b in [o for o in d.Objects if o.TypeId == "PartDesign::Body"]:
            r = check_body(b)
            ok &= r["ok"]
            log(f"  body {b.Name}: {'OK' if r['ok'] else 'PROBLEM'}  features {len(r['features'])}, "
                f"not fully constrained {r['not_fully_constrained'] or 'none'}, errors {r['feature_errors'] or 'none'}, "
                f"valid {r['valid']}, solids {r['solids']}, origin {r.get('starts_at_origin')}, bbox {r.get('bbox')}")
        links = [o for o in d.Objects if o.TypeId == "App::Link"]
        shapes = {}
        for lk in links:
            sh = Part.getShape(lk)                     # in place (link Placement applied)
            tgt = lk.getLinkedObject()
            good = not sh.isNull() and sh.isValid()
            ok &= good
            shapes[lk.Name] = sh
            log(f"  link {lk.Name} -> {os.path.basename(tgt.Document.FileName)}:{tgt.Name}, valid {good}, "
                f"{0 if sh.isNull() else sh.Volume:.1f} mm3, placement {tuple(round(v, 4) for v in lk.Placement.Base)}")
        names = list(shapes)
        hits = [f"{names[i]}/{names[j]} {v:.3f}" for i in range(len(names)) for j in range(i + 1, len(names))
                if (v := shapes[names[i]].common(shapes[names[j]]).Volume) > 0.001]
        if len(names) > 1:
            log("  overlaps (mm3):", ", ".join(hits) or "none")
        for dn in list(App.listDocuments()):
            App.closeDocument(dn)
    log("ALL OK" if ok else "PROBLEMS FOUND")
except Exception:
    log(traceback.format_exc())
    os._exit(1)
os._exit(0 if ok else 2)

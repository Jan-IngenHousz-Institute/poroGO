"""Analyse a saved poroGO run.

    python script/analyze.py leaf01_test2            # most recent run whose name contains this
    python script/analyze.py path/to/run.csv --window 5 --no-plot

Prints a markdown summary (per section: dR, dRH, RH slope; per cycle details) and saves
<run>_analysis.png next to the CSV.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")

import matplotlib
matplotlib.use("Agg")

from porogo.analysis import find_run, load_run, plot_run, summary_markdown  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("run", help="CSV path or part of a run name")
ap.add_argument("--window", type=float, default=5.0, help="seconds at the end of each phase to average (default 5)")
ap.add_argument("--no-plot", action="store_true", help="do not write the _analysis.png")
a = ap.parse_args()

path = find_run(a.run)
df, meta = load_run(path)
print(f"file: {path}")
print(f"protocol: {meta.get('protocol', '-')}   start: {meta.get('start', '-')}   signal: {meta.get('signal', 'none')}   rows: {len(df)}\n")
print(summary_markdown(df, a.window, title=path.stem))
if not a.no_plot:
    out = path.with_name(path.stem + "_analysis.png")
    plot_run(df, title=path.stem).savefig(out, dpi=150, bbox_inches="tight")
    print(f"\nplot: {out}")

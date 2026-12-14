"""Compare fake-leaf series: RH slope in the measuring phase, delay, rise, flush peak, flush-end RH and T.

    python script/compare_series.py "v5 off=series:v51ch_pla_fakeleaf_block" \
        "v7 box 20 %=2026-12-14/v72ch_pla_fakeleaf_box_low20" --out script/measurements/series/cmp.png

Each set is LABEL=SOURCE:
  series:<name>        a saved series, script/measurements/series/<name>.csv (from control.ipynb save_series)
  <YYYY-MM-DD>/<prefix> the single runs <prefix>_<leaf>_r<n>_*.csv of that day (like control.ipynb load_fakeleaf)
Measuring phase = every pump phase below the run's highest duty (pump off, or a low flow such as 20 %).
Slope = linear fit from the 3rd sample on (first 2 s skipped, sensor lag), in %RH/min, like control.ipynb rh_slopes.
"""
import argparse
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from porogo.runs import DATA_DIR  # noqa: E402

LEAVES = ["noholes", "holes2", "holes4", "holes8"]
COLORS = {"noholes": "#257de0", "holes2": "#f47230", "holes4": "#00b894", "holes8": "#f2a600"}   # as control.ipynb
BARS = ["#555555", "#2ca02c", "#1f5fbf", "#9b4dca", "#d62728", "#8c564b"]


def load_set(src: str) -> pd.DataFrame:
    """A series file or one day's single runs -> one table with columns leaf, rep, start."""
    if src.startswith("series:"):
        return pd.read_csv(DATA_DIR / "series" / f"{src[7:].removesuffix('.csv')}.csv", comment="#")
    day, prefix = src.split("/", 1)
    pat, parts, n = re.compile(rf"{re.escape(prefix)}_(\w+?)_r\d+_"), [], {}
    for f in sorted((DATA_DIR / day).glob(f"{prefix}_*_r*_*.csv"), key=lambda f: open(f).readline()):
        m = pat.match(f.name)                                    # leaf name between prefix and _r<n>
        if m and m[1] in LEAVES:
            n[m[1]] = n.get(m[1], 0) + 1
            start = open(f).readline().split(": ", 1)[1].strip()
            parts.append(pd.read_csv(f, comment="#").assign(leaf=m[1], rep=n[m[1]], start=start))
    if not parts:
        raise SystemExit(f"no runs for {src}")
    return pd.concat(parts, ignore_index=True)


def phases(run: pd.DataFrame) -> pd.DataFrame:
    """One row per measuring phase of one run."""
    blk = (run.pump_pct != run.pump_pct.shift()).cumsum()       # split by duty (low-flow phases are named "flush" too)
    top, rows = run.pump_pct.max(), []
    for k, g in run[run.pump_pct < top].groupby(blk[run.pump_pct < top]):
        t, rh = g.time_s.values - g.time_s.values[0], g.RH_pct.values
        i0 = int(np.argmin(rh[:5]))
        above = np.nonzero(rh[i0:] > rh[i0] + 0.3)[0]          # first sample 0.3 %RH above the minimum
        prev, nxt = run[blk == k - 1].RH_pct.values, run[blk == k + 1].RH_pct.values
        rows.append(dict(cycle=len(rows) + 1, duty=g.pump_pct.iloc[0],
                         slope=60 * np.polyfit(t[2:], rh[2:], 1)[0],
                         delay_s=t[i0 + above[0]] if len(above) else np.nan,
                         rise=rh[-1] - rh.min(),
                         peak=nxt[:2].max() - nxt[-3:].mean() if len(nxt) >= 3 else np.nan,
                         flush_end=prev[-3:].mean() if len(prev) else np.nan))
    return pd.DataFrame(rows)


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("sets", nargs="+", help='LABEL=SOURCE, e.g. "v7 off=series:v72ch_pla_fakeleaf_block"')
ap.add_argument("--out", help="figure path (.png); default: no figure")
a = ap.parse_args()

SETS = dict(s.split("=", 1) for s in a.sets)
data = {lab: load_set(src) for lab, src in SETS.items()}
res, traces, runs = [], {}, []
for lab, d in data.items():
    for (leaf, rep), r in d.groupby(["leaf", "rep"], sort=False):
        r = r.reset_index(drop=True)
        traces[(lab, leaf, rep)] = r
        res.append(phases(r).assign(set=lab, leaf=leaf, rep=rep))
        runs.append(dict(set=lab, start=str(r["start"].iloc[0])[11:19] if "start" in r else "", leaf=leaf, rep=rep,
                         T=r.T_C.mean(), flush_end=res[-1].flush_end.mean()))
res = pd.concat(res, ignore_index=True)

pd.set_option("display.width", 200)
g = res.groupby(["set", "leaf"], sort=False)[["slope", "delay_s", "rise", "peak", "flush_end"]]
print("## Per leaf, mean ± sd over all measuring phases (slope %RH/min, delay s, rise/peak/flush_end %RH)\n")
print((g.mean().round(1).astype(str) + " ± " + g.std().round(1).astype(str)).to_string())
m = g.mean().slope.unstack().reindex(columns=LEAVES)
print("\n## Slope minus no holes, and as a fraction of the first set\n")
lf = m.sub(m.noholes, axis=0)
print(lf.round(1).to_string())
print((lf / lf.iloc[0]).round(2).to_string())
print("\n## Slope per run and phase\n")
print(res.pivot_table(index=["set", "leaf", "rep"], columns="cycle", values="slope", sort=False).round(1).to_string())
print("\n## Runs in time order (drift check: T and flush-end RH)\n")
print(pd.DataFrame(runs).sort_values(["set", "start"], kind="stable").round(2).to_string(index=False))

if a.out:
    n = len(SETS)
    fig, ax = plt.subplots(1, n + 1, figsize=(5.2 * n + 6, 5), gridspec_kw=dict(width_ratios=[1] * n + [1.2]))
    for axi, lab in zip(ax[:n], SETS):
        for leaf in LEAVES:
            rs = [r for (l2, lf2, _), r in traces.items() if l2 == lab and lf2 == leaf]
            if not rs:
                continue
            k = min(len(r) for r in rs)
            y = np.mean([r.RH_pct.values[:k] - r.RH_pct.values[7:10].mean() for r in rs], axis=0)   # vs first flush end
            axi.plot(rs[0].time_s.values[:k], y, color=COLORS[leaf], lw=2, label=f"{leaf} (n={len(rs)})")
        r0 = rs[0]
        meas = r0.pump_pct < r0.pump_pct.max()
        for _, gg in r0[meas].groupby((meas != meas.shift()).cumsum()[meas]):
            axi.axvspan(gg.time_s.iloc[0], gg.time_s.iloc[-1] + 1, color="#eeeeee", zorder=0)
        axi.set(title=lab, xlabel="time (s)  (grey = measuring phase)", ylabel="RH - first flush end (%RH)")
        axi.grid(alpha=.3)
        axi.legend(frameon=False, fontsize=9)
    lo, hi = min(x.get_ylim()[0] for x in ax[:n]), max(x.get_ylim()[1] for x in ax[:n])
    for x in ax[:n]:
        x.set_ylim(lo, hi)
    xb, w = np.arange(len(LEAVES)), 0.8 / n
    for j, lab in enumerate(SETS):
        ax[n].bar(xb + (j - (n - 1) / 2) * w, g.mean().loc[lab].slope.reindex(LEAVES), w,
                  yerr=g.std().loc[lab].slope.reindex(LEAVES), capsize=3, color=BARS[j % len(BARS)], label=lab)
    ax[n].set_xticks(xb, LEAVES)
    ax[n].set(ylabel="RH slope in the measuring phase (%RH/min)", title="slope from 2 s, mean ± sd")
    ax[n].legend(frameon=False, fontsize=9)
    ax[n].grid(axis="y", alpha=.3)
    fig.tight_layout()
    fig.savefig(a.out, dpi=120)
    print("\nfigure:", a.out)

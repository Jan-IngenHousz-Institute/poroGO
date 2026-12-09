"""Load and analyse saved runs (all CSV formats written so far).

    df, meta = load_run(find_run("leaf01_test2"))
    cyc, sec = summarize(df)          # per closed phase, and mean +/- sd per section
    print(summary_markdown(df))

    all_df = combine_runs({"holes2": ["fakeleaf_holes2_..."], "holes4": [...]})   # repeats in one table
    closed_slopes(all_df).groupby("label").slope_pct_min.agg(["mean", "std", "count"])

Definitions (see docs/co2-method.md):
  phase end value = mean of the last `window_s` seconds of the phase
  dRH  = RH at end of closed phase - RH at end of the flush before it            [% RH]
  dR   = (ratio at end of closed phase / ratio at end of that flush - 1) x 100   [%]
  slope = linear RH rise rate during the closed phase                             [% RH / s]
  dR/R0 (plots) = ratio / (ratio at end of the section's first phase) - 1, in %
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional, Tuple

import numpy as np
import pandas as pd

from .runs import DATA_DIR


# -- loading ----------------------------------------------------------------------------------------
def find_run(query: str, data_dir: Path = DATA_DIR) -> Path:
    """A CSV path, a run whose file name is exactly `query` (with or without .csv), else the most recent CSV
    under data_dir whose name contains `query` (so "..._091226" no longer picks the newer "..._091226_2")."""
    p = Path(query)
    if p.suffix == ".csv" and p.exists():
        return p
    files = list(Path(data_dir).rglob("*.csv"))
    stem = query[:-4] if query.lower().endswith(".csv") else query
    exact = [f for f in files if f.stem.lower() == stem.lower()]
    if exact:
        return max(exact, key=lambda f: f.stat().st_mtime)
    hits = [f for f in files if query.lower() in f.stem.lower()]
    if not hits:
        raise FileNotFoundError(f"no run matching '{query}' in {data_dir}")
    return max(hits, key=lambda f: f.stat().st_mtime)


def load_run(path) -> Tuple[pd.DataFrame, dict]:
    """Read a run CSV -> (data with columns time_s, section, sec_name, phase, block, pump_pct, RH_pct[, ratio]), meta."""
    path = Path(path)
    meta = {"file": path.name}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if not line.startswith("#"):
                break
            key, _, val = line[1:].partition(":")
            meta[key.strip()] = val.strip()
    return prepare(pd.read_csv(path, comment="#")), meta


def combine_runs(runs, data_dir: Path = DATA_DIR) -> pd.DataFrame:
    """Several saved runs in one table, with columns label, rep (1, 2, ... per label) and file added.
    runs = {label: [run names]} (e.g. one label per fake leaf) or a list of names (label = run name).
    time_s, section and block stay per run: group by (label, rep, ...) when comparing."""
    if not isinstance(runs, dict):
        runs = {str(name): [name] for name in runs}
    parts = []
    for label, names in runs.items():
        for rep, name in enumerate([names] if isinstance(names, str) else names, start=1):
            d, meta = load_run(find_run(name, data_dir))
            parts.append(d.assign(label=label, rep=rep, file=meta["file"]))
    return pd.concat(parts, ignore_index=True)


def closed_slopes(df: pd.DataFrame, skip_s: float = 2.0) -> pd.DataFrame:
    """RH slope of every closed phase (pump 0) in %RH/min, skipping the first skip_s seconds (sensor lag).
    Works on one run or on combine_runs() output. Per label: closed_slopes(df).groupby("label").slope_pct_min
    .agg(["mean", "std", "count"])."""
    df = df if "label" in df else prepare(df).assign(label="run", rep=1)
    rows = []
    for (label, rep, block), g in df[df["pump_pct"] == 0].groupby(["label", "rep", "block"], sort=False):
        g = g[g["time_s"] >= g["time_s"].iloc[0] + skip_s]
        if len(g) < 3:                                            # too short after the skip: no slope
            continue
        rows.append({"label": label, "rep": rep, "section": g["section"].iloc[0], "sec_name": g["sec_name"].iloc[0],
                     "block": block, "t0": g["time_s"].iloc[0], "n": len(g),
                     "slope_pct_min": 60 * np.polyfit(g["time_s"], g["RH_pct"], 1)[0]})
    return pd.DataFrame(rows)


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    """Normalise any run table (saved CSV or live data): adds phase, section, sec_name and block if missing."""
    if "block" in df and "sec_name" in df:
        return df
    df = df.rename(columns={"pump_duty_pct": "pump_pct"}).copy()
    if "phase" not in df:                                         # RH-only runs: phases from the pump state
        df["phase"] = np.where(df["pump_pct"] > 0, "run_flush", "run_closed")
    tag = df["phase"].str.split("_").str[0]
    if "section" not in df:                                       # first session format: new section when the tag changes
        df["section"] = (tag != tag.shift()).cumsum() - 1
    names, seen = {}, {}
    for s, t in zip(df["section"], tag):                          # readable section names: blank, leaf, blank2
        if s not in names:
            seen[t] = seen.get(t, 0) + 1
            names[s] = t if seen[t] == 1 or t[-1].isdigit() else f"{t}{seen[t]}"
    df["sec_name"] = df["section"].map(names)
    df["block"] = ((df["phase"] != df["phase"].shift()) | (df["pump_pct"] != df["pump_pct"].shift())
                   | (df["section"] != df["section"].shift())).cumsum() - 1
    return df


# -- summary ----------------------------------------------------------------------------------------
def _blocks(df: pd.DataFrame, window_s: float) -> pd.DataFrame:
    out = []
    for b, g in df.groupby("block", sort=True):
        end = g["time_s"].iloc[-1]
        w = g[g["time_s"] >= end - window_s]
        row = {"block": b, "section": g["section"].iloc[0], "sec_name": g["sec_name"].iloc[0],
               "phase": g["phase"].iloc[0], "pump": g["pump_pct"].iloc[0], "t0": g["time_s"].iloc[0], "t1": end,
               "n": len(g), "RH_end": w["RH_pct"].mean(),
               "slope": np.polyfit(g["time_s"], g["RH_pct"], 1)[0] if len(g) >= 3 else np.nan}
        if "ratio" in g:
            row["R_end"] = w["ratio"].mean()
        out.append(row)
    return pd.DataFrame(out)


def summarize(df: pd.DataFrame, window_s: float = 5.0) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """(per closed phase vs the flush before it, mean +/- sample sd per section)."""
    bl = _blocks(prepare(df), window_s)
    rows = []
    for prev, cur in zip(bl.itertuples(), bl.iloc[1:].itertuples()):
        if cur.pump == 0 and prev.pump > 0 and cur.section == prev.section:
            r = {"section": cur.sec_name, "t0": cur.t0, "dur_s": cur.t1 - cur.t0, "dRH": cur.RH_end - prev.RH_end,
                 "slope_RH_per_s": cur.slope}
            if "R_end" in bl:
                r["dR_pct"] = (cur.R_end / prev.R_end - 1) * 100
            rows.append(r)
    cyc = pd.DataFrame(rows)
    if cyc.empty:
        return cyc, cyc
    cols = [c for c in ("dR_pct", "dRH", "slope_RH_per_s") if c in cyc]
    sec = cyc.groupby("section", sort=False)[cols].agg(["mean", "std", "count"])
    return cyc, sec


def summary_markdown(df: pd.DataFrame, window_s: float = 5.0, title: Optional[str] = None) -> str:
    """Markdown tables of the per-cycle and per-section results (for printing and the results log)."""
    cyc, sec = summarize(df, window_s)
    lines = [f"### {title}", ""] if title else []
    if cyc.empty:
        return "\n".join(lines + ["(no closed phase after a flush found)"])
    has_r = "dR_pct" in cyc
    lines += ["| section | n | " + ("ΔR [%] | " if has_r else "") + "ΔRH [%RH] | RH slope [%RH/s] |",
              "|---|---|" + ("---|" if has_r else "") + "---|---|"]
    for name, row in sec.iterrows():
        f = lambda c, d: f"{row[(c, 'mean')]:+.{d}f} ± {row[(c, 'std')]:.{d}f}" if row[(c, 'count')] > 1 \
            else f"{row[(c, 'mean')]:+.{d}f}"
        lines.append(f"| {name} | {int(row[('dRH', 'count')])} | " + (f"{f('dR_pct', 3)} | " if has_r else "")
                     + f"{f('dRH', 2)} | {f('slope_RH_per_s', 3)} |")
    lines += ["", "<details><summary>per cycle</summary>", "",
              "| section | t [s] | " + ("ΔR [%] | " if has_r else "") + "ΔRH | slope |",
              "|---|---|" + ("---|" if has_r else "") + "---|---|"]
    for r in cyc.itertuples():
        lines.append(f"| {r.section} | {r.t0:.0f} | " + (f"{r.dR_pct:+.3f} | " if has_r else "")
                     + f"{r.dRH:+.2f} | {r.slope_RH_per_s:+.3f} |")
    lines += ["", "</details>", "", f"_mean ± sample sd over cycles; phase values = mean of last {window_s:g} s._"]
    return "\n".join(lines)


# -- plotting ---------------------------------------------------------------------------------------
def plot_run(df: pd.DataFrame, fig=None, title: str = ""):
    """Top: dR/R0 per section (if CO2 data). Bottom: RH. Orange = pump ON. Returns the figure."""
    import matplotlib.pyplot as plt
    df = prepare(df)
    has_r = "ratio" in df and df["ratio"].notna().any()
    fig = fig or plt.figure(figsize=(11, 6 if has_r else 4))
    axes = fig.subplots(2, 1, sharex=True) if has_r else [fig.subplots()]
    for _, g in df.groupby("block"):                              # shading + section starts
        if g["pump_pct"].iloc[0] > 0:
            for ax in axes:
                ax.axvspan(g["time_s"].iloc[0], g["time_s"].iloc[-1], color="tab:orange", alpha=0.15, lw=0)
    for s, g in df.groupby("section"):
        t0 = g["time_s"].iloc[0]
        for ax in axes:
            ax.axvline(t0, color="0.4", lw=0.8, ls="--")
        label = str(g["phase"].iloc[0]).split("_")[0]
        axes[0].text(t0, 0.97, f" {label}", transform=axes[0].get_xaxis_transform(), fontsize=8, va="top")
        if has_r:
            first = g[g["block"] == g["block"].iloc[0]]
            r0 = first["ratio"].tail(5).mean()                     # baseline = end of the section's first phase
            axes[0].plot(g["time_s"], (g["ratio"] / r0 - 1) * 100, ".-", color="tab:green", ms=3)
        axes[-1].plot(g["time_s"], g["RH_pct"], ".-", color="tab:blue", ms=3)
    if has_r:
        axes[0].set_ylabel("ΔR/R0 per section [%]")
    axes[-1].set_ylabel("RH [%]")
    axes[-1].set_xlabel("time [s] (pauses removed)")
    for ax in axes:
        ax.grid(alpha=0.3)
    axes[0].set_title(title)
    fig.tight_layout()
    return fig

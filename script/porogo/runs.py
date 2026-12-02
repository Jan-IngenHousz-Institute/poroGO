"""Measurement runs: build a session, run it with a live plot, save it.

A session is a list of phases (name, prompt, pump %, duration s). A phase with a prompt pauses
(pump off) until Enter is pressed and starts a new section (e.g. blank -> leaf -> blank2).

    session = cycles("blank", 3, "No leaf: close on blank", first_flush=60) + cycles("leaf", 5, "Clamp the leaf")
    with PoroGO() as dev:
        df, meta = run_session(dev, session)
    ask_and_save(df, meta)
"""
from __future__ import annotations

import csv
import time
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

import pandas as pd

Phase = Tuple[str, Optional[str], float, float]          # (name, prompt, pump %, duration s)
DATA_DIR = Path(__file__).resolve().parents[1] / "measurements"
PUMP = 100


# -- building sessions ------------------------------------------------------------------------------
def cycles(tag: str, n: int, prompt: Optional[str] = None, flush_s: float = 10, closed_s: float = 20,
           first_flush: Optional[float] = None, pump: float = PUMP) -> List[Phase]:
    """n x (flush, closed); the prompt is shown before the first flush (= start of a new section)."""
    out: List[Phase] = []
    for i in range(n):
        f = first_flush if (i == 0 and first_flush) else flush_s
        out += [(f"{tag}_flush", prompt if i == 0 else None, pump, f), (f"{tag}_closed", None, 0, closed_s)]
    return out


def schedule_session(schedule: Sequence[Tuple[float, float]], tag: str = "run") -> List[Phase]:
    """Old-style pump schedule [(duty %, s), ...] as a one-section session (no prompts)."""
    return [(f"{tag}_{'flush' if d > 0 else 'closed'}", None, d, s) for d, s in schedule]


def _g(x: float) -> str:
    return f"{x:g}".replace(".", "p")


def protocol_code(session: Sequence[Phase]) -> str:
    """Short file-name code that follows the session.
    One section: ON-60-60-15-30 (first state, then durations). Regular cycles: B60-3x10-20_L5x10-20_B3x10-20."""
    sections: List[List[Phase]] = []
    for ph in session:
        if ph[1] is not None or not sections:
            sections.append([])
        sections[-1].append(ph)
    if len(sections) == 1:
        return "-".join(["ON" if session[0][2] > 0 else "OFF"] + [_g(p[3]) for p in session])
    parts = []
    for sec in sections:
        letter = sec[0][0][0].upper()
        durs = [p[3] for p in sec]
        flush, closed = (durs[2], durs[3]) if len(durs) >= 4 else (durs[0], durs[1] if len(durs) > 1 else 0)
        regular = len(durs) % 2 == 0 and all(d == flush for d in durs[2::2]) and all(d == closed for d in durs[1::2])
        if regular:
            first = "" if durs[0] == flush else f"{_g(durs[0])}-"
            parts.append(f"{letter}{first}{len(durs) // 2}x{_g(flush)}-{_g(closed)}")
        else:
            parts.append(letter + "-".join(_g(d) for d in durs))
    return "_".join(parts)


# -- running ----------------------------------------------------------------------------------------
def run_session(dev, session: Sequence[Phase], co2: bool = True, sample_s: float = 0.0,
                live: bool = True, led_ma: int = 1) -> Tuple[pd.DataFrame, dict]:
    """Run the session on an open PoroGO. Returns (data, meta). Pauses are removed from the time axis.
    co2=False reads only env (faster, RH-only runs)."""
    from .analysis import plot_run                     # local import keeps device use light
    import matplotlib.pyplot as plt
    if live:
        from IPython.display import display, clear_output

    sig_name, ref_name = dev.channels if co2 else ("sig", "ref")
    if co2:
        dev.spec_flash(led_ma)                         # dummy read: the first flash is often an outlier
    meta = {"start": datetime.now().isoformat(timespec="seconds"), "protocol": protocol_code(session),
            "session": list(session), "signal": f"{sig_name}/{ref_name}" if co2 else "none"}
    rows, sec = [], -1
    fig = None
    t0 = time.perf_counter()
    try:
        for name, prompt, pump, dur in session:
            if prompt is not None or sec < 0:
                if prompt:
                    dev.pump(0)
                    p0 = time.perf_counter()
                    input(f"[{name}] {prompt} -> press Enter to start")
                    t0 += time.perf_counter() - p0
                sec += 1
            dev.pump(pump)
            ps = time.perf_counter() - t0
            while time.perf_counter() - t0 - ps < dur:
                env = dev.env()
                cs = dev.co2_signal(led_ma) if co2 else (None, None)
                if isinstance(env, dict) and "RH" in env and cs is not None:
                    s, r = cs
                    rows.append({"time_s": round(time.perf_counter() - t0, 2), "section": sec, "phase": name,
                                 "pump_pct": pump, "RH_pct": env["RH"], "T_C": env.get("T"),
                                 sig_name: s, ref_name: r, "ratio": (s / r) if (co2 and r) else None})
                    if co2 and s and s > 65000:
                        print("warning: signal saturated -> lower the gain (spec_set_gain)")
                    if live:
                        df = pd.DataFrame(rows)
                        if fig is None:
                            fig = plt.figure(figsize=(11, 6 if co2 else 4))
                        fig.clf()
                        plot_run(df, fig=fig, title=f"{name}  {rows[-1]['time_s'] - ps:.0f}/{dur:g} s  |  "
                                 f"pump {'ON' if pump else 'OFF'}  |  RH {env['RH']:.1f} %")
                        clear_output(wait=True)
                        display(fig)
                time.sleep(sample_s)
    finally:
        dev.pump(0)
        if fig is not None:
            plt.close(fig)
    df = pd.DataFrame(rows)
    if not co2:
        df = df.drop(columns=["sig", "ref", "ratio"], errors="ignore")
    return df, meta


# -- saving -----------------------------------------------------------------------------------------
def save_run(df: pd.DataFrame, meta: dict, name: str, fig=None, data_dir: Path = DATA_DIR) -> Path:
    """Save to <data_dir>/<YYYY-MM-DD>/<name>_<protocol>_<DDMMYY>.csv/.png, never overwriting (_2, _3, ...)."""
    start = datetime.fromisoformat(meta["start"])
    name = "".join(c if c.isalnum() or c in "-_" else "_" for c in (name or "test"))
    out = Path(data_dir) / f"{start:%Y-%m-%d}"
    out.mkdir(parents=True, exist_ok=True)
    base = stem = f"{name}_{meta['protocol']}_{start:%d%m%y}"
    k = 2
    while (out / f"{stem}.csv").exists():
        stem, k = f"{base}_{k}", k + 1
    with open(out / f"{stem}.csv", "w", newline="", encoding="utf-8") as f:
        for key in ("start", "protocol", "session", "signal"):
            f.write(f"# {key}: {meta[key]}\n")
        df.to_csv(f, index=False, float_format="%.5g")
    if fig is not None:
        fig.savefig(out / f"{stem}.png", dpi=150, bbox_inches="tight")
    return out / f"{stem}.csv"


def ask_and_save(df: pd.DataFrame, meta: dict, show: bool = True) -> Optional[Path]:
    """Final plot + summary, then ask 'Save? [y/N]' and a name (e.g. leaf01)."""
    import matplotlib.pyplot as plt
    from .analysis import plot_run, summary_markdown
    fig = plt.figure(figsize=(11, 6 if "ratio" in df else 4))
    plot_run(df, fig=fig, title=f"{meta['protocol']}  |  {meta['start'].replace('T', ' ')}")
    if show:
        from IPython.display import display
        display(fig)
    print(summary_markdown(df))
    path = None
    if input("Save? [y/N]: ").strip().lower() in ("y", "yes"):
        path = save_run(df, meta, input("Name (e.g. leaf01): ").strip(), fig=fig)
        print("Saved:", path.with_suffix(""), "(.csv + .png)")
    else:
        print("Not saved.")
    plt.close(fig)
    return path

"""Figures for the v5 RH (fake-leaf) report of 2026-12-09 -> docs/reports/figures/.

Run: python script/make_report_v5_rh.py
Data: script/measurements/series/v51ch_pla_fakeleaf_block.csv (series 1) and v51ch_pla_fakeleaf_mixed.csv (series 2),
photos fakeleaf_v5_leaves/setup_091226.jpg. Same analysis as control.ipynb (closed-phase RH slope, first 2 s skipped).
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SERIES = ROOT / "script" / "measurements" / "series"
OUT = ROOT / "docs" / "reports" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

LEAVES = ["noholes", "holes2", "holes4", "holes8"]
HOLES = {"noholes": 0, "holes2": 2, "holes4": 4, "holes8": 8}
HOLE_MM2 = np.pi * 1.6 ** 2 / 4                         # one D1.6 hole
COLORS = {"noholes": "#257de0", "holes2": "#f47230", "holes4": "#00b894", "holes8": "#f2a600"}   # = notebook
NAMES = {"block": "Series 1: blocks (0×3, 2×3, 4×3, 8×3)", "mixed": "Series 2: mixed order (0-2-4-8-8-4-2-0-8-2-0-4)"}
SCHEDULE = [(100, 10), (0, 10)] * 3
INK, INK2 = "#191919", "#666666"

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.8, "legend.frameon": False,
                     "axes.titlesize": 10, "axes.titlelocation": "left"})


def load(name):
    df = pd.read_csv(SERIES / f"v51ch_pla_fakeleaf_{name}.csv", comment="#")
    df["start"] = pd.to_datetime(df.start)
    return df


def slopes(df, skip=2):
    """RH slope (%RH/min) of every closed phase, first `skip` samples dropped; k = closed phase 1..3 in the run."""
    d = df.assign(cycle=(df.phase != df.phase.shift()).cumsum())
    s = (d[d.pump_pct == 0].groupby(["leaf", "rep", "cycle"], sort=False)
         .apply(lambda g: 60 * np.polyfit(g.time_s.iloc[skip:], g.RH_pct.iloc[skip:], 1)[0])
         .rename("slope").reset_index())
    s["k"] = s.groupby(["leaf", "rep"]).cumcount() + 1
    s["area"] = s.leaf.map(HOLES) * HOLE_MM2
    return s


def shade(ax):
    t = 0
    for duty, dur in SCHEDULE:
        if duty:
            ax.axvspan(t, t + dur, color="#f0f0f0", zorder=0, lw=0)
        t += dur


data = {n: load(n) for n in ("block", "mixed")}
sl = {n: slopes(d) for n, d in data.items()}

# 1. photos: the 4 fake leaves in a row (left to right 0, 2, 4, 8 holes) and the setup
img = Image.open(SERIES / "fakeleaf_v5_leaves_091226.jpg")
w, h = img.size
leaves = img.crop((int(0.33 * w), int(0.07 * h), int(0.77 * w), int(0.985 * h))).rotate(90, expand=True)
leaves.thumbnail((1400, 1400))
leaves.save(OUT / "2026-12-09_v5_leaves.jpg", quality=88)
img = Image.open(SERIES / "fakeleaf_v5_setup_091226.jpg")
w, h = img.size
setup = img.crop((0, int(0.30 * h), int(0.92 * w), int(0.63 * h)))
setup.thumbnail((1400, 1400))
setup.save(OUT / "2026-12-09_v5_setup.jpg", quality=88)

# 2. slope vs open area: one panel per series, colour = leaf; series 1 means as grey reference in panel 2
ref = sl["block"].groupby("leaf", sort=False).agg(area=("area", "first"), m=("slope", "mean"))
fig, axs = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
rng = np.random.default_rng(1)
for ax, n in zip(axs, ("block", "mixed")):
    s = sl[n]
    if n == "mixed":
        ax.plot(ref.area, ref.m, "--", color="#9c9c9c", lw=1.5, zorder=1, label="series 1 mean")
    for leaf in LEAVES:
        g = s[s.leaf == leaf]
        ax.scatter(g.area + rng.uniform(-0.25, 0.25, len(g)), g.slope, s=14, color=COLORS[leaf], alpha=0.45, lw=0, zorder=2)
        ax.errorbar(g.area.iloc[0], g.slope.mean(), yerr=g.slope.std(), fmt="o", ms=8, capsize=4, lw=2,
                    color=COLORS[leaf], mec="white", mew=1.5, zorder=3, label=leaf)
    ax.set_title(NAMES[n])
    ax.set_xlabel("open area (mm²)")
    ax.set_xticks([HOLES[l] * HOLE_MM2 for l in LEAVES], [f"{HOLES[l] * HOLE_MM2:.0f}" for l in LEAVES])
axs[0].set_ylabel("RH rise, closed phase (%RH/min)")
axs[1].legend(loc="upper left", fontsize=8)
fig.tight_layout()
fig.savefig(OUT / "2026-12-09_v5_slope_vs_area.png", dpi=200)
plt.close(fig)

# 3. every closed phase in measuring order (run by run), colour = leaf
fig, axs = plt.subplots(2, 1, figsize=(9, 5.2), sharey=True)
for ax, n in zip(axs, ("block", "mixed")):
    s = sl[n]
    runs = data[n].groupby(["leaf", "rep"], sort=False).start.first().sort_values().reset_index()
    for i, r in runs.iterrows():
        g = s[(s.leaf == r.leaf) & (s.rep == r.rep)]
        x = i + (g.k - 2) * 0.22
        ax.plot(x, g.slope, "-", color=COLORS[r.leaf], lw=1.5, alpha=0.6)
        ax.plot(x, g.slope, "o", color=COLORS[r.leaf], ms=5, mec="white", mew=1)
    ax.set_xticks(range(len(runs)), [f"{HOLES[l]}" for l in runs.leaf])
    ax.set_xlim(-0.6, len(runs) - 0.4)
    ax.set_title(NAMES[n])
    ax.set_ylabel("%RH/min")
axs[1].set_xlabel("runs in measuring order (label = number of holes); 3 dots = closed phases 1-2-3 of the run")
handles = [plt.Line2D([], [], marker="o", ls="-", color=COLORS[l], label=l) for l in LEAVES]
axs[0].legend(handles=handles, ncol=4, fontsize=8, loc="upper left")
fig.tight_layout()
fig.savefig(OUT / "2026-12-09_v5_phases_in_order.png", dpi=200)
plt.close(fig)

# 4. mean RH trace per leaf ± sd between runs, one panel per series
fig, axs = plt.subplots(1, 2, figsize=(9, 3.4), sharey=True)
for ax, n in zip(axs, ("block", "mixed")):
    d = data[n]
    avg = d.assign(t=d.time_s.round()).groupby(["leaf", "t"], sort=False).RH_pct.agg(["mean", "std"]).reset_index()
    shade(ax)
    for leaf in LEAVES:
        a = avg[avg.leaf == leaf]
        ax.fill_between(a.t, a["mean"] - a["std"], a["mean"] + a["std"], color=COLORS[leaf], alpha=0.2, lw=0)
        ax.plot(a.t, a["mean"], color=COLORS[leaf], lw=2, label=leaf)
    ax.set_title(NAMES[n].split(" (")[0])
    ax.set_xlabel("time (s)   grey = pump on (flush)")
axs[0].set_ylabel("RH (%), mean ± sd of 3 runs")
axs[0].legend(ncol=2, fontsize=8, loc="upper right")
fig.tight_layout()
fig.savefig(OUT / "2026-12-09_v5_rh_traces.png", dpi=200)
plt.close(fig)

# 5. T during each series (conditions)
fig, ax = plt.subplots(figsize=(9, 2.4))
for n, col in (("block", "#666666"), ("mixed", "#191919")):
    d = data[n]
    clock = d.start + pd.to_timedelta(d.time_s, unit="s")
    ax.plot(clock, d.T_C, ".", ms=2, color=col)
    ax.annotate(NAMES[n].split(":")[0], (clock.iloc[0], d.T_C.iloc[0]), xytext=(10, -4), textcoords="offset points",
                fontsize=8, color=INK2, va="top")
ax.set_ylabel("T (°C)")
ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter("%H:%M"))
fig.tight_layout()
fig.savefig(OUT / "2026-12-09_v5_temperature.png", dpi=200)
plt.close(fig)
print("figures in", OUT)


# ------------------------------------------------------------------ numbers used in the text and table
def stats(s):
    g = s.groupby("leaf", sort=False).slope
    runs = s.groupby(["leaf", "rep"], sort=False).slope.mean().groupby("leaf", sort=False).std()
    return pd.DataFrame({"mean": g.mean(), "sd": g.std(), "n": g.count(), "sd_runs": runs}).reindex(LEAVES)


st = {n: stats(s) for n, s in sl.items()}
st2 = {n: stats(s[s.k > 1]) for n, s in sl.items()}          # without the first closed phase of each run
m1, m2 = st["block"]["mean"], st["mixed"]["mean"]
cond = {}
for n, d in data.items():
    c = d.assign(cycle=(d.phase != d.phase.shift()).cumsum())
    rh0 = c[c.pump_pct == 0].groupby(["leaf", "rep", "cycle"]).RH_pct.first()
    cond[n] = (rh0.min(), rh0.max(), d.T_C.min(), d.T_C.max())


def f(x, d=1):
    return f"{x:.{d}f}"


# ------------------------------------------------------------------ PDF (reportlab)
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image as RLImage, KeepTogether, ListFlowable, ListItem, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

pdfmetrics.registerFont(TTFont("Arial", "C:/Windows/Fonts/arial.ttf"))        # Unicode: ° ± ² × –
pdfmetrics.registerFont(TTFont("Arial-Bold", "C:/Windows/Fonts/arialbd.ttf"))
pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold")
BODY = ParagraphStyle("body", fontName="Arial", fontSize=9.5, leading=13, alignment=TA_LEFT, spaceAfter=5)
SMALL = ParagraphStyle("small", parent=BODY, fontSize=8, leading=10.5, textColor=colors.HexColor(INK2))
H1 = ParagraphStyle("h1", parent=BODY, fontName="Arial-Bold", fontSize=15, leading=19, spaceAfter=2)
H2 = ParagraphStyle("h2", parent=BODY, fontName="Arial-Bold", fontSize=11, leading=14, spaceBefore=8, spaceAfter=4)
W = A4[0] - 36 * mm                                                         # text width


def P(t, s=BODY):
    return Paragraph(t, s)


def bullets(items):
    return ListFlowable([ListItem(P(t), leftIndent=10, value="•") for t in items], bulletType="bullet",
                        start="•", leftIndent=10, bulletFontName="Arial", bulletFontSize=9)


def fig(name, caption, width=W):
    path = OUT / name
    w, h = Image.open(path).size
    return KeepTogether([RLImage(str(path), width=width, height=width * h / w), P(caption, SMALL), Spacer(1, 4)])


b, x = st["block"], st["mixed"]
step = [m1["holes2"] / 2, (m1["holes4"] - m1["holes2"]) / 2, (m1["holes8"] - m1["holes4"]) / 4]   # per added hole

story = [
    P("poroGO casing v5: RH performance with fake leaves (9 Dec 2026)", H1),
    Spacer(1, 4),
    P("1. Fake leaves", H2),
    fig("2026-12-09_v5_leaves.jpg", "Left to right: no holes, 2, 4 and 8 holes."),
    P("Holder printed in PLA (grey) with a Kapton (polyimide) film window; holes laser-cut, 1.6 mm diameter "
      "(2.01 mm² each), so 0, 4.0, 8.0 and 16.1 mm² open area. Wet filter paper behind the Kapton is the water "
      "source; the holes play the role of stomata."),
    P("2. Measurement setup", H2),
    fig("2026-12-09_v5_setup.jpg", "v5 casing with the 4-hole leaf clamped in the window (left).", width=W * 0.7),
    P("The leaf is clamped over the chamber window; the BME280 in the chamber reads RH once per second. "
      "Each run: 3 × (10 s pump on = flush with room air, 10 s pump off = closed chamber). "
      "Metric: slope of RH in each closed phase (%RH/min, first 2 s skipped for sensor lag). "
      "3 runs per leaf, so 9 closed phases per leaf. Series 1: blocks (0×3, 2×3, 4×3, 8×3). "
      "Series 2: mixed order (0-2-4-8-8-4-2-0-8-2-0-4), leaf clamped fresh every run."),
    P("3. Results", H2),
]
rows = [["Leaf", "Area (mm²)", "Series 1: blocks", "Series 2: mixed"]]
for leaf in LEAVES:
    rows.append([leaf, f(HOLES[leaf] * HOLE_MM2), f"{f(b.loc[leaf, 'mean'])} ± {f(b.loc[leaf, 'sd'])}",
                 f"{f(x.loc[leaf, 'mean'])} ± {f(x.loc[leaf, 'sd'])}"])
tbl = Table(rows, colWidths=[24 * mm, 24 * mm, 34 * mm, 34 * mm], hAlign="LEFT")
tbl.setStyle(TableStyle([
    ("FONT", (0, 0), (-1, -1), "Arial", 8.5), ("FONT", (0, 0), (-1, 0), "Arial-Bold", 8.5),
    ("ALIGN", (1, 0), (-1, -1), "RIGHT"), ("LINEBELOW", (0, 0), (-1, 0), 0.8, colors.HexColor(INK2)),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f5f5")]),
    ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
story += [
    KeepTogether([P("RH rise rate in the closed chamber (%RH/min), mean ± sd of 9 closed phases per leaf.", SMALL),
                  tbl]),
    Spacer(1, 8),
    fig("2026-12-09_v5_slope_vs_area.png", "Figure 1. Rise rate vs open area. Small dots: single closed phases; "
        "large dot and bar: mean ± sd; dashed: series 1 means."),
    fig("2026-12-09_v5_phases_in_order.png", "Figure 2. Every closed phase in measuring order (3 dots = one run). "
        "Series 1 is flat; series 2 drifts within runs and scatters.", width=W * 0.88),
    P("4. Discussion", H2),
    bullets([
        f"<b>No leak.</b> The leaf without holes gives {f(m1['noholes'])} ± {f(b.loc['noholes', 'sd'])} %RH/min in "
        f"series 1: the seals and the Kapton hold. This sets the noise floor of one closed phase at about 2 %RH/min.",
        f"<b>Clear separation in blocks.</b> In series 1 neighbouring leaves differ by at least "
        f"{f(min(m1['holes4'] - m1['holes2'], m1['holes8'] - m1['holes4']))} %RH/min, more than 4 times the sd.",
        f"<b>Not proportional to area.</b> The first 2 holes add {f(step[0])} %RH/min per hole, further holes about "
        f"{f(step[1])}. Likely reason: closely spaced holes share the air above them. The fake leaves show the "
        f"chamber responds, but they are not a calibration for real leaves.",
        f"<b>Mixed order is much less repeatable</b> (sd up to {f(x['sd'].max())}; holes8 {f(m2['holes8'])} instead of "
        f"{f(m1['holes8'])}; 2 and 4 holes no longer separated). Causes: moisture from the previous leaf (the no-hole "
        "leaf after a 2-hole leaf reads 10.0 → 6.2 → 4.4 %RH/min), the sensor warming 2–3 °C during each series, "
        "and clamping / paper wetness (dropping the first closed phase does not remove the scatter).",
        "<b>Next.</b> Warm up the board 15 min, 60 s flush after clamping, repeat the mixed series (target sd ≤ 3 "
        "%RH/min), one wet-paper run without Kapton, then the same test on v8.",
    ]),
    P("Data: script/measurements/series/v51ch_pla_fakeleaf_block.csv, v51ch_pla_fakeleaf_mixed.csv; photos "
      "fakeleaf_v5_leaves_091226.jpg, fakeleaf_v5_setup_091226.jpg. Report: python script/make_report_v5_rh.py.",
      SMALL),
]


def footer(canvas, doc):
    canvas.setFont("Arial", 7.5)
    canvas.setFillColor(colors.HexColor(INK2))
    canvas.drawString(18 * mm, 10 * mm, "poroGO · v5 RH fake-leaf test · 2026-12-09")
    canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"{doc.page}")


pdf = ROOT / "docs" / "reports" / "2026-12-09_v5_rh_fakeleaf.pdf"
SimpleDocTemplate(str(pdf), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm,
                  bottomMargin=16 * mm, title="poroGO v5 RH fake-leaf test", author="poroGO").build(
    story, onFirstPage=footer, onLaterPages=footer)
print("report:", pdf)

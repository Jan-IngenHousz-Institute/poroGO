"""Regenerate the annotated figures in docs/figures/ (used by docs/parameters-and-plots.md).

    python script/make_doc_figures.py [run]      # default run: leaf01_test2 (run 2)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from porogo.analysis import _blocks, find_run, load_run, plot_run

OUT = Path(__file__).resolve().parents[1] / "docs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
W = 5.0                                                   # end-of-phase window (s), as in the analysis
df, meta = load_run(find_run(sys.argv[1] if len(sys.argv) > 1 else "leaf01_test2"))
bl = _blocks(df, W)

# -- Figure 1: whole session, annotated ---------------------------------------------------------------
fig = plot_run(df, title="Session overview (run 2: blank -> leaf -> blank2)")
fig.set_size_inches(12, 6.5)
ax1, ax2 = fig.axes
leaf0 = bl[bl.sec_name == "leaf"].iloc[0]
box = dict(boxstyle="round", fc="white", ec="0.6", alpha=0.95)
arrow = dict(arrowstyle="->", color="0.2")
ax1.annotate("section start: new baseline R0\n(end of this first flush)", xy=(leaf0.t0, 0.35), xytext=(20, 1.2),
             fontsize=8, bbox=box, arrowprops=arrow)
ax1.annotate("glitch (single spike)", xy=(395, 2.1), xytext=(300, 1.6), fontsize=8, bbox=box, arrowprops=arrow)
ax2.annotate("orange = pump ON (flush with room air)", xy=(30, 31.5), xytext=(10, 38), fontsize=8, bbox=box, arrowprops=arrow)
ax2.annotate("white = pump OFF (closed):\nleaf transpires -> RH rises", xy=(170, 35.5), xytext=(185, 39.5), fontsize=8,
             bbox=box, arrowprops=arrow)
ax2.annotate("blank: closed phases stay flat", xy=(100, 29.3), xytext=(40, 34.5), fontsize=8, bbox=box, arrowprops=arrow)
fig.tight_layout()
fig.savefig(OUT / "fig1_session_overview.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# -- Figure 2: one leaf cycle, how dRH, slope and dR are computed --------------------------------------
fl, cl = bl.iloc[8], bl.iloc[9]                           # leaf flush + the closed phase after it
g = df[(df.time_s >= fl.t0 - 2) & (df.time_s <= cl.t1 + 4)]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 6.5), sharex=True)
for ax in (a1, a2):
    ax.axvspan(fl.t0, fl.t1, color="tab:orange", alpha=0.15, lw=0, label="pump ON (flush)")
    for b in (fl, cl):
        ax.axvspan(b.t1 - W, b.t1, color="0.5", alpha=0.18, lw=0, label="end window (last 5 s)" if b is fl else None)
    ax.grid(alpha=0.3)

a2.plot(g.time_s, g.RH_pct, ".-", color="tab:blue")
c = df[df.block == cl.block]
k, b0 = np.polyfit(c.time_s, c.RH_pct, 1)
a2.plot(c.time_s, k * c.time_s + b0, "--", color="k", lw=1, label=f"linear fit: RH slope = {k:+.3f} %RH/s")
for b in (fl, cl):
    a2.hlines(b.RH_end, b.t1 - W, b.t1, color="tab:red", lw=2)
xa = cl.t1 + 1.5
a2.annotate("", xy=(xa, cl.RH_end), xytext=(xa, fl.RH_end), arrowprops=dict(arrowstyle="<->", color="tab:red"))
a2.text(xa + 0.4, (cl.RH_end + fl.RH_end) / 2, f"ΔRH = {cl.RH_end - fl.RH_end:+.2f} %RH", color="tab:red", va="center", fontsize=9)
a2.set_ylabel("RH [%]")
a2.set_xlabel("time [s]")
a2.legend(loc="upper left", fontsize=8)

a1.plot(g.time_s, g.ratio, ".-", color="tab:green")
for b in (fl, cl):
    a1.hlines(b.R_end, b.t1 - W, b.t1, color="tab:red", lw=2)
a1.annotate("", xy=(xa, cl.R_end), xytext=(xa, fl.R_end), arrowprops=dict(arrowstyle="<->", color="tab:red"))
a1.text(xa + 0.4, (cl.R_end + fl.R_end) / 2, f"ΔR = {(cl.R_end / fl.R_end - 1) * 100:+.3f} %", color="tab:red",
        va="center", fontsize=9)
a1.set_ylabel("S = f7_630 / f4_515")
a1.set_title("One leaf cycle: phase end values (red) and the per-cycle changes")
a1.set_xlim(g.time_s.min() - 1, cl.t1 + 9)
fig.tight_layout()
fig.savefig(OUT / "fig2_cycle_parameters.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# -- Figure 3: two-state dye model (illustration, not measured) ----------------------------------------
p = np.linspace(0, 5000, 400)
A0, Ainf, alpha = 0.80, 0.20, 1 / 1500
A = (A0 + Ainf * alpha * p) / (1 + alpha * p)
R = (A0 - A) / (A - Ainf)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4))
a1.plot(p, A, color="tab:purple")
a1.axhline(A0, ls="--", color="0.5"); a1.text(4900, A0 - 0.03, "A0 (0 ppm)", ha="right", fontsize=8)
a1.axhline(Ainf, ls="--", color="0.5"); a1.text(4900, Ainf + 0.015, "A∞ (saturated)", ha="right", fontsize=8)
a1.set(xlabel="CO2 [ppm]", ylabel="A (absorbance-like signal)", title="Measured signal A: curved, saturates")
a2.plot(p, R, color="tab:purple")
a2.set(xlabel="CO2 [ppm]", ylabel="R = (A0 - A) / (A - A∞)", title="R: straight line, slope = α")
for ax in (a1, a2):
    ax.grid(alpha=0.3)
fig.suptitle("Two-state dye model - ILLUSTRATION with made-up A0, A∞, α (not measured)", fontsize=10)
fig.tight_layout()
fig.savefig(OUT / "fig3_dye_model_illustration.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("written:", *sorted(p.name for p in OUT.glob("*.png")))

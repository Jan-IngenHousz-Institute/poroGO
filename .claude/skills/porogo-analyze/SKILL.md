---
name: porogo-analyze
description: Analyse a saved poroGO measurement run (CSV in script/measurements) - per-section ΔR (CO2 ratio), ΔRH and RH slope, analysis plot - interpret it against the blanks and append the result to the results log in docs/co2-method.md. Use when the user says /porogo-analyze <run name>, "analyse run X", or shares a new run's summary.
---

# Analyse a poroGO run

Argument: part of a run name (e.g. `leaf03`) or a CSV path. No argument -> the most recently saved run
(`ls -t script/measurements/*/*.csv | grep -v _analysis | head -1`).

## Steps
1. Run the analysis (from the repo root):
   `PYTHONIOENCODING=utf-8 python script/analyze.py <run>`
   It prints a markdown summary and writes `<run>_analysis.png` next to the CSV.
2. Look at the `_analysis.png` (Read tool) for spikes, drifts, or phases that did not settle; a single spike can
   dominate a section's sd (example: run 2 blank2 spike at ~395 s).
3. Interpret with the rules in `docs/co2-method.md` (sections 2 and 6):
   - Blanks give the noise level. Leaf effect is real if |leaf - blank| >= ~3x blank sd and the sign is consistent.
   - ΔRH / RH slope: transpiration (leaf >> blank expected).
   - ΔR: CO2 signal, but may contain a humidity effect; sign meaning depends on the breath test (open question).
   - Compare both blanks; a big difference = drift during the session.
4. Append to `docs/co2-method.md` under "## 6. Results log": a `### Run N (<date>) - <protocol>` heading, the
   section table from the script output (not the per-cycle details), and 2-4 bullet points of interpretation.
   Update "## 7. Open questions" if the run answers one.
5. Reply briefly: the section table, the verdict (RH detected? CO2 signal distinguishable?), and one next step.

## Notes
- Works with all CSV formats (RH-only runs, first session format, section format). `--window <s>` changes the
  end-of-phase averaging window (default 5 s; use ~2 s for phases shorter than 10 s).
- Package: `script/porogo/analysis.py` (`load_run`, `summarize`, `summary_markdown`, `plot_run`).
- Do not commit; the user decides when to commit.

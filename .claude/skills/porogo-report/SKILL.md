---
name: porogo-report
description: Build a poroGO presentation or report (PowerPoint, Word/PDF, or markdown) from docs/co2-method.md and the saved runs in script/measurements, with figures generated from the CSVs. Use when the user asks for slides, a progress update, a report or a summary for their supervisor about poroGO.
---

# poroGO presentation / report

## 1. Ask only what is missing (one AskUserQuestion, max 3 questions)
- Audience and purpose (supervisor update, group meeting, report).
- Format: PowerPoint (.pptx) / Word (.docx) / PDF / markdown in `docs/reports/`.
- Which runs (default: every run in the results log of `docs/co2-method.md`).

## 2. Gather (do not re-derive what docs already say)
- `docs/co2-method.md`: method, protocol, results log, open questions = the content source.
- For each run: `PYTHONIOENCODING=utf-8 python script/analyze.py <run>` (summary table + `_analysis.png`).

## 3. Figures
- Load the `dataviz` skill before making new charts. Use `script/porogo/analysis.py` (`load_run`, `summarize`,
  `plot_run`) so figures match the analysis. Typical figures:
  1. Time course of one session (ΔR/R0 + RH, pump-ON shading) = `_analysis.png`.
  2. Leaf vs blank bars: ΔR and ΔRH per section, mean ± sd, from `summarize`.
  3. Setup photo/diagram if the user provides one.
- Save generated figures to `docs/reports/figures/`.

## 4. Structure (adapt length to the audience)
1. Goal: porometer (transpiration) + optical CO2 on one board.
2. Setup: board (AS7341 + LED, BME280, piezo pump), dye film, chamber, pump flush/closed cycles.
3. Method: S = f7_630/f4_515, ΔR/R0 per section, per-cycle ΔR / ΔRH vs blanks; R = (A0-A)/(A-Ainf) as the path to ppm.
4. Results: one slide/section per run, numbers from the analysis tables.
5. Interpretation: what is proven (RH) vs suggestive (CO2) and why (humidity cross-talk, sign unknown).
6. Next steps: from "Open questions" in docs.

## 5. Build
- PowerPoint: load the `pptx` skill. Word: `docx` skill. PDF: `pdf` skill. Markdown: write `docs/reports/<date>_<topic>.md`.
- Output to `docs/reports/`. State numbers exactly as in the analysis; label uncalibrated quantities as such (no ppm).
- Tell the user the file path; do not commit.

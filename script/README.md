# poroGO scripts

```
script/
├── porogo/                 reusable package
│   ├── device.py           PoroGO: serial connection (open once), env, pump, spec_flash, co2_signal
│   ├── runs.py             sessions (cycles, schedule_session), run_session (live plot), save_run, ask_and_save
│   └── analysis.py         load_run (all CSV formats), summarize, summary_markdown, plot_run
├── analyze.py              CLI: python script/analyze.py <run name or csv>
├── make_doc_figures.py     regenerates docs/figures/ (annotated plots for docs/parameters-and-plots.md)
├── notebooks/
│   ├── measure.ipynb       measurement notebook (session + RH-only schedule)
│   └── draft-measure-porogo-rh.ipynb   first exploration notebook (kept for reference)
├── measurements/<YYYY-MM-DD>/      saved runs (git-ignored; commit single runs with git add -f)
└── requirements.txt
```

Setup: `pip install -r script/requirements.txt`

Method, protocol and results: [../docs/co2-method.md](../docs/co2-method.md).
Parameters and plots explained: [../docs/parameters-and-plots.md](../docs/parameters-and-plots.md).
Claude Code skills in `.claude/skills/`: `/porogo-analyze`, `/porogo-report`, `/porogo-firmware`.

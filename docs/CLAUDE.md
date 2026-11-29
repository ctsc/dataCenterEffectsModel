# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project state

Update (2026-11-23): plan.md is complete (Steps 0-10); deliverables are in `submission/`. Read `progress.md` first for the current step and next actions.

This is a course project (CSC8840, Georgia State, Fall 2026, Dr. Xiaolin Hu), Option 2: a system dynamics model of how data center development affects Coweta County, Georgia. As of the first session the folder holds only documents and no code, build system or tests yet. It is not a git repository.

Source documents (read these before making modeling decisions):
- `project.md`: the assignment (deliverables, grading, report outline). Presentation is 60% and report is 40%.
- `CarterTierney_CSC8840_ProjectProposal.pdf`: the approved scope, stocks, loops and goals. Treat it as the spec. Extract text with `pdftotext -layout` or `python -I` with pypdf (the Read tool's PDF rendering needs poppler, which is not installed).
- `plan.md`: the step-by-step execution plan. Work through it top to bottom and tick checkboxes as steps finish.
- `manual.md`: the only work that needs the human (Carter). Do not put automatable work there.
- `progress.md`: running status log. Update it at the end of every work session and after each plan milestone.
- `decisions.md`: log of every judgment call (what, why, alternatives, date). Add an entry whenever a default or fallback is chosen instead of asking.

## Model scope (from the proposal, do not expand without logging a decision)

- Tool: NetLogo 7 System Dynamics Modeler, with BehaviorSpace for batch runs. One-year time unit, dt = 0.125, 20-year runs.
- Four sectors: electricity/grid, water, county finance, population/housing/opposition. Each is built and tested alone, then linked.
- Six stocks: energized data center capacity (MW), grid capacity added for data centers (MW), water supply capacity (MGD), cumulative county net fiscal impact ($ million), population, community opposition (0 to 1). Auxiliaries: water stress, electricity rate index, housing cost index.
- Four loops: one reinforcing (data center tax revenue funds property tax relief, which lowers opposition and speeds build-out) and three balancing (opposition slows permitting; grid capacity follows contracted load after a delay and caps energization; water stress triggers capacity expansion after a delay).
- Base case is Project Sail (900 MW, nine buildings, Prologis, closed-loop cooling, about 300,000 gal/day peak water, about $100M/yr tax at full build-out in about 10 years). Larger scenarios add Bridgeport, Project Pegasus and Project Peach.

## Architecture (planned, per `plan.md`)

- A Python reference model (`analysis/reference_model.py`, Euler integration at the same dt) is the test oracle. The NetLogo model (`model/DataCenterSD.nlogox`) must match it to within 1% at year 20 before validation and experiments run.
- `data/parameters.csv` is the single source of every constant (value, unit, source or ASSUMPTION, low/high range). The equations live in `notes/model_spec.md`. Neither the NetLogo model nor the Python model should hard-code constants that are missing from `parameters.csv`.
- Experiments E0-E10 are BehaviorSpace setups in `experiments/`, with results as CSVs. `analysis/make_figures.py` regenerates every figure in `figures/` from those CSVs, so figures are never hand-made.

## Rules that are easy to get wrong

- Any parameter without a public source must be labeled ASSUMPTION and included in the sensitivity analysis. Never present an assumed number as sourced, and never invent a citation. Web-verify facts about Project Sail (appeal and referendum status), county budget and utility data before using them.
- Keep one definition of the net benefit indicator, in `notes/model_spec.md`, and use it everywhere.
- Complexity is capped by the proposal. A correct, fast, validated model beats a larger one. Validation (units, extreme conditions, time step, comparison with other metro Atlanta counties, sensitivity) must pass before the main experiments.
- AI use must be fully disclosed in the final report. Log each use in `ai_use_log.md`.

## Deliverables and naming

- Report PDF (10-12 pages excluding cover and references, Times New Roman 12 pt, single spaced, single column), slides PPTX, and a code zip, all named `FinalProject_2026_CTierney.*` and assembled in `submission/`.
- The report follows the outline in `project.md`: cover, problem statement, system description, M&S goals, simulation model (diagram, operation, code or pseudo code, snapshots), experimental design, results and analysis, conclusions, future work, references.
- Live demo needs at least two configurations that show interesting behavior. The 14-minute slot is about 6 min slides, 6 min demo, 2 min Q&A.
- `project.md` gives the due date as "12/9/2025", which is probably a typo for 2026. This is listed in `manual.md` for Carter to confirm.

## Environment

Windows 11, PowerShell is primary and Git Bash is available. NetLogo 7 and Python packages (pandas, numpy, matplotlib, scipy) may not be installed yet, since plan Step 0.2 checks and installs them. Headless BehaviorSpace runs go through the NetLogo command line.

## Commands (what exists now)

Run from a neutral directory (for example `C:/dev/scratch`) with plain `python` (not `-I`, packages are in the user site).

- Python reference tests: `python analysis/test_reference.py`
- Regenerate the NetLogo model from the spec and parameters: `python model/build_nlogox.py [--dt 0.125] [--out path]`. Never edit `model/DataCenterSD.nlogox` by hand, edit the generator.
- NetLogo vs reference check (must print PASS, worst diff about 1e-12): `python analysis/compare_models.py`
- Run any BehaviorSpace experiment headless from Python: `analysis/nl.py` (`experiment_xml`, `run_setup`). NetLogo 7.0.4 lives at `C:/dev/nl704`; the shipped `.bat` breaks on spaces in paths, so Python calls `java` directly.
- Validation: `python analysis/validate.py`, `compare_counties.py`, `sensitivity.py`, `gate.py` (all pass).
- Experiments and outputs: `run_experiments.py` -> `findings.py` -> `make_figures.py` -> `report/build_report.py` -> `slides/build_slides.py` -> `analysis/package.py`. GUI snapshots: `analysis/snapshots.py`.
- Diagrams: `python analysis/make_diagrams.py` (needs Graphviz `dot`, portable copy at `C:/dev/graphviz/Graphviz-12.2.1-win64/bin`).

Any change to an equation must be made in `notes/model_spec.md`, `analysis/reference_model.py` and `model/build_nlogox.py` together, followed by `compare_models.py`. Constants live only in `data/parameters.csv`.

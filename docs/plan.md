# plan.md: CSC8840 Final Project (Option 2, Data Center System Dynamics Model)

Sources: `project.md` (assignment) and `CarterTierney_CSC8840_ProjectProposal.pdf` (proposal).
Anything only Carter can do is in `manual.md`. Everything below is meant to be executed by Claude end to end, in order, with no questions asked.

## Execution rules (read first)

1. Work top to bottom. Tick each checkbox (`- [x]`) in this file as the step is done, so a restart can resume from the first unticked box.
2. Never stop to ask. When a choice is needed, take the default written in the step, and record the choice in `decisions.md` (what, why).
3. Every step has a **Done when** test. If it fails, fix and retest. After 3 failed attempts, use the step's **Fallback**, log it in `decisions.md`, and keep going.
4. Log every use of AI/tools in `ai_use_log.md` as you go (what was generated, what was verified). It feeds the report's disclosure section.
5. Every parameter traces to a public source or is labeled ASSUMPTION. Never invent a source or a number presented as sourced. Web-verify facts about Project Sail, the appeal and referendum status, budget and utility data before using them. Record URLs in `data/sources.md`.
6. **Data gaps:** when a value cannot be found publicly, label it ASSUMPTION and also add an item to `manual.md` under "Data gaps Carter may be able to fill" (what is missing, who or where to get it, which parameter it replaces). Only add it if a human could realistically obtain it (e.g., county staff, a records request, a paywalled document). Do not add items nobody could obtain.
6b. Keep complexity per the proposal: 4 sectors, 6 stocks (energized DC MW, grid capacity added, water supply capacity, cumulative county net fiscal impact, population, community opposition), 3 auxiliaries (water stress, electricity rate index, housing cost index), 1 reinforcing and 3 balancing loops, one-year time unit, dt = 0.125, 20-year runs. Quality beats extra features.
7. Do not run git commands that change history. This folder is not a repo. Keep dated copies of the model in `model/archive/` after each milestone.

## Step 0: Setup

- [x] 0.1 Create folders: `model/ model/archive/ data/ experiments/ analysis/ figures/ report/ slides/ notes/` and files `ai_use_log.md`, `decisions.md`, `manual.md` (already written, do not overwrite).
  - Done when: all exist.
- [x] 0.2 Check for NetLogo 7 (look in `C:\Program Files\`, `where netlogo`, `netlogo-headless`). If missing, download the official NetLogo 7 Windows release from ccl.northwestern.edu/netlogo and install or unzip to `C:\dev\netlogo`. Check Python 3 with pandas, numpy, matplotlib, scipy, python-docx or reportlab as needed (`pip install` what's missing).
  - Done when: `NetLogo_Console` or headless script runs a trivial model, and `python -c "import pandas, numpy, matplotlib, scipy"` works.
  - Fallback: if NetLogo cannot be installed, build the model in Python (Step 3 reference model becomes the primary model, with an equivalent stock-and-flow diagram drawn in matplotlib/graphviz), log it in `decisions.md`, and add a `manual.md` item to port it into NetLogo.
- [x] 0.3 Confirm headless BehaviorSpace works: run a toy `.nlogox` with a tiny experiment from the command line and read the CSV.
  - Done when: a CSV is produced.

## Step 1: Research and parameters

- [x] 1.1 Research and record facts for the system description in `data/sources.md` (claim, value, URL, access date). Cover:
  - Project Sail: 900 MW, 9 buildings, Prologis, April 2026 3-2 rezoning, closed-loop air cooling, ~300,000 gal/day peak water, ~$100M/yr tax at full build-out in about 10 years, current status of the Superior Court appeal and referendum petition.
  - Other proposals: Bridgeport, Project Pegasus (filed), Project Peach (rezoning reverted October 2026), with MW sizes where public.
  - Coweta County: population and growth (Census estimates, ACS), housing costs (median value, rent), FY2027 budget, millage rate, tax digest, county data center ordinance.
  - Water: Coweta Water and Sewerage Authority capacity and demand, Georgia EPD withdrawal permit, Metropolitan North Georgia Water Planning District plan figures.
  - Electricity: Georgia PSC orders and Georgia Power filings on large-load customers, residential rate, grid-upgrade cost allocation, typical capacity build lead time.
  - LBNL 2024 US Data Center Energy Usage Report: load factors, water intensity per MWh for closed-loop vs evaporative cooling.
  - Done when: each item has at least one source, or is marked "not found, ASSUMPTION".
- [x] 1.2 Research comparison counties that already host data centers (e.g., Douglas, Fayette, Newton/Stanton Springs, Fulton): MW, tax revenue, water use, rate or housing changes where public. Save to `data/comparison_counties.csv`.
  - Done when: at least 3 counties with at least 2 usable metrics each, or documented as unavailable.
- [x] 1.3 Build `data/parameters.csv`: name, symbol, value, unit, source or ASSUMPTION, low, high (for sensitivity). Include initial values for all stocks and all delays, elasticities and thresholds. Pick defaults so the base case (Sail only) lands near known published figures (about $100M/yr tax at 900 MW build-out, ~300k gal/day water).
  - Done when: every model constant used later appears here with a unit and range.
- [x] 1.4 Define the **net benefit indicator** once, in `notes/model_spec.md` (default: a resident welfare index = cumulative net fiscal impact per capita converted to per-household dollars, minus the cumulative extra household cost from the electricity rate and housing cost index increases, minus a water-stress penalty term; weights labeled ASSUMPTION). Net benefit is positive when the index is above the no-data-center baseline.
  - Done when: formula and units written down.

## Step 2: Model specification

- [x] 2.1 Write `notes/model_spec.md`: for every stock, flow and auxiliary give the equation, units and meaning, sector by sector, plus every cross-sector link, scenario control and switch. Include:
  - **Electricity/grid:** contracted load, energization rate capped by available grid capacity, grid build rate with multi-year delay (balancing), electricity rate index with a payer switch (ratepayers or data centers).
  - **Water:** baseline plus data center demand (closed-loop vs evaporative intensity), water stress = demand/capacity, expansion triggered by stress after a delay (balancing), drought shock.
  - **County finance:** data center tax revenue (reduced by abatement), added service and infrastructure costs, property tax relief, cumulative net fiscal impact.
  - **Population/housing/opposition:** population from baseline growth plus data center jobs, housing cost index, opposition in [0, 1] driven by construction disruption, water stress, electricity rates and housing costs, reduced by property tax relief (reinforcing loop), and opposition scaling permitting and build-out rate (balancing).
  - A feedback switch `opposition-links-on?` that cuts opposition's inputs and its effect on permitting.
  - **Scenario controls:** build-out size (900 Sail only; plus Bridgeport/Pegasus; plus Peach), build-out speed (years to full build-out), cooling type, grid upgrade payer, tax abatement 0-100%, drought on/off with year and severity, feedback switch.
  - Done when: every symbol in the spec has units and appears in `parameters.csv`, and a unit audit of every equation passes (write `data/units_check.md`).
- [x] 2.2 Draw the **causal loop diagram** and the **stock-and-flow diagram** (graphviz or matplotlib, saved to `figures/causal_loop.png` and `figures/stock_flow.png`), clearly marking the 1 reinforcing and 3 balancing loops.
  - Done when: both figures exist and the loops are labeled R1, B1, B2, B3.

## Step 3: Reference model (Python) as test oracle

- [x] 3.1 Implement the full model in `analysis/reference_model.py` as Euler integration with dt = 0.125 over 20 years, parameters read from `parameters.csv`, with all scenario controls as function arguments. Return a DataFrame of all stocks and auxiliaries over time.
  - Done when: base case runs, no NaN, no negative stocks, opposition within [0, 1].
- [x] 3.2 Hand-check three behaviors in a test file `analysis/test_reference.py`: (a) zero data centers equals baseline, (b) grid capacity lags contracted load by the delay under a step input, (c) full 900 MW build-out gives tax revenue near the $100M/yr calibration target. Tune ASSUMPTION parameters (not sourced ones) if the calibration target is missed, and log it.
  - Done when: tests pass.

## Step 4: NetLogo model

- [x] 4.1 Build `model/DataCenterSD.nlogox` with the NetLogo 7 System Dynamics Modeler (stocks, flows and converters as the proposal says), or generate the `.nlogox` file programmatically if hand-drawing is not possible. Build and test each sector alone with stubbed inputs first (electricity, water, finance, population/opposition), in this order, archiving a copy after each:
  - [x] 4.1a Electricity/grid
  - [x] 4.1b Water
  - [x] 4.1c County finance
  - [x] 4.1d Population/housing/opposition
  - Done when each: runs 20 years, units consistent, behavior matches the Python reference sector with the same inputs (compare to within 1%).
- [x] 4.2 Link sectors one link at a time (energized MW to water demand, energized MW to tax revenue, grid and rates to opposition, water stress to opposition, tax relief to opposition, housing and disruption to opposition, opposition to permitting/build-out), re-running the reference comparison after each.
  - Done when: full-model NetLogo output matches `reference_model.py` for the base case and three other scenario settings to within 1% on all stocks at year 20.
  - Fallback: if the SD Modeler can't represent a piece, implement it in NetLogo code with the same Euler dt = 0.125. Stock-and-flow structure stays identical.
- [x] 4.3 Add the NetLogo interface: sliders/choosers/switches for every scenario control, monitors (year, energized MW, rate index, water stress, net fiscal impact, housing index, opposition, population, net benefit), and plots (one per impact area). Add `setup` and `go` buttons. A 20-year run must finish in under about 1 minute at demo speed.
  - Done when: interface loads with no errors and `setup`/`go` run through 20 years.
- [x] 4.4 Add header documentation in the NetLogo Info tab (what the model is, how to use, how it works, parameters, credits) and comment non-obvious equations.
  - Done when: Info tab is filled in.

## Step 5: Validation (goal 5)

Record every test, setting and result in `experiments/validation_log.md` as each is run.

- [x] 5.1 **Dimensional consistency:** complete `data/units_check.md`, every equation checked.
  - Done when: no unit mismatches remain.
- [x] 5.2 **Extreme-condition tests** (run in NetLogo headless, compare to expectations): zero build-out equals baseline; 10x build-out; zero water capacity; abatement 0% and 100%; opposition forced to 0 and 1; zero delays; very long delays.
  - Done when: stocks stay bounded and non-negative, with sensible direction of change. Fix model bugs otherwise.
- [x] 5.3 **Time-step test:** run dt = 0.5, 0.25, 0.125, 0.0625 on the base case and a large scenario.
  - Done when: year-20 outputs differ by less than 2% between 0.125 and 0.0625 (otherwise decide on a smaller dt, log it, and update the whole pipeline).
- [x] 5.4 **Comparison with metro Atlanta counties** using `data/comparison_counties.csv`: compare model-implied tax revenue per MW, water use per MW and rate/housing effects against those counties. Table in the log.
  - Done when: the comparison table exists. Where the model is outside the observed range, document why or adjust ASSUMPTION parameters.
- [x] 5.5 **Sensitivity analysis:** one-at-a-time sweeps of every ASSUMPTION parameter across its low/high range, on base case outputs. Produce a ranked effect table and a tornado chart. Optionally run a Latin hypercube over the top parameters.
  - Done when: `experiments/sensitivity_results.csv` and `figures/tornado.png` exist.
- [x] 5.6 **Gate:** all of 5.1-5.5 pass or have documented, justified exceptions in `validation_log.md`. Only then go on. Archive the model as `model/archive/DataCenterSD_validated.nlogox`.

## Step 6: Experiments (goals 1-4)

Use BehaviorSpace headless in NetLogo (the model is deterministic, so one run per setting). Save setups as `experiments/*.xml` and outputs as `experiments/E*_results.csv`. Record at each timestep or at least yearly: electricity rate index, water stress, cumulative net fiscal impact, housing cost index, population, opposition, energized MW, net benefit. If a run is too slow, run the same grid in `reference_model.py` only after verifying it matches NetLogo on spot checks, and log this.

- [x] 6.1 E0 baseline (no data centers) and E1 base case (Sail only).
- [x] 6.2 E2 build-out size: 0, 450, 900, 1800, 3000+ MW, including the Sail plus Bridgeport/Pegasus and plus Peach scenarios.
- [x] 6.3 E3 build-out speed: 5, 10, 15, 20 years to full build-out.
- [x] 6.4 E4 size x speed full grid for the net benefit surface.
- [x] 6.5 E5 cooling type (closed-loop vs evaporative) with and without a drought.
- [x] 6.6 E6 grid upgrade payer (ratepayers vs data centers).
- [x] 6.7 E7 tax abatement at 0, 25, 50, 75 and 100%.
- [x] 6.8 E8 policy combinations (best and worst case from E5-E7 together).
- [x] 6.9 E9 feedback strength: opposition links off vs on across the E2/E3 grid. Also record whether and when opposition stalls build-out.
- [x] 6.10 E10 sensitivity of key conclusions (net benefit sign thresholds) to the top assumption parameters from 5.5.
  - Done when (each): CSV exists with the expected number of rows, no NaN, and the setup file is saved.
- [x] 6.11 Find the **net benefit thresholds** (the size, speed and policy settings where the net benefit index crosses the baseline) and write them in `experiments/findings.md` as the answer to goal 2, along with answers to goals 1, 3 and 4 with numbers.
  - Done when: each of the 5 goals has a numeric, written answer.

## Step 7: Analysis and figures

- [x] 7.1 Write `analysis/make_figures.py` that regenerates every figure from the CSVs. Follow the `dataviz` skill for style (colorblind-safe, labeled axes with units, readable at slide size). Figures:
  - Base case 4-panel time series (grid and rates; water; finance; population, housing, opposition)
  - Size x speed net benefit heatmap/contour with the zero-line threshold
  - Policy comparison charts (cooling, payer, abatement, combos) against base case
  - Feedback on vs off comparison
  - Tornado chart (sensitivity)
  - Time-step convergence table
  - Done when: running the script reproduces all PNGs in `figures/` (and PDFs if useful).
- [x] 7.2 Capture 2 NetLogo interface snapshots for the report: use NetLogo's `export-interface`/`export-view`/`export-plot` command headless or a scripted run, saved as `figures/snapshot_1.png`, `figures/snapshot_2.png`.
  - Done when: both files exist and show plots and monitors with data.
  - Fallback: render the interface-equivalent plots in matplotlib, and add a `manual.md` item to take real screenshots.
- [x] 7.3 Identify **two demo configurations** that show interesting behavior (e.g., the base case against a fast large build-out with opposition stalling permits; closed-loop against evaporative cooling under drought). Save the exact slider settings in `notes/demo_script.md` with a narration script for about 6 minutes: what to set, what to point at, what to say.
  - Done when: each configuration's settings reproduce the intended behavior in the model.

## Step 8: Report

- [x] 8.1 Write the report in `report/` (Markdown or Word, then convert), following the required outline: cover page; problem statement; general description of the system; goals of the M&S study; the simulation model (structure diagram, explanation of operation, key equations/pseudo code, 1-2 snapshots, parameter table); experimental design and how it serves each goal (E0-E10 mapped to goals); simulation results and analysis with data and figures; conclusions including what was learned and the model's limitations; future work; references; AI-use disclosure section built from `ai_use_log.md`.
  - Done when: all sections exist with real numbers from the CSVs (no placeholders, "TBD" or "XX").
- [x] 8.2 Produce `report/FinalProject_2026_CTierney.pdf`: Times New Roman 12 pt, single spaced, single column, **10-12 pages excluding cover and references**. Use the `docx` skill or `pdf` skill as appropriate and convert. Check the page count programmatically and trim or expand.
  - Done when: body is 10-12 pages, fonts verified, every figure legible, references complete.
- [x] 8.3 Fact-check pass: re-read the report and verify every number against `parameters.csv`, `findings.md` and the CSVs, and every factual claim about Coweta/Sail against `data/sources.md`. Fix mismatches.
  - Done when: a checklist `notes/factcheck.md` shows each claim verified.

## Step 9: Slides

- [x] 9.1 Build `slides/FinalProject_2026_CTierney.pptx` using the `pptx` skill: about 6-8 slides for ~6 minutes, following the report outline (problem and context; system and goals; model structure; experiment design; 2-3 key results with numbers; conclusions and future work; AI-use disclosure). One idea per slide, large figures from `figures/`, speaker notes included.
  - Done when: the deck renders with no overflow or missing images (render to images and inspect each slide).

## Step 10: Packaging

- [x] 10.1 Assemble `submission/` with `FinalProject_2026_CTierney.pdf`, `FinalProject_2026_CTierney.pptx` and `FinalProject_2026_CTierney.zip` (model `.nlogox`, `experiments/` setups and CSVs, `analysis/` scripts, `data/parameters.csv`, `data/sources.md`, a README with how to open the model, rerun BehaviorSpace and regenerate figures). Not DEVSJAVA, so no package hierarchy is needed.
  - Done when: files named exactly as above, and the zip opens and the README steps work from a clean copy (test by unzipping elsewhere and running one experiment and `make_figures.py`).
- [x] 10.2 Final self-check against `project.md`: presentation content meets the requirements (two configurations, numerical results shown), report outline complete, AI use disclosed, numerical analysis present, model correct and robust.
  - Done when: `notes/final_checklist.md` shows every requirement ticked with where it is satisfied.
- [x] 10.3 Update `manual.md` with the final status: which items remain for Carter and any fallbacks used.
  - Done when: `manual.md` is current. Then stop. The remaining work is Carter's.

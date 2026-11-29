# decisions.md

Log of every judgment call made while building the project. Add an entry whenever a default, fallback or interpretation is chosen instead of asking Carter. Newest at the bottom.

Format:

```
## D<number>: <short title> (<date>)
- Decision: what was chosen
- Why: reason
- Alternatives: what else was considered
- Impact: files or steps affected, and what to revisit if it turns out wrong
```

## D1: Report due date read as 12/9/2026 (2026-11-23)
- Decision: treat the deadline in `project.md` ("12/9/2025") as 12/9/2026 at 11:59pm.
- Why: the project is for Fall 2026, so 2025 is almost certainly a typo.
- Alternatives: none plausible.
- Impact: Carter should confirm in iCollege (listed in `manual.md`).

## D2: Decision log lives at the project root (2026-11-23)
- Decision: use `decisions.md` at the project root. `plan.md` and `CLAUDE.md` refer to this file, not `notes/decisions.md`.
- Why: Carter asked for a `decisions.md` alongside `progress.md` and `CLAUDE.md`.
- Alternatives: `notes/decisions.md` (the earlier plan).
- Impact: none beyond the path.

## D3: NetLogo install location and headless launcher (2026-11-23)
- Decision: NetLogo 7.0.4 was extracted (no admin) from the official MSI to `C:\dev\netlogo`, then copied to `C:\dev\nl704`. Headless runs use `C:\dev\nl704\nl-headless.sh` (a bash wrapper that calls `org.nlogo.headless.Main` directly), e.g. `nl-headless.sh --model <nlogox> --setup-file <xml> --experiment <name> --table <csv>`.
- Why: the shipped `netlogo-headless.bat` breaks on paths with spaces (quoting bug), and the MSI extract path has a space.
- Alternatives: run the MSI installer (needs admin/GUI).
- Impact: `README` for the submission must give this command. Verified: a toy BehaviorSpace run on Logistic Growth returned 0.2314 at t=1, matching the analytic 0.2315.

## D4: NetLogo model will be generated programmatically (2026-11-23)
- Decision: a Python script (`model/build_nlogox.py`) writes `model/DataCenterSD.nlogox` in the System Dynamics Modeler XML format (`<systemDynamics dt=...>` with stock, reservoir, rate, converter, binding elements), so the model opens in the NetLogo SD Modeler and shows the stock-and-flow diagram.
- Why: the format is plain XML (verified from the Wolf Sheep SD sample), and generating it keeps the model, spec and Python reference consistent.
- Alternatives: hand-drawing in the GUI (not possible unattended).
- Impact: Step 4. Diagram layout (x,y) is set by the script.

## D5: Seven stocks, not six (2026-11-23)
- Decision: add a seventh state variable, contracted load C (MW), to the six proposal stocks. C is signed at a rate throttled by opposition; grid capacity G follows C after a delay (D_grid); energized E follows G (tau_energize).
- Why: the proposal's balancing loop says grid capacity follows contracted load after a delay and DCs cannot energize beyond grid capacity. A delay needs state, and the opposition-to-permitting link needs a place to act (the signing rate). A cascade C -> G -> E satisfies E <= G automatically.
- Alternatives: make contracted load an auxiliary driven by clock time (then opposition cannot slow cumulative signing).
- Impact: report describes six core stocks plus one supporting stock. Spec in `notes/model_spec.md`.

## D6: Finance sector combines county government and schools (2026-11-23)
- Decision: cumulative net fiscal impact F covers county government plus school system. Revenue per MW comes from the EIG model (county 33%, schools 67%). Abatement is modeled as a share of gross DC revenue that fades linearly (abate0 = 0.907 fading to 0 over T_abate = 16.1 years), fitted to the EIG incentive schedule.
- Why: most of the tax base goes to schools, and the EIG analysis reports both. A fitted fade reproduces EIG's 26.9% incentive share (fit gives 27.0%) without tracking building ages.
- Alternatives: county government only; per-building abatement clocks.
- Impact: `rev_per_MW`, `abate0`, `T_abate` (see `analysis/derive_eig.py`). The 100% abatement test uses abate0 = 1 and a very long T_abate.

## D7: Net benefit is computed against the no-data-center baseline (2026-11-23)
- Decision: the model reports raw indices. The net benefit indicator (dollars per household per year) is computed in analysis as scenario minus the E0 baseline run at the same year, so counterfactual drift in housing and water demand is removed.
- Why: avoids analytic counterfactual formulas inside the model and keeps one definition (in `notes/model_spec.md`).
- Alternatives: compute inside NetLogo with extra stocks.
- Impact: every experiment set must include E0 with the same other parameters.

## D8: Project Pegasus size assumed 400 MW (2026-11-23)
- Decision: size_pegasus = 400 MW (ASSUMPTION); size_bridgeport = 1,500 MW; size_peach = 700 MW. Scenario sizes: Sail 900; Sail+Bridgeport+Pegasus 2,800; plus Peach 3,500.
- Why: the Coweta Pegasus MW is not published; trackers conflict with a different Pegasus in LaGrange (400 MW). Bridgeport and Peach come from trackers (secondary).
- Alternatives: leave Pegasus out.
- Impact: listed under manual.md data gaps; included in sensitivity.

## D9: Opposition feedback switch cuts the opposition-to-permitting link (2026-11-23)
- Decision: `opposition-links-on?` = false sets the permitting factor to 1, so opposition is still computed and reported but cannot slow signing.
- Why: opposition only acts on the system through permitting, so cutting that link removes the whole feedback (balancing and reinforcing loops through opposition).
- Alternatives: also freeze opposition at O0 (identical dynamics for all other variables).
- Impact: goal 4 experiments (E9).

## D10: Build-out timing calibrated to the EIG schedule (2026-11-23)
- Decision: t_sign = 5 yr, D_grid = 2 yr, tau_energize = 1 yr. In the base case 90% of Sail's 900 MW is energized by year 9.0 and 97% by year 11.4.
- Why: S7 says the last of nine buildings comes online in year 9. A grid delay of 4 years (first guess) left only 78% energized at year 10 because of the exponential tail of the delay cascade.
- Alternatives: D_grid = 4 with t_sign = 3 (90% at year 12).
- Impact: D_grid range is now 1-6 for sensitivity. The grid delay is still the binding constraint in fast build-out scenarios.

## D11: Opposition-loop weights tuned so feedback is visible (2026-11-23)
- Decision: a_c = 1.0, a_r = 1.5, relief_share = 0.2, s_perm = 1.2 (all ASSUMPTIONS, all inside their sensitivity ranges).
- Why: with the first-guess weights (a_c 0.5, a_r 3.0, relief_share 0.25, s_perm 1.0) the tax-relief loop drove opposition to zero in the larger scenarios and switching feedback off changed almost nothing, which would make goal 4 uninteresting. With the tuned weights opposition peaks at 0.51 (Sail) to 0.68 (3,500 MW, fast), permitting speed drops to as low as 0.37, and 90% energization slips from year 8.9 to 10.1 in the 2,800 MW case.
- Alternatives: keep the first guesses and report that feedback is negligible.
- Impact: sensitivity analysis (E10) must include these weights; the report states they are judgement parameters, not data.

## D12: Eighth state variable cumulative-nb is an accounting stock (2026-11-23)
- Decision: cumulative net benefit is an extra stock (cumulative-nb) fed by a bivalent flow equal to net-benefit, in both the NetLogo and Python models.
- Why: BehaviorSpace metrics at the end of a run cannot integrate a converter, and a stock keeps NetLogo and Python identical.
- Alternatives: integrate in analysis from every-step CSVs (works but needs every-step output for every run).
- Impact: report says six core stocks, one supporting stock (contracted load) and one accounting stock.

## D13: Sector-by-sector build was folded into one generated model (2026-11-23)
- Decision: instead of drawing four sector models by hand and stubbing inputs, `model/build_nlogox.py` generates the full model, and `analysis/compare_models.py` checks it against the reference model across 8 scenarios (all stocks and the full time series). Sector isolation is tested through scenarios (zero build, no-opposition, etc.) and in the validation step.
- Why: the NetLogo file is generated, so sector isolation adds no information beyond an exact match against an independently written reference model.
- Alternatives: separate per-sector NetLogo files with stubs.
- Impact: plan steps 4.1a-d and 4.2 were satisfied by the match test: worst relative difference 5e-12.

## D14: Sensitivity and large grids may use the Python reference model (2026-11-23, executed)
- Decision: for one-at-a-time sensitivity sweeps (about 130 runs) and any large grid, use `analysis/reference_model.py`, spot-checking at least 3 settings per experiment in NetLogo. Main experiments E0-E9 run in NetLogo.
- Why: the two models agree to 5e-12 in 8 scenarios, and JVM start-up per run makes large sweeps slow.
- Alternatives: run everything in NetLogo.
- Impact: executed in analysis/sensitivity.py; 3 NetLogo spot checks agree to 4e-15 (validation_log.md 5.5).

## D15: Zero build-out test uses a 1e-6 tolerance (2026-11-23)
- Decision: the zero-build extreme test accepts |F| and |cumulative-nb| below 1e-6 instead of exactly 0.
- Why: NetLogo computes p-base in closed form, (1 + g dt)^(t/dt), while population is integrated step by step, so P - P_base is about 1e-11 people of floating-point noise. That gives F = 5e-11 $M and nb = 4e-9 $/hh, which is not a model error.
- Alternatives: track the baseline as a stock (adds an extra state only for rounding).
- Impact: analysis/validate.py test 1. All 10 extreme tests pass.

## D16: Sensitivity scope: d_open0 tied to O0; Latin hypercube over ASSUMPTION parameters only (2026-11-23)
- Decision: d_open0 is not swept on its own (it is derived as O0/(1-O0) and moves with O0). The Latin hypercube (400 samples, seed 42) covers the top 8 ASSUMPTION parameters by one-at-a-time swing; sourced values and policy levers (abate0, T_abate) stay at base.
- Why: sweeping d_open0 alone double-counts O0, and mixing policy levers into an uncertainty sample would blur "what we do not know" with "what the county chooses".
- Alternatives: sweep everything jointly.
- Impact: experiments/sensitivity_results.csv, sensitivity_lhs.csv. Result: net benefit is positive in only about 50% of LHS samples, so the report must present the Sail sign as conditional.

## D17: Validation log is written in sections (2026-11-23)
- Decision: analysis/vlog.py writes or replaces one "## 5.x" section of experiments/validation_log.md, so validate.py, compare_counties.py, sensitivity.py and gate.py can be rerun independently. `validate.py --log-only` re-renders 5.2/5.3 from the saved CSVs.
- Why: validate.py originally overwrote the whole log.
- Alternatives: one script for all of Step 5.
- Impact: none on results.

## D18: Build-out speed is varied through t-sign; thresholds use the reference model (2026-11-23)
- Decision: E3 varies the contracting period t-sign over 3, 5, 10, 15, 20 years (not "years to full build-out" directly) and reports the resulting year of 90% energization (7.8, 9.3, 13.5, 17.3, 18.4 years). E4 uses t-sign 3-20 by 7 sizes. Net benefit thresholds (6.11) are roots of 20-year cumulative net benefit found on the Python reference model with a grid scan and Brent's method (D14); three roots were re-run in NetLogo and give cumulative net benefit of 0.00.
- Why: build-out time is an outcome of t-sign plus the grid and energization delays, so it cannot be set exactly; root finding needs hundreds of runs.
- Alternatives: redefine the speed control as years to full build-out.
- Impact: experiments/findings.md, thresholds.csv. Also found: under base assumptions there is no size threshold (net benefit positive at every size); thresholds appear with evaporative cooling (1,458 MW), ratepayer-paid grid (3,687 MW), the worst policy mix (530 MW), and judgement parameters (ql_cost 2,024, k_prox 0.035, O0 0.55).

## D19: Diagram layout regenerated; experiments rerun on the final model file (2026-11-23)
- Decision: after opening the model in the NetLogo GUI for the first time (via the Controlling API, analysis/snapshot/Snap.java), the SD Modeler diagram had overlapping converters and sliders showed long decimals. build_nlogox.py now uses a sector grid layout and power-of-ten slider steps. Equations are unchanged: compare_models.py still PASS (5e-12), and E0-E10, findings and figures were rerun on the regenerated file, giving identical numbers. The validated archive was refreshed.
- Why: the diagram goes in the report and is shown in the demo.
- Alternatives: leave the original layout.
- Impact: model/DataCenterSD.nlogox, model/archive/DataCenterSD_validated.nlogox, figures/sd_modeler.png.

## D20: Snapshot automation declines NetLogo's usage-data dialog (2026-11-23)
- Decision: Snap.java answers "No" to NetLogo 7's first-run "Data Consent" (anonymous usage statistics) dialog so snapshots run unattended.
- Why: the dialog blocks the GUI; declining is the privacy-preserving default and sends nothing.
- Alternatives: ask Carter to click it (only possible interactively).
- Impact: Carter will see the dialog when he first opens NetLogo himself; either answer is fine.

## D21: Report built with python-docx and converted by Word (2026-11-23)
- Decision: report/build_report.py writes the DOCX (Times New Roman 12 body, 10 pt tables and captions) and Microsoft Word (COM via PowerShell) converts it to PDF. All result numbers are read from the experiment CSVs at build time. The two NetLogo snapshots share one figure, and the time-step chart is omitted from the report (its numbers are in the text and in figures/timestep.png) to keep the body at 11 pages.
- Why: exact font control, reproducible, no hand-copied numbers.
- Alternatives: Markdown + pandoc (not installed), reportlab.
- Impact: Carter can edit the DOCX directly if he wants wording changes, then export to PDF from Word.

## D22: Water and fiscal parameters updated from Carter's research (2026-11-27)
- Decision: parameters.csv updated with newly found real values: W0 21 -> 14.5 MGD (ASSUMPTION: ~10 MGD B.T. Brown plant + ~4.45 MGD observed purchases per CCWSA board agendas; the 21.3 MGD Chattahoochee intake is planned 2050 raw-water capacity, not current supply); water_base0 11 -> 8.5 MGD (CCWSA system daily demand 8.26-8.61 MGD, S25); levy_base 171 -> 200 $M (estimate: 19.011 mills county+school M&O x ~$10.9B net M&O digest FLOST back-out; upper bound since school digest is smaller; dedicated SSD levies excluded); resid_rev_base 4500 -> 4800 $M and elec_price 15.5 -> 16.3 c/kWh (Georgia Power Facts & Figures 2025, S26); size_pegasus 400 -> 450 MW (press-reported, S27; the 400 MW Cleanview figure is the Google LaGrange project); size_bridgeport kept at 1500 MW with a tracker-sourced caveat (S30); O0 kept at 0.40 with petition/referendum facts added to the description (S28, S29). rev_per_MW needed no rescaling: it is derived from EIG dollar figures, not a millage rate. New sources S25-S31 in data/sources.md.
- Why: replace ASSUMPTIONs with sourced values before the final rebuild.
- Alternatives: keep W0 at 21 (rejected: it is projected demand/2050 intake capacity, would understate water stress twice over); levy_base at all-levy ~24 mills (rejected: relief is an M&O-budget concept).
- Impact: reference outputs shift modestly (Sail cum. net benefit 2,763 -> 2,655 $/hh; evaporative+drought 660 -> -253 $/hh, so the demo's sign-flip config still works and is sharper). Full rebuild completed same day: validation all PASS (gate PASS), E0-E10 rerun, figures + GUI snapshots regenerated, report rebuilt (12 body pages, 23 references), slides rebuilt, zip repackaged.

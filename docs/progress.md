# progress.md

Running status log for the project. Update at the end of each work session and after each milestone in `plan.md`. Newest entries on top. Record: what was done, what is next, blockers.

## Current status (parameters refreshed and rebuilt, 2026-11-27)

- **All of plan.md (Steps 0-10) is done and current.** On 2026-11-27 `parameters.csv` was updated with Carter's researched values (W0 14.5, water_base0 8.5, levy_base 200, resid_rev_base 4800, elec_price 16.3, size_pegasus 450; sources S25-S31; decisions D22) and the FULL chain was rerun: validation all PASS (gate PASS), E0-E10, findings, figures, GUI snapshots, report (12 body pages, 23 refs), slides, zip. Deliverables in `submission/` are current.
- Key shifts vs the 2026-11-23 build: Sail cum. net benefit +2,763 -> +2,655 $/hh; evaporative+drought Sail +660 -> -253 $/hh; all-four evap+drought cum. net benefit -25,953 -> -26,048 $/hh; evap break-even 1,458 -> 1,472 MW, evap+drought break-even 1,188 -> 548 MW; scenario sizes now 2,850/3,550 MW.
- Remaining work is Carter's only (manual.md: confirm dates, review, upload, rehearse, present).
- **Open concerns:** the net benefit sign for Sail depends on judgement parameters (stated in the report, slides and manual.md). size_sail is 900 MW while sources give 910/972 (D8).
- **Rebuild chain:** `analysis/run_experiments.py` -> `analysis/findings.py` -> `analysis/make_figures.py` -> `report/build_report.py` -> `slides/build_slides.py` -> `analysis/package.py`. Snapshots: `analysis/snapshots.py` (opens the NetLogo GUI).
- **If the model equations change:** edit notes/model_spec.md, reference_model.py and build_nlogox.py together, run test_reference.py and compare_models.py, then the validation scripts (validate.py, compare_counties.py, sensitivity.py, gate.py) and the rebuild chain.

## Log

### 2026-11-27 (Devin, data refresh + full rebuild)
- Carter supplied researched values for most manual.md data gaps. parameters.csv updated (W0 14.5, water_base0 8.5, levy_base 200, resid_rev_base 4800, elec_price 16.3, size_pegasus 450; sources S25-S31). rev_per_MW unchanged (EIG-derived, not millage-based).
- Full chain rerun: validate/compare_counties/sensitivity/gate all PASS; E0-E10 rerun; make_figures fixed for new sizes (2,850/3,550 MW) and rerun; GUI snapshots regenerated; report rebuilt (12 body pages, 23 refs); slides rebuilt; zip repackaged. decisions D22; factcheck/manual/ai_use_log/progress updated.
- Notable shifts: evap+drought Sail cum. nb +660 -> -253 $/hh; evap+drought break-even 1,188 -> 548 MW (lower W0 makes drought costlier); evap break-even 1,458 -> 1,472 MW.


### 2026-11-23 (Devin, Steps 7-10)
- Real NetLogo GUI snapshots via Controlling API (analysis/snapshot/Snap.java, snapshots.py); diagram layout fixed (D19, D20); experiments rerun on final model file (identical).
- make_figures.py (8 figures), demo_script.md, report (build_report.py, D21; 11 body pages, factcheck.md), slides (build_slides.py, 8 slides), package.py, final_checklist.md, manual.md final status.

### 2026-11-23 (Devin, Steps 5-6)
- Step 5 done: validate.py run and fixed (D15, D17); 10/10 extreme tests, dt change 0.40%; compare_counties.py (5.4); sensitivity.py with OAT, LHS and NetLogo spot checks (5.5, D16); gate.py PASS, model archived as model/archive/DataCenterSD_validated.nlogox.
- Step 6 done: analysis/run_experiments.py ran E0-E10 in NetLogo (all row/NaN checks pass); analysis/findings.py wrote experiments/findings.md, summary_runs.csv, thresholds.csv (D18).
- Key results: Sail cumulative net benefit +2,763 $/hh (positive for good from year 15); no size threshold under base policy; thresholds with evaporative cooling (1,458 MW), ratepayer-paid grid (3,687 MW), worst policy mix (530 MW); judgement break-evens ql_cost 2,024, k_prox 0.035, O0 0.55. Feedback delays 90% energization by up to 3.1 yr, never stalls.

### 2026-11-23 (stop)
- Carter stopped the run mid-Step 5 to hand off. State recorded above. `analysis/validate.py` written, not yet run.

### 2026-11-23 (Step 4)
- Wrote model/build_nlogox.py, analysis/nl.py (Python BehaviorSpace runner), analysis/compare_models.py. NetLogo matches Python reference to 5e-12 (all stocks, 8 scenarios, full time series). Archived model/archive/DataCenterSD_linked_2026-11-23.nlogox.

### 2026-11-23 (Steps 1-3)
- Research done: Sail facts (S1-S7), EIG fiscal analysis derived revenue per MW 0.1115 $M/MW/yr, water 300k gal/day closed-loop vs 9 MGD/936 MW evaporative design, Coweta census data, PSC rule, comparison counties (Douglas, Newton, limited).
- Wrote data/sources.md, parameters.csv, comparison_counties.csv, units_check.md, notes/model_spec.md, analysis/{derive_eig,reference_model,test_reference,make_diagrams}.py, figures/{causal_loop,stock_flow}.png.
- Decisions D5-D11 logged (7th stock, combined county+schools, net benefit vs baseline, Pegasus 400 MW assumption, feedback switch, build-out calibration, opposition weights).
- manual.md gained 7 data-gap items.

### 2026-11-23 (execution start)
- Step 0 done: folders created, Python 3.14 with pandas/numpy/matplotlib/scipy OK, Java 17 OK, NetLogo 7.0.4 installed at C:\dev\nl704, headless BehaviorSpace verified (see decisions D3, D4).

### 2026-11-23
- Read `project.md` and the project proposal.
- Wrote `plan.md` (steps 0-10, no dates, runnable unattended) and `manual.md` (human-only work).
- Wrote `CLAUDE.md`, `progress.md` and `decisions.md`.
- No model code, data or experiments yet.

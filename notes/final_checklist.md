# notes/final_checklist.md: self-check against project.md (plan Step 10.2)

## Files and naming
- [x] `submission/FinalProject_2026_CTierney.pdf` (report), `.pptx` (slides), `.zip` (code). Names follow "FinalProject_2026_XXX" with XXX = CTierney.
- [x] Not DEVSJAVA, so no package hierarchy needed.
- [x] Zip tested from a clean copy: unzipped to C:/dev/scratch/ziptest, `test_reference.py` passes, `run_experiments.py E1` reproduces E1 byte-for-byte, `make_figures.py` regenerates all figures.

## Report (40%)
- [x] 10-12 pages excluding cover and references: 11 body pages (checked from the PDF).
- [x] Times New Roman 12, single spaced, single column (tables and captions 10 pt; pseudo code in Courier New 9 pt).
- [x] Outline: cover (p. 1); problem statement (1); system description (2); M&S goals (3); simulation model with structure diagrams (Figs 1-2), operation (4.2), pseudo code (Listing 1), snapshots (Fig 3), parameter table (Table 1); experimental design mapped to goals (Table 2); results and analysis with data and figures (Section 6, Figs 4-9, Tables 3-4); conclusions with lessons and limitations (7); future work (8); references (separate page, 16 entries).
- [x] AI use fully disclosed (Section 9; ai_use_log.md).
- [x] Numerical analysis present (every result read from the CSVs; notes/factcheck.md).

## Presentation (60%)
- [x] Slides follow the report outline: problem/context, system and goals, model structure, experiment design and validation, three result slides with numbers, conclusions/future work/AI disclosure (8 slides, speaker notes on each, about 6 minutes).
- [x] Live demo with at least two configurations showing interesting behavior: `notes/demo_script.md` (1: Sail base case, cost dip then net benefit, opposition hump and relief; 2: 3,550 MW evaporative + drought, water stress above 1 and negative net benefit, with a live switch to closed-loop that flips the sign; optional 3: feedback on/off). Both configurations reproduced in the GUI (figures/snapshot_1.png, snapshot_2.png).
- [x] Numerical results shown in slides (slides 4-7).
- [x] System at least 90% finished: complete.

## Model quality ("correct, clean, fast")
- [x] Correct: NetLogo matches an independent Python implementation to 5e-12 (8 scenarios); 10/10 extreme tests; dt converged (0.40%).
- [x] Robust: stocks bounded and non-negative in all extreme tests; opposition stays in [0, 1).
- [x] Fast: a 20-year run finishes in seconds.
- [x] Complexity per proposal: 4 sectors, 6 core stocks (+1 supporting, +1 accounting, D5, D12), 3 auxiliaries, 1 reinforcing and 3 balancing loops.
- [x] Experiment design and results are as complete as the model: E0-E10, thresholds, sensitivity and LHS.

## Remaining for Carter (see manual.md)
- [ ] Confirm the due date and presentation date, review everything, upload, rehearse, present.

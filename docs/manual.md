# manual.md: work only Carter can do

Claude does everything else in `plan.md`. Items marked *(only if needed)* appear only if a fallback in the plan was triggered. Claude will update this file at the end of `plan.md` (Step 10.3).

## Before you walk away (about 2 minutes)

- [ ] Confirm the **report/slides/code due date** in iCollege. `project.md` says "12/9/2025", which is probably a typo for 2026.
- [ ] Confirm the **date of your in-class presentation** with Dr. Hu or the syllabus, so you know how long you have.

## After Claude finishes

- [ ] **Review the deliverables** in `submission/` (report PDF, slides, code zip). Read the report and slides at least once. It is your name on them, and you must be able to explain every number and choice in class. Fix or tell Claude to fix anything wrong.
- [ ] **Check the AI-use disclosure** in the report is accurate and acceptable to you. The assignment requires full disclosure.
- [ ] **Upload to iCollege**: the report (download the Google Doc as PDF: https://docs.google.com/document/d/1MtLJHM5B1fzJI1TWlMRPhIcZooyOy1i3nlWHyTgTltM/edit), `submission/FinalProject_2026_CTierney.pptx`, and the code `.zip`, by the deadline. Open each after upload to confirm it works.
- [ ] **Rehearse the live demo** with `notes/demo_script.md` on your own laptop with NetLogo installed. It should take about 6 minutes (14-minute slot in total: ~6 slides, ~6 demo, ~2 Q&A). Practice talking over the slides in about 6 minutes too.
- [ ] **Bring/prepare** for class: laptop with the model and NetLogo installed, a backup copy of the slides, and the demo recording if one exists.
- [ ] **Give the presentation** and answer Q&A.

## Final status (2026-11-23, plan Step 10.3)

- Every step in `plan.md` (0-10) is done. Deliverables: the report is a Google Doc (12 body pages, sector-first framing); `submission/` holds the `.pptx` (18 slides with presenter notes, also in Google Slides) and `.zip` (model, data, experiments, scripts, README; tested from a clean unzip).
- Fallbacks used: none of the plan's fallbacks were needed. NetLogo installed, the GUI snapshots are real NetLogo screenshots (taken through NetLogo's Controlling API), and the report and slides were built automatically. Judgement calls are logged in `decisions.md` D14-D21.
- Things to know before you present:
  - The headline result is conditional. Sail is a modest net benefit (+$2,763 per household over 20 years) only at the assumed quality-of-life, housing and opposition values. It breaks even at ql_cost about 2,024, k_prox about 0.035 or O0 about 0.55, and it is positive in only about half of the Latin hypercube samples. Be ready to say this in Q&A. It is in the report and on slide 7.
  - The first time you open NetLogo 7 it may ask about sending anonymous usage data. Either answer is fine (the automated snapshot runs answered No).
  - The report was written by AI from the model outputs. Read it closely and change any wording you would not say yourself. Edit the report directly in the Google Doc; the body must stay at 10-12 pages. `report/build_report.py` builds the older version and is no longer used.
  - Optional: in the NetLogo GUI, try Tools > BehaviorSpace > Import with one `experiments/E*.xml` file. These files run headless, but GUI import was not tested.

## Only if needed

- [x] *(only if the NetLogo install failed)* Not needed: NetLogo 7.0.4 installed and used.
- [x] *(only if snapshot export failed)* Not needed: `figures/snapshot_1.png` and `snapshot_2.png` are real NetLogo interface exports.
- [ ] *(only if sources were marked "not found")* If you know of local data (e.g., from county staff, a commissioner meeting, or a news article) for any parameter labeled ASSUMPTION in `data/parameters.csv`, send it to Claude to update the model.
- [x] *(only if a source required login or was blocked)* Not needed: no source in `data/sources.md` is marked "needs manual download".

## Data gaps Carter may be able to fill

Updated 2026-11-27 after Carter's research round (decisions D22, sources S25-S31). Resolved items are noted; the rest still block nothing.

- [x] **CCWSA average daily demand** found from board agendas: system demand 8.26-8.61 MGD, plant ~10 MGD plus purchases (now `water_base0` = 8.5, `W0` = 14.5 ASSUMPTION). Still open: **peak-day demand and firm purchase-contract limits** — ask the authority.
- [x] **Georgia Power residential data** found: 16.29 c/kWh, 11,878 kWh, 2.48M customers in 2025 (`resid_rev_base` = 4800, `elec_price` = 16.3). Still open: cost per MW of new capacity for Coweta-area service.
- [~] **Property tax digest**: FLOST rollback back-out gives ~$10.9B net M&O digest (`levy_base` = 200 estimate, upper bound). The exact "Current Tax Digest and 5 Year History of Levy" notice is on the school system's Budget/Financial/SPLOST page — worth confirming if time permits.
- [~] **Pegasus MW**: press reports ~450 MW but the Coweta DRI has no figure; Bridgeport 1,500 MW is tracker-sourced. If you can pull the DCA DRI records, update `size_pegasus`/`size_bridgeport` sources from S27/S30 to verified.
- [ ] **Abatement or PILOT terms actually granted to Sail** (Development Authority records or open records request; a developer study models ~$488M over 18 years, S31). Keeps `abate0`/`T_abate` as assumptions.
- [ ] **Any representative local poll of opposition** — the verified petition count (11,065 = 10.1% of electors) is a floor, not sentiment. `O0` stays an assumption.
- [x] **Referendum status confirmed**: special election ordered for January 12, 2027 (S29) — after the project due date, so it is context, not a model input.


# notes/factcheck.md: report fact-check (plan Step 8.3)

Report: `report/FinalProject_2026_CTierney.pdf`, built by `report/build_report.py` on 2026-11-23.

> **2026-11-27 rebuild:** `data/parameters.csv` was updated (W0 21→14.5, water_base0 11→8.5, levy_base 171→200, resid_rev_base 4500→4800, elec_price 15.5→16.3, size_pegasus 400→450; new sources S25–S31; ASSUMPTION count now 38) and the full chain was rerun: validation (all PASS, gate PASS), E0–E10, figures, snapshots, report (12 body pages), slides and zip. The checks below describe the rebuilt report; see decisions D22.

## How numbers were checked

- [x] **Every simulation result** in Sections 6-7 (and in the snapshot captions) is computed by `build_report.py` at build time from `experiments/summary_runs.csv`, `thresholds.csv`, `sensitivity_results.csv`, `sensitivity_lhs.csv`, `validation_counties.csv`, `validation_timestep_change.csv` and `validation_extreme.csv`. No result is typed by hand, so the report cannot drift from the CSVs. Exceptions typed by hand were checked by eye against the CSVs: "about $3 billion net fiscal" and "about $26,000 per household" (config 2: 3,023 $M and -26,048 $/hh in E5), "up to about three years" and "about 12%" (E9: 3.12 yr, 12.4%), "18% to 31% unbuilt" (findings.md), "opposition rises to 0.77" (E5 peak 0.7675), "stalls signing at 22 MW" (validation_extreme.csv), "0.54 residents per MW" (0.5406 from parameters), "at least 98% of target" (E9 minimum 99%).
- [x] **Parameter values** in Section 4 and Table 1 match `data/parameters.csv` (size_sail 900, rev_per_MW 0.1115, abate0 0.907, T_abate 16.1, wi_closed 0.00033, wi_evap 0.00962, W0 14.5, water_cap 27, P0 160,240, g_pop 0.0127, D_grid 2, tau_energize 1, share_dc_pays 0.05, share_ratepayer_pays 0.60, O0 0.40, ql_cost 1,500, k_prox 0.02, cost_per_MW 1.2, carry_charge 0.10, drought 30% for 2 years from year 8, ws_trigger 0.85, ws_target 0.80, D_water 5, relief_share 0.2, tau_O 2, house_cost_base 16,000). The constant count (62) and the ASSUMPTION count (38) are computed from the CSV.
- [x] **Model counts:** 8 stocks, 8 flows and 38 converters (from `model/build_nlogox.py`); 55 swept parameters (sensitivity_results.csv).
- [x] **Verification claims:** 5e-12 worst difference over 8 scenarios (compare_models.py, rerun after the layout change, PASS); 6 reference tests pass (test_reference.py).

## Factual claims about Coweta County and Project Sail

| Claim in report | Source (data/sources.md) | Status |
|---|---|---|
| Population 160,240 (2025), 158,233 (2024) | S15 Census QuickFacts | verified |
| 27 MGD withdrawal permit; ~10 MGD plant plus purchases (supply ~14.5 MGD ASSUMPTION); 21.3 MGD intake is a 2050 plan | S13, S25 | verified (EPD notice, WaterWorld) + secondary (CCWSA agendas) |
| PSC January 2025 rule for customers over 100 MW | S18 | secondary (PSC advisory URL) |
| Sail: Prologis, 9 buildings, about 830 acres near Sargent, 910 MW in March 2026 fact sheet, closed-loop, about 300,000 gal/day | S1-S3 | verified |
| Approved 3-2 in April 2026; Prologis projection about $100M/yr | S5 | verified (AJC) |
| EIG analysis: nine buildings over nine years, 10-year phased abatement, county + school revenue averaging about $86M/yr (28.6 + 57.7) | S7 | verified |
| January 2025 plan: 936 MW, about 9 MGD at peak | S4 | verified |
| Superior Court appeal filed May 2026 | S6 | secondary; worded as "residents filed" |
| Referendum petition 11,065 verified (10.1% of electors); special election ordered for 2027-01-12 | S8, S28, S29 | secondary |
| Bridgeport about 1,500 MW (revised plan) | S11 | secondary (tracker) |
| Pegasus about 450 MW per developer figure in the press; DRI has no MW | S12, S27 | secondary; stated as press-reported |
| Peach 700 MW; rezoning reverted October 2026 | S10, proposal | 700 MW secondary (tracker); reversion from the approved proposal |
| Douglas about 5% of general fund (3%, 4%, 8%) | S23 | secondary; report says "reportedly" and notes the source labels it unverified |
| Newton: Meta about 10% of county daily water | S24 | secondary; attributed to the water authority director |
| LBNL 2024 report (reference 14) used for water intensity cross-check | S21 | verified |

## Format checks

- [x] Body pages (excluding cover and references): 11 (checked programmatically from the PDF; target 10-12).
- [x] Fonts embedded in the PDF: Times New Roman (regular, bold, italic) for all text; Courier New for the pseudo-code listing; Symbol and Arial only for the Word bullet glyphs. Body 12 pt single spaced, single column; tables and captions 10 pt.
- [x] No "TBD", "XX", placeholders, NaN values or em/en dashes in the PDF text.
- [x] All figures rendered and legible at 90 dpi page previews; figure numbering 1-9 sequential; tables 1-4.
- [x] References: 16 entries, each with a URL or a full bibliographic citation; no invented sources (NetLogo and Sterman are standard citations; the LBNL report is S21).

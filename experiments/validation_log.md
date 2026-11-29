# experiments/validation_log.md

Validation record (plan Step 5). Sections are written by analysis/validate.py (5.2, 5.3), analysis/compare_counties.py (5.4), analysis/sensitivity.py (5.5) and analysis/gate.py (5.6).

## 5.2 Extreme-condition tests

All runs in NetLogo 7.0.4 headless. Zero-build tolerance is 1e-6 (floating-point noise from the closed-form p-base path is about 1e-11, see D15).

| Test | Expectation | Result | Detail |
|---|---|---|---|
| zero build-out (size-mw = 0) | no energized load, no fiscal impact, no net benefit, opposition stays at O0 | PASS | E=0 F=5.39e-11 nb=3.53e-09 O=0.4000 |
| 10x build-out (9000 MW) | stocks finite and non-negative, E <= G <= C <= size, opposition in [0,1) | PASS | E=8958 G=8979 C=9000 O=0.056 |
| near-zero water capacity (w0 = 0.5 MGD) | stress very high but finite, supply expands toward the permit cap, no NaN | PASS | stress=0.86 W=13.04 O=0.423 |
| abatement 0% | net revenue equals gross rev_per_MW * E at every step | PASS | max /rev-net - gross/ = 1.42e-14 |
| abatement 100% (never fades) | net data center revenue is ~0 for all 20 years | PASS | max rev-net = 2.01e-06 $M/yr |
| opposition driven to 0 | O stays at or near 0 and permitting speeds up to at most m_max | PASS | O_end=0.000 m_max_seen=1.250 |
| opposition driven to 1 | O stays below 1, permitting factor reaches 0 and build-out stalls (contracted << 900 MW) | PASS | O_max=0.9999 m_min=0.000 C_end=22 |
| shortest delays (one time step) | stable (no negative or oscillating stocks), E tracks C within a few steps | PASS | E_end=900.0, E monotone |
| very long delays (1000 years) | almost nothing energized, revenue ~0 | PASS | E_end=0.132 rev=0.0147 |
| zero population growth and zero jobs | population stays at P0 (housing excess only from proximity premium) | PASS | P_end=160240.00 P0=160240 |

## 5.3 Time-step test

Year-20 outputs at dt = 0.5, 0.25, 0.125, 0.0625 for three scenarios (base, 3,500 MW fast, stress case), NetLogo headless. Criterion: change from dt = 0.125 to dt = 0.0625 under 2% for every output.

| dt | scenario | energized-mw | net-fiscal | population | opposition | water-capacity | cumulative-nb | water-stress |
|---|---|---|---|---|---|---|---|---|
| 0.5 | base | 899.9 | 800.5 | 2.063e+05 | 0.3614 | 14.5 | 2597 | 0.7751 |
| 0.5 | big_fast | 3500 | 3223 | 2.057e+05 | 0.2322 | 14.5 | 9687 | 0.8323 |
| 0.5 | stress | 3495 | 2925 | 2.06e+05 | 0.7171 | 26.57 | -2.88e+04 | 1.677 |
| 0.25 | base | 899.7 | 808 | 2.064e+05 | 0.3618 | 14.5 | 2635 | 0.7754 |
| 0.25 | big_fast | 3499 | 3245 | 2.058e+05 | 0.2345 | 14.5 | 9697 | 0.8325 |
| 0.25 | stress | 3492 | 2937 | 2.061e+05 | 0.7178 | 26.54 | -2.816e+04 | 1.678 |
| 0.125 | base | 899.7 | 811.7 | 2.064e+05 | 0.3621 | 14.5 | 2655 | 0.7755 |
| 0.125 | big_fast | 3499 | 3256 | 2.058e+05 | 0.2358 | 14.5 | 9716 | 0.8327 |
| 0.125 | stress | 3491 | 2944 | 2.062e+05 | 0.7181 | 26.53 | -2.788e+04 | 1.678 |
| 0.0625 | base | 899.6 | 813.6 | 2.064e+05 | 0.3622 | 14.5 | 2665 | 0.7756 |
| 0.0625 | big_fast | 3499 | 3262 | 2.059e+05 | 0.2364 | 14.5 | 9727 | 0.8327 |
| 0.0625 | stress | 3490 | 2948 | 2.062e+05 | 0.7183 | 26.52 | -2.775e+04 | 1.678 |

Largest relative change between dt = 0.125 and dt = 0.0625: 0.473% -> PASS

| scenario | output | change 0.125 vs 0.0625 | change 0.25 vs 0.125 |
|---|---|---|---|
| base | energized-mw | 0.005% | 0.009% |
| base | net-fiscal | 0.230% | 0.460% |
| base | population | 0.010% | 0.019% |
| base | opposition | 0.035% | 0.066% |
| base | water-capacity | 0.000% | 0.000% |
| base | cumulative-nb | 0.378% | 0.752% |
| base | water-stress | 0.009% | 0.018% |
| big_fast | energized-mw | 0.003% | 0.006% |
| big_fast | net-fiscal | 0.174% | 0.346% |
| big_fast | population | 0.009% | 0.018% |
| big_fast | opposition | 0.276% | 0.528% |
| big_fast | water-capacity | 0.000% | 0.000% |
| big_fast | cumulative-nb | 0.115% | 0.194% |
| big_fast | water-stress | 0.008% | 0.016% |
| stress | energized-mw | 0.023% | 0.044% |
| stress | net-fiscal | 0.127% | 0.243% |
| stress | population | 0.009% | 0.019% |
| stress | opposition | 0.023% | 0.047% |
| stress | water-capacity | 0.024% | 0.048% |
| stress | cumulative-nb | 0.473% | 1.001% |
| stress | water-stress | 0.009% | 0.020% |

## 5.4 Comparison with metro Atlanta counties

Model-implied Sail ratios (base case unless noted, Python reference model) against observed values for counties that already host data centers. These checks are thin: only Douglas (revenue share) and Newton (water share) publish comparable numbers, both from secondary news sources, and no county publishes rate or housing effects attributable to data centers.

| Metric | Model | Observed | Verdict | Note |
|---|---|---|---|---|
| county share of DC revenue / county budget, year 10 | 4.8% | Douglas 3-8% (avg 5%, S23) | inside | county government share (0.331) of net DC revenue 61.5 $M/yr over $428M budget |
| county share of DC revenue / county budget, year 20 | 7.8% | Douglas 3-8% (avg 5%, S23) | inside | county government share (0.331) of net DC revenue 100.3 $M/yr over $428M budget |
| net DC revenue / county + school budgets, year 20 | 13.3% | no comparable county figure | n/a | 100.3 $M/yr over $753M; Sail calibration target is about $100M/yr (S5, S7) |
| DC share of county water demand, year 20 (closed-loop) | 2.6% | Newton (Meta) about 10% (S24) | below | 0.30 MGD of 11.2 MGD |
| DC share of county water demand, year 20 (evaporative) | 44.1% | Newton (Meta) about 10% (S24) | above | 8.65 MGD of 19.6 MGD |
| water per energized MW (MGD/MW) | closed 0.00033 / evap 0.00962 | LBNL fleet average 0.00228 (S21, at full load) | bracketed | 0.36 L/kWh x 24,000 kWh/day per MW; Sail closed-loop is a low-water design, the 2025 plan was evaporative |
| residential bill change, year 20 (DC pays (base)) | 2 $/hh/yr | no county-level data; GA Power June 2026 change about -$50/yr (S19) | n/a | rate index 1.0011; scale check only |
| residential bill change, year 20 (ratepayers pay) | 24 $/hh/yr | no county-level data; GA Power June 2026 change about -$50/yr (S19) | n/a | rate index 1.0135; scale check only |
| housing cost index excess vs no-DC baseline, year 20 | 1.7% | no local study found (sources.md) | n/a | driven by ASSUMPTION k_prox and hou_elast; covered by sensitivity |

Reading: the revenue share at full build-out sits inside the Douglas range, so `rev_per_MW` (from the EIG analysis) is plausible. The closed-loop water share is well below Newton's Meta and the evaporative design well above it, which brackets the observation as expected for a low-water and a high-water design. Water per MW brackets the LBNL fleet average. Rate and housing effects cannot be checked against data, so they rest on ASSUMPTION parameters that are tested in 5.5. No parameters were adjusted.

## 5.5 Sensitivity analysis

One-at-a-time sweeps of all 55 parameters with a low/high range (Python reference model, decision D14), Sail base case. Base case: cumulative net benefit 2655 $/household, peak water stress 0.776, final opposition 0.362, year-20 net fiscal impact 812 $M. Ranked by the swing in cumulative net benefit. Full table: `experiments/sensitivity_results.csv`; chart: `figures/tornado.png`.

| Rank | Parameter | Type | Low / high | cum. NB at low | cum. NB at high | swing | sign flips? | final O low / high |
|---|---|---|---|---|---|---|---|---|
| 1 | k_prox | ASSUMPTION | 0 / 0.1 | 6238 | -11458 | 17697 | yes | 0.350 / 0.404 |
| 2 | ql_cost | ASSUMPTION | 0 / 3000 | 10668 | -5358 | 16026 | yes | 0.362 / 0.362 |
| 3 | rev_per_MW | sourced | 0.08 / 0.14 | -2098 | 6962 | 9059 | yes | 0.379 / 0.346 |
| 4 | O0 | ASSUMPTION | 0.2 / 0.6 | 6296 | -1036 | 7331 | yes | 0.131 / 0.583 |
| 5 | abate0 | sourced | 0 / 1 | 7963 | 2112 | 5851 | no | 0.361 / 0.362 |
| 6 | T_abate | sourced | 10 / 20 | 6046 | 248 | 5798 | no | 0.361 / 0.367 |
| 7 | svc_cost_per_MW | ASSUMPTION | 0.00085 / 0.02 | 3448 | -211 | 3658 | yes | 0.362 / 0.362 |
| 8 | g_pop | sourced | 0.005 / 0.025 | 3767 | 769 | 2997 | no | 0.364 / 0.415 |
| 9 | a_r | ASSUMPTION | 1 / 6 | 2441 | 5227 | 2786 | no | 0.382 / 0.109 |
| 10 | house_cost_base | ASSUMPTION | 10000 / 20000 | 4316 | 1547 | 2769 | no | 0.362 / 0.362 |
| 11 | s_hm | ASSUMPTION | 0 / 3 | 1747 | 4032 | 2285 | no | 0.366 / 0.357 |
| 12 | hh_size | ASSUMPTION | 2.6 / 3 | 1657 | 3650 | 1993 | no | 0.362 / 0.362 |
| 13 | newhh_per_job | sourced | 0.15 / 0.6 | 3198 | 1289 | 1909 | no | 0.361 / 0.365 |
| 14 | relief_share | ASSUMPTION | 0 / 0.5 | 2043 | 3770 | 1727 | no | 0.417 / 0.257 |
| 15 | jobs_per_MW | sourced | 0.15 / 0.5 | 3198 | 1712 | 1486 | no | 0.361 / 0.364 |

Parameters whose low or high value alone flips the sign of cumulative net benefit: k_prox, ql_cost, rev_per_MW, O0, svc_cost_per_MW.

Latin hypercube (400 samples, seed 42) over the top 8 ASSUMPTION parameters jointly (k_prox, ql_cost, O0, svc_cost_per_MW, a_r, house_cost_base, s_hm, hh_size; sourced values and policy levers held at base): cumulative net benefit is positive in 44% of samples (median -1413, 5th-95th percentile -14049 to 9734 $/household). Peak water stress stays below 0.778 in every sample.

Honest reading: the sign of net benefit for Sail is not robust. It is driven mostly by judgement parameters (ASSUMPTION) that no public data pins down, so the report presents net benefit as conditional on these values, not as a forecast.

NetLogo spot checks (top 3 parameters at their high value, NetLogo 7.0.4 headless vs reference):

| Setting | NetLogo cum. NB | Reference cum. NB | worst rel. diff (cum NB, O, F) |
|---|---|---|---|
| k_prox = 0.1 | -11458.446 | -11458.446 | 7.9e-16 |
| ql_cost = 3000 | -5358.268 | -5358.268 | 3.4e-16 |
| rev_per_MW = 0.14 | 6961.594 | 6961.594 | 1.6e-16 |

Spot checks PASS (criterion 1e-6).

## 5.6 Validation gate

| Check | Result | Evidence |
|---|---|---|
| 5.1 units | PASS | data/units_check.md |
| 5.2 extreme conditions | PASS | 10/10 tests pass |
| 5.3 time step | PASS | worst change 0.47% (< 2%) |
| 5.4 county comparison | PASS | table written; thin data documented (exception: rate and housing effects have no observed comparator) |
| 5.5 sensitivity | PASS | OAT table, tornado and LHS written; NetLogo spot checks agree to 8e-16 |

Documented exceptions: (1) 5.4 cannot test rate or housing effects because no comparison county publishes them; (2) 5.5 shows that the sign of Sail's net benefit depends on ASSUMPTION parameters (k_prox, ql_cost, O0, svc_cost_per_MW), which is a finding to report, not a model defect.

Gate: PASS, model archived as model/archive/DataCenterSD_validated.nlogox.


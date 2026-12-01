# Design Decisions

These are the judgment calls I made while building the model: what I chose, why, and what else I considered. They're grouped by topic. The code comments and validation log refer to them by number.

| Topic | Decisions |
|---|---|
| [Model structure](#model-structure) | D1-D7 |
| [Calibration and data](#calibration-and-data) | D8-D11 |
| [Validation and analysis](#validation-and-analysis) | D12-D16 |
| [Tooling](#tooling) | D17-D19 |

---

## Model structure

### D1: Generate the NetLogo model from a script
- **Decision:** `model/build_nlogox.py` writes `model/DataCenterSD.nlogox` directly in NetLogo's System Dynamics Modeler XML format (stocks, reservoirs, rates, converters and bindings), so the file opens in the SD Modeler with the full stock-and-flow diagram.
- **Why:** the format is plain XML (I confirmed this from the Wolf Sheep SD sample model). Generating it keeps the NetLogo model, the equations and the Python reference model in sync, and lets me rebuild the model at any time step.
- **Alternative:** drawing the diagram by hand in the GUI. That's slow and easy to let drift from the equations.
- **Impact:** the script also sets the diagram layout.

### D2: Seven stocks instead of six
- **Decision:** I added contracted load C (MW) to the six stocks in my proposal. C is signed at a rate that opposition can slow; grid capacity G follows C after a delay (`D_grid`), and energized capacity E follows G (`tau_energize`).
- **Why:** the grid loop says capacity follows contracted load after a delay and data centers can't energize beyond grid capacity. A delay needs its own state, and the opposition-to-permitting link needs something to act on (the signing rate). The chain C -> G -> E guarantees E <= G.
- **Alternative:** making contracted load a time-driven auxiliary. Then opposition couldn't slow total signing.
- **Impact:** the report describes six core stocks plus one supporting stock.

### D3: County finances include both county government and schools
- **Decision:** cumulative net fiscal impact F covers the county government and the school system. Revenue per MW comes from the EIG fiscal analysis (county 33%, schools 67%). Tax abatement is a share of gross revenue that fades linearly (`abate0` = 0.907 fading to 0 over `T_abate` = 16.1 years), fitted to EIG's incentive schedule.
- **Why:** most of the tax base goes to schools, and EIG reports both. The fitted fade reproduces EIG's 26.9% incentive share (the fit gives 27.0%) without tracking each building's age.
- **Alternatives:** county government only, or a separate abatement clock per building.
- **Impact:** `rev_per_MW`, `abate0` and `T_abate` (see `analysis/derive_eig.py`). The 100% abatement test uses `abate0` = 1 with a very long `T_abate`.

### D4: Net benefit is measured against a no-data-center baseline
- **Decision:** the model reports raw indices, and net benefit (dollars per household per year) is the scenario minus the no-data-center baseline at the same point in time, so normal growth in housing and water demand cancels out.
- **Why:** it keeps a single definition of net benefit and avoids building counterfactual formulas into the model.
- **Alternative:** computing the baseline inside NetLogo with extra stocks.
- **Impact:** every experiment set includes the E0 baseline.

### D5: The opposition switch cuts the opposition-to-permitting link
- **Decision:** setting `links-on?` to false fixes the permitting factor at 1. Opposition is still computed and reported, but it can't slow signing.
- **Why:** opposition only affects the rest of the system through permitting, so cutting that one link removes the whole feedback (both the balancing and reinforcing loops that run through opposition).
- **Alternative:** also freezing opposition at its starting value. Every other variable behaves identically either way.
- **Impact:** experiment E9 (feedback on vs off).

### D6: Cumulative net benefit is an accounting stock
- **Decision:** cumulative net benefit is an eighth stock (`cumulative-nb`) fed by a two-way flow equal to the yearly net benefit, in both the NetLogo and Python models.
- **Why:** BehaviorSpace end-of-run metrics can't integrate a converter, and using a stock keeps the two models identical.
- **Alternative:** integrating it afterwards from every-step CSVs. That works, but only if every run saves every step.
- **Impact:** the report counts six core stocks, one supporting stock and one accounting stock.

### D7: One generated model instead of four sector models
- **Decision:** instead of building four sector models with stubbed inputs, I generate the full model and check it against the Python reference model in 8 scenarios (every stock and the full time series) with `analysis/compare_models.py`. Sector behavior is tested through scenarios such as zero build-out and no opposition, and in the validation step.
- **Why:** an exact match against an independently written reference model says more than testing sectors in isolation.
- **Alternative:** separate per-sector NetLogo files with stubs.
- **Impact:** the worst relative difference between the two models is 5e-12.

---

## Calibration and data

### D8: Campus sizes for the larger scenarios
- **Decision:** Bridgeport = 1,500 MW and Peach = 700 MW (both from project trackers). Pegasus started as an `ASSUMPTION` of 400 MW and was later updated to 450 MW (see D11).
- **Why:** Coweta's Pegasus size isn't published, and the trackers mix it up with a different 400 MW project in LaGrange.
- **Alternative:** leaving Pegasus out.
- **Impact:** included in the sensitivity analysis.

### D9: Build-out timing calibrated to the EIG schedule
- **Decision:** `t_sign` = 5 years, `D_grid` = 2 years, `tau_energize` = 1 year. In the base case, 90% of Sail's 900 MW is energized by about year 9.
- **Why:** EIG says the last of nine buildings comes online in year 9. My first guess for the grid delay (4 years) left only 78% energized at year 10 because of the long tail of the delay chain.
- **Alternative:** `D_grid` = 4 with `t_sign` = 3, which reaches 90% only at year 12.
- **Impact:** the `D_grid` range for sensitivity is 1-6 years. Grid delay is still the binding constraint in fast build-outs.

### D10: Opposition weights tuned so the feedback is visible
- **Decision:** `a_c` = 1.0, `a_r` = 1.5, `relief_share` = 0.2, `s_perm` = 1.2. All are `ASSUMPTION` values inside their sensitivity ranges.
- **Why:** with my first guesses (`a_c` 0.5, `a_r` 3.0, `relief_share` 0.25, `s_perm` 1.0), the tax-relief loop pushed opposition to zero in the larger scenarios, and turning feedback off changed almost nothing. With the tuned weights, opposition peaks at 0.51 for Sail and permitting slows enough to delay build-out noticeably.
- **Alternative:** keeping the first guesses and reporting that feedback barely matters.
- **Impact:** these weights are in the sensitivity analysis, and the report calls them judgment parameters, not data.

### D11: Water and fiscal parameters updated from my research
- **Decision:** I replaced several `ASSUMPTION` values with sourced ones:
  - `W0` 21 -> 14.5 MGD: about 10 MGD from the B.T. Brown plant plus about 4.45 MGD of purchases in CCWSA board agendas. The 21.3 MGD Chattahoochee intake is planned 2050 raw-water capacity, not current supply.
  - `water_base0` 11 -> 8.5 MGD (CCWSA daily demand 8.26-8.61 MGD, S25).
  - `levy_base` 171 -> 200 $M (19.011 mills county + school M&O on a roughly $10.9B net digest).
  - `resid_rev_base` 4,500 -> 4,800 $M and `elec_price` 15.5 -> 16.3 cents/kWh (Georgia Power Facts & Figures 2025, S26).
  - `size_pegasus` 400 -> 450 MW (press reports, S27).
  - `size_bridgeport` kept at 1,500 MW, with a note that it comes from trackers (S30).
  - `O0` kept at 0.40, with the petition and referendum facts added (S28, S29).
- **Why:** I wanted sourced values instead of assumptions before the final rebuild.
- **Alternatives considered:**
  - Keeping `W0` at 21 MGD. I rejected it because that's future intake capacity and would understate water stress.
  - Using the full ~24-mill levy. I rejected it because relief comes out of the M&O budget.
- **Impact:** results shifted a little. Sail's cumulative net benefit went from $2,763 to $2,655 per household, and evaporative + drought went from +$660 to -$253, so that demo scenario now flips sign more clearly. I reran everything afterwards: validation, E0-E10, figures and snapshots.

---

## Validation and analysis

### D12: Large sweeps use the Python reference model
- **Decision:** one-at-a-time sensitivity sweeps (about 130 runs), the Latin hypercube and the threshold searches run on `analysis/reference_model.py`, with at least 3 settings re-run in NetLogo as spot checks. The main experiments E0-E10 run in NetLogo.
- **Why:** the two models agree to 5e-12, and NetLogo's JVM start-up per run makes big sweeps slow.
- **Alternative:** running everything in NetLogo.
- **Impact:** the NetLogo spot checks agree to 4e-15 (`validation_log.md`, section 5.5).

### D13: The zero build-out test uses a 1e-6 tolerance
- **Decision:** the zero-build extreme test accepts net fiscal impact and cumulative net benefit below 1e-6 instead of exactly 0.
- **Why:** NetLogo computes the baseline population in closed form while the population stock is integrated step by step. That leaves about 1e-11 people of floating-point noise, which is not a model error.
- **Alternative:** tracking the baseline as its own stock just to remove rounding noise.
- **Impact:** `analysis/validate.py` test 1. All 10 extreme tests pass.

### D14: Sensitivity scope
- **Decision:** `d_open0` isn't swept on its own because it's derived from `O0` (`O0 / (1 - O0)`) and moves with it. The Latin hypercube (400 samples, seed 42) covers the top 8 `ASSUMPTION` parameters by one-at-a-time swing. Sourced values and policy levers stay at their base values.
- **Why:** sweeping `d_open0` separately would double-count `O0`, and mixing policy levers into an uncertainty sample would blur "what I don't know" with "what the county chooses".
- **Alternative:** sweeping everything together.
- **Impact:** net benefit is positive in only about half of the hypercube samples, so the report presents Sail's net benefit as conditional on these assumptions.

### D15: The validation log is written in sections
- **Decision:** `analysis/vlog.py` writes or replaces a single `## 5.x` section of `experiments/validation_log.md`, so each validation script can be rerun on its own. `validate.py --log-only` re-renders sections 5.2 and 5.3 from the saved CSVs.
- **Why:** an earlier version of `validate.py` overwrote the whole log.
- **Impact:** none on results.

### D16: Build-out speed is set through t-sign, and thresholds use root finding
- **Decision:** E3 varies the contracting period `t-sign` (3, 5, 10, 15 and 20 years) and reports the resulting year of 90% energization, rather than setting "years to full build-out" directly. Break-even thresholds are found on the reference model with a grid scan plus Brent's method, and three of them are re-run in NetLogo, which gives cumulative net benefit of 0.00.
- **Why:** build-out time is an outcome of `t-sign` plus the grid and energization delays, so it can't be set exactly. Root finding also needs hundreds of runs (see D12).
- **Alternative:** redefining the speed control as years to full build-out.
- **Impact:** `experiments/thresholds.csv` and `findings.md`. Under base assumptions there is no size threshold.

---

## Tooling

### D17: NetLogo install and headless runs
- **Decision:** NetLogo 7.0.4 lives at `C:\dev\nl704`, a path with no spaces. Headless runs call `org.nlogo.headless.Main` directly from Python (`analysis/nl.py`).
- **Why:** the `netlogo-headless.bat` that ships with NetLogo breaks on paths with spaces.
- **Alternative:** a normal installer to the default location, which has spaces in the path.
- **Impact:** set `NETLOGO_HOME` if NetLogo is installed somewhere else. A test BehaviorSpace run on the Logistic Growth sample returned 0.2314 at t = 1, against the analytic 0.2315.

### D18: Cleaner diagram layout
- **Decision:** the first time I opened the generated model in the NetLogo GUI, the SD Modeler diagram had overlapping converters and the sliders showed long decimals. I changed `build_nlogox.py` to use a grid layout by sector and power-of-ten slider steps.
- **Why:** the diagram goes in the report and the demo.
- **Impact:** the equations didn't change. `compare_models.py` still passes (5e-12), and rerunning E0-E10 on the regenerated file gave identical numbers.

### D19: Snapshot automation declines NetLogo's usage-data dialog
- **Decision:** `analysis/snapshot/Snap.java` answers "No" to NetLogo 7's first-run "Data Consent" dialog so the GUI snapshots can run without anyone clicking.
- **Why:** the dialog blocks the GUI, and declining sends nothing.
- **Impact:** you'll still see the dialog the first time you open NetLogo yourself, and either answer is fine.

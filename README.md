# Data Center Effects Model

A system dynamics model of how a large data center campus changes a local community, built for CSC 8840 (Modeling and Simulation, Georgia State University, Fall 2026) and grounded in **Coweta County, Georgia**.

The modeling goal is broad: measure how data center development changes each part of a community (electricity rates, water supply, county finances, population and housing, and public opposition) over 20 years, how those sectors feed back on each other, and which policy choices change the outcome. The base case is **Project Sail** (Prologis, about 900 MW near Sargent, approved 3-2 in April 2026). Larger scenarios add the other proposed campuses, up to 3,550 MW.

## Findings by sector (Project Sail, 900 MW, vs the same county with no data center)

| Sector | What the model shows |
|---|---|
| Electricity | When data centers pay for their grid (Georgia PSC large-load rule), rates rise about 0.11% (about $2 per household per year). If upgrades are socialized, rates rise 1.35% at Sail and 5.3% at 3,550 MW. Who pays matters far more than size. |
| Water | With closed-loop cooling, Sail uses about 0.3 MGD (2.6% of county demand) and peak water stress moves from 0.76 to 0.78. With evaporative cooling at 3,550 MW, demand passes supply in year 3.3, a drought pushes stress to 2.26, and data centers use 44% of county water. Cooling technology decides the water outcome. |
| County finance | Net revenue reaches about $100M per year at full build-out, $812M cumulative by year 20, and about $870M more per extra 1,000 MW. Tax abatement holds back most revenue for about the first 10 years. County share of the budget (4.8% at year 10, 7.8% at year 20) sits inside Douglas County's observed 3 to 8%. |
| Population and housing | About 0.54 new residents per MW from direct and induced jobs. Housing costs end 1.7% above baseline at Sail (about +1.9 points per extra 1,000 MW), which slightly slows in-migration. |
| Opposition (cross-sector) | Opposition rises from 0.40 to 0.51 during construction, slowing permits, then falls to 0.36 as property tax relief arrives. For large, slow build-outs it delays 90% energization by up to 3.1 years and cuts revenue by up to 13%, but never stalls a project. |

## Combined impact on residents over time

The model also rolls the sectors into one county-wide indicator: fiscal gain minus extra electricity bills, housing costs, water shortage costs and a quality-of-life cost of construction and opposition.

- For Sail, residents carry a **net cost every year for about the first 10 years** (worst year about -$15M county-wide), building a hole of about **-$79M**.
- Those losses are only paid back around **year 15**.
- Once fully built, the gain levels off at about **+$40M per year county-wide** (about $550 per household per year), for **+$203M** (about $2,655 per household) by year 20.
- The cost and housing weights in this indicator are assumptions, so its sign is not robust: in a Latin hypercube over the main assumptions it is positive in only 44% of samples. The sector results above do not depend on these weights.

## Policy results

- Under default policy, size alone never makes development a net cost: every effect scales with MW.
- Evaporative cooling makes it a net cost above about 1,470 MW (550 MW in a drought).
- Socialized grid costs make it a net cost above about 3,340 MW.
- Abatement changes the size of the gain, never its sign.
- Fiscal gain is not the same as resident benefit: at 3,550 MW with evaporative cooling and drought, the county gains about $3B in net revenue while residents lose about $26,000 per household.

## Model at a glance

- **Tool:** NetLogo 7 System Dynamics Modeler, 1-year units, dt = 0.125, 20-year runs
- **Sectors:** electricity and grid, water, county finance, population/housing/opposition
- **Stocks:** energized data center capacity, grid capacity added, water supply capacity, cumulative net fiscal impact, population, community opposition (plus contracted load and an accounting stock)
- **Loops:** R1 reinforcing (tax revenue funds relief, lowering opposition and speeding build-out); B1 grid capacity follows contracted load and caps energization; B2 water stress triggers delayed supply expansion; B3 construction, water stress, rates and housing raise opposition and slow permitting
- **Experiments:** E0 to E10 in BehaviorSpace (size, speed, cooling, drought, grid payer, abatement, combinations, feedback on/off, assumption sweeps), about 280 runs
- **Validation:** units audit, 10/10 extreme-condition tests, time-step test (under 0.5% change), comparison with Douglas and Newton counties, sensitivity over 55 parameters, and an independent Python implementation that matches NetLogo to 5e-12

## What's in this repo

| Path | Contents |
|---|---|
| `model/` | The NetLogo model (`DataCenterSD.nlogox`) and `build_nlogox.py`, which generates it from the spec |
| `analysis/` | Python reference model, NetLogo comparison, validation, experiment runner, sensitivity analysis, figure builders |
| `data/` | `parameters.csv` (every constant with value, unit, source and range) and `sources.md` (citations; anything not publicly verifiable is labeled `ASSUMPTION`) |
| `experiments/` | BehaviorSpace setups, raw result CSVs, `findings.md`, `validation_log.md` |
| `figures/` | All charts, generated from the experiment CSVs |
| `submission/` | Slides (.pptx) and the code zip; the report is a Google Doc (link below) |

## Quick start

Requires Python 3.11+ (pandas, numpy, matplotlib, scipy) and NetLogo 7.

```bash
python analysis/test_reference.py     # verify the Python reference model
python model/build_nlogox.py          # regenerate the NetLogo model
python analysis/compare_models.py     # NetLogo vs Python, should print PASS
python analysis/run_experiments.py    # run E0-E10 headless
```

## Limitations

The combined indicator is value-weighted and undiscounted; quality-of-life and housing weights cannot be measured from public data; each campus is one aggregate with one build schedule; power generation, regional water planning and the pending appeal and referendum are outside the model. Project Peach's rezoning was reverted in October 2026, so the 3,550 MW scenario is a hypothetical high-growth case.

## Deliverables

- Report (Google Doc): https://docs.google.com/document/d/1MtLJHM5B1fzJI1TWlMRPhIcZooyOy1i3nlWHyTgTltM/edit
- Slides (Google Slides): https://docs.google.com/presentation/d/1N8CaWI1yWK2LZm2BUCV7ONh00ZGq9MLNVhuJVtFb9G4/edit, also `submission/FinalProject_2026_CTierney.pptx`
- Code: `submission/FinalProject_2026_CTierney.zip`

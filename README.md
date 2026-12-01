# Data Center Effects Model

**How does a hyperscale data center campus change the county around it?**

I built a system dynamics model in NetLogo 7 to answer that question for **Coweta County, Georgia**. It follows electricity rates, water supply, county finances, population and housing, and community opposition over 20 years, including how those sectors feed back on each other. I built it for CSC 8840 (Modeling and Simulation) at Georgia State University in Fall 2026.

The base case is **Project Sail**: about 900 MW from Prologis near Sargent, approved 3-2 in April 2026. Larger scenarios add the other proposed campuses (Bridgeport, Pegasus and Peach), up to 3,550 MW.

![Stock-and-flow diagram in the NetLogo System Dynamics Modeler](figures/sd_modeler.png)

---

## Key findings

1. **Power Bill increases are decided by who pays for the grid expansion more than how big the campus is.** When data centers pay for their own grid upgrades, Sail raises household electric rates by about 0.11%, roughly $2 a year. If those costs are spread to ratepayers instead, rates rise 1.35% at Sail and 5.3% at 3,550 MW.
2. **Cooling technology decides whether there is a negative affect on water usage** With closed-loop cooling, Sail uses about 2.6% of county water and peak water stress barely moves (0.76 to 0.78). With evaporative cooling at 3,550 MW, demand passes supply in year 3.3, and a drought pushes stress to 2.26.
3. **The county's budget gains a lot, but residents wont see any benefit from that until after about 15 years.** Sail brings in about $100M a year in net tax revenue once fully built, and $812M by year 20. Residents still carry a net cost for roughly the first 10 years, about -$79M county-wide at the low point, and break even around year 15.
4. **There are clear "net cost" thresholds, and they come from policy choices, not from size** Under default policy, no campus size is a net cost. With evaporative cooling, development becomes a net cost above about 1,470 MW (550 MW during a drought). If ratepayers pay for the grid, it becomes a net cost above about 3,340 MW.
5. **Community opposition may potentially slow construction but likely never stops it.** Opposition rises from 0.40 to 0.51 during construction and then falls to 0.36 as property tax relief arrives. For large, slow build-outs it delays full power-up by up to 3.1 years and cuts revenue by up to 13%. 

![Sector results by campus size](figures/sector_size.png)

---

## Results by sector

Project Sail (900 MW) compared with the same county with no data center:

| Sector | What the model shows |
|---|---|
| **Electricity** | Rates rise about 0.11% when data centers pay for their grid (the Georgia PSC large-load rule). With socialized upgrades: +1.35% at Sail, +5.3% at 3,550 MW. |
| **Water** | Closed-loop cooling uses about 0.3 MGD, 2.6% of county demand. Evaporative cooling at 3,550 MW uses 44% of county water and pushes stress to 2.26 in a drought. |
| **County finance** | About $100M a year in net revenue at full build-out, $812M by year 20, plus about $870M for every extra 1,000 MW. Tax abatement holds most revenue back for the first decade. |
| **Population and housing** | About 0.54 new residents per MW from direct and induced jobs. Housing costs end 1.7% above baseline, about +1.9 points for every extra 1,000 MW. |
| **Opposition** | Peaks at 0.51 during construction and settles at 0.36. It slows permitting, which delays energization, but never stalls a project. |

### Combined impact on residents over time

I also roll the sectors into one county-wide number: fiscal gain minus extra electric bills, housing costs, water shortage costs and a quality-of-life cost of construction and opposition.

![County-wide impact by year](figures/county_impact.png)

- **Years 0-10:** a net cost every year (worst year about -$15M), bottoming out at about **-$79M**.
- **Year 15:** cumulative break-even.
- **Year 20:** about **+$40M per year** county-wide (about $550 per household), **+$203M** in total.

The housing and quality-of-life weights in this number can't be measured from public data, so its sign is not robust. In a Latin hypercube over the main assumptions it is positive in only 44% of samples. The sector results above don't depend on these weights.

### Policy thresholds

| Policy setting | Net cost above |
|---|---|
| Default (closed-loop cooling, data centers pay for grid) | never, at any size |
| Evaporative cooling | about 1,470 MW |
| Evaporative cooling + drought | about 550 MW |
| Ratepayers pay for grid upgrades | about 3,340 MW |
| Worst combination (evaporative, ratepayers pay, 100% abatement, drought) | about 170 MW |

Tax abatement changes the size of the gain but never flips its sign. A bigger budget also doesn't mean better-off residents: at 3,550 MW with evaporative cooling and a drought, the county gains about $3B in net revenue while residents lose about $26,000 per household.

![Net benefit against campus size by policy](figures/threshold_curves.png)

---

## How the model works

- **Tool:** NetLogo 7 System Dynamics Modeler, 1-year time unit, dt = 0.125, 20-year runs.
- **Sectors:** electricity and grid, water, county finance, and population, housing and opposition.
- **Stocks:** contracted load, grid capacity, energized capacity, water supply capacity, cumulative net fiscal impact, population and community opposition, plus an accounting stock for cumulative net benefit.
- **Feedback loops:**
  - **R1 (reinforcing):** tax revenue funds property tax relief, which lowers opposition and speeds build-out.
  - **B1:** grid capacity follows contracted load after a delay and caps how much can be energized.
  - **B2:** water stress triggers supply expansion after a delay.
  - **B3:** construction, water stress, rates and housing costs raise opposition, which slows permitting.

![Causal loop diagram](figures/causal_loop.png)

Every constant (62 parameters) is in `data/parameters.csv` with its value, unit, plausible range and source. 31 sources are cited in `data/sources.md`, and anything I couldn't verify publicly is labeled `ASSUMPTION`.

### Experiments

| Experiment | What it varies |
|---|---|
| E0-E1 | No data center baseline and the Sail base case |
| E2-E4 | Campus size, build-out speed, and a 7 x 7 size-by-speed grid |
| E5-E7 | Cooling type and drought, who pays for the grid, tax abatement level |
| E8 | Best and worst policy combinations |
| E9 | Opposition feedback on vs off |
| E10 | Net benefit sign vs size for the four most influential assumptions |

That's about 280 BehaviorSpace runs in total, all headless.

### Validation

- An independent Python implementation (`analysis/reference_model.py`) matches the NetLogo model to 5e-12 in 8 scenarios.
- 10/10 extreme-condition tests pass (zero build-out, 10x build-out, near-zero water, forced opposition, very short and very long delays).
- Year-20 outputs change by less than 0.5% when dt is halved.
- The model's revenue share of the county budget (4.8% at year 10, 7.8% at year 20) falls inside Douglas County's observed 3-8%, and the closed-loop and evaporative water shares bracket Newton County's 10%.
- One-at-a-time and Latin hypercube sensitivity analysis covers every parameter with a range.

Full details are in `experiments/validation_log.md`.

---

## Repository layout

| Path | Contents |
|---|---|
| `model/` | The NetLogo model (`DataCenterSD.nlogox`) and `build_nlogox.py`, which generates it |
| `analysis/` | Python reference model, NetLogo comparison, validation, experiment runner, sensitivity analysis, figure scripts |
| `data/` | `parameters.csv`, `sources.md`, comparison-county data and the units audit |
| `experiments/` | BehaviorSpace setups, raw result CSVs, `findings.md`, `validation_log.md` |
| `figures/` | Every chart and diagram |
| `docs/` | Project proposal, design decisions (`decisions.md`) and AI usage notes |

## Running it

Requires Python 3.11+ (pandas, numpy, matplotlib, scipy) and NetLogo 7.0.4. The scripts look for NetLogo at `C:/dev/nl704`. Set `NETLOGO_HOME` if yours is somewhere else, and use a path without spaces.

```bash
python analysis/test_reference.py     # sanity tests on the Python reference model
python model/build_nlogox.py          # regenerate the NetLogo model
python analysis/compare_models.py     # NetLogo vs Python, should print PASS
python analysis/validate.py           # extreme-condition and time-step tests
python analysis/run_experiments.py    # run E0-E10 headless
python analysis/findings.py           # summaries and break-even thresholds
python analysis/make_figures.py       # rebuild the charts
```

To explore the model yourself, open `model/DataCenterSD.nlogox` in NetLogo (or run `demo.bat`), press a scenario button, then **setup** and **go**.

## Limitations

- The combined resident indicator is value-weighted and undiscounted, and its quality-of-life and housing weights can't be measured from public data.
- Each campus is one aggregate with one build schedule.
- Power generation, regional water planning, and the pending appeal and referendum are outside the model.
- Project Peach's rezoning was reverted in October 2026, so the 3,550 MW scenario is a hypothetical high-growth case.

## Deliverables

- [Report (Google Doc)](https://docs.google.com/document/d/1MtLJHM5B1fzJI1TWlMRPhIcZooyOy1i3nlWHyTgTltM/edit)
- [Slides (Google Slides)](https://docs.google.com/presentation/d/1N8CaWI1yWK2LZm2BUCV7ONh00ZGq9MLNVhuJVtFb9G4/edit)

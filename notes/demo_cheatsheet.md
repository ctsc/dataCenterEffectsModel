# NetLogo demo cheat sheet (about 6 min)

**Launch:** double-click `demo.bat` (opens NetLogo plus a console window; ignore the console). Do not show the System Dynamics Modeler window; close it. Rehearse once beforehand.

## Screen map
- **Left:** 1 Pick a scenario, 2 Adjust settings, 3 Run (setup, go).
- **Top middle:** Key Results monitors (live numbers).
- **Middle:** six plots (electricity, water, county money, prices, community, bottom line).
- **Scroll down:** Advanced Parameters (only mention; every one is sourced or labeled ASSUMPTION).

## Demo 1: Project Sail base case (~2.5 min)
1. Press **Sail only (900 MW)**. Check: cooling = closed, payer = dc, drought? off, links-on? on, t-sign 5, abate0 0.907.
2. Press **setup**, then **go** (stops at year 20).
3. Say:
   - **Electricity:** contracted, then grid about 2 yrs later, then energized. Grid is the bottleneck (loop B1).
   - **Community:** opposition peaks about 0.51 near year 6 and slows permits. Tax relief later pulls it down to 0.36 (R1).
   - **Water:** barely moves (0.78 vs 0.76 baseline).
   - **Bottom line:** dips to about -246 $/hh/yr around year 6, positive by year 10, **543** at year 20.
   - **Monitors:** net fiscal **812 $M**, total net benefit **+2,655 $/household**.
4. Honesty line: the sign depends on judgment values (ql-cost above about 1,997 or k-prox above about 0.035 makes Sail a net cost).

## Demo 2: all four campuses, evap cooling, drought (~2.5 min)
1. Press **All four campuses (3,550 MW)**. Set cooling = **evap**, drought? **on**.
2. **setup**, then **go**.
3. Say:
   - **Water:** stress passes 1 at year 3.3, drought spikes it to about 2.26 (years 8-10); expansion (B2) is capped by the permit.
   - **Community:** opposition about 0.77, permit speed falls to 0.14.
   - **Bottom line:** about -3,300 $/hh/yr in the drought.
   - **Monitors:** net fiscal **+3,023 $M** but total net benefit **-26,048 $/household**. Main lesson: fiscal gains do not mean residents benefit.
4. Live flip (30 s): set cooling = **closed** (drought still on), **setup**, **go**. Water stress peaks about 1.05 and net benefit becomes **+8,501**. Cooling choice flips the sign.

## Optional (~1 min): feedback on vs off
size-mw 3550, cooling closed, drought off, t-sign 10. Run with links-on? on, then off. Energization 90% slips from year 12.6 to 15.75 and net benefit drops from 8,599 to 5,693 with feedback on.

## Gotchas
- Always press **setup** after changing any setting, before **go**.
- Presets only change size-mw; set cooling and drought yourself in Demo 2.
- If NetLogo does not open: File > Open > `model\DataCenterSD.nlogox`.
- **Backup:** `figures/snapshot_1.png`, `figures/snapshot_2.png`, `figures/base_timeseries.png`. Full script: `notes/demo_script.md`.

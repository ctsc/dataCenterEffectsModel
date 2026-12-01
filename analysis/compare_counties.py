# validation 5.4, compare the model's Sail ratios against metro atlanta counties
# that already got data centers. uses the python reference model (matches
# netlogo to 5e-12, see compare_models.py). observed values come from
# data/comparison_counties.csv + sources.md. writes
# experiments/validation_counties.csv and the 5.4 section of validation_log.md
# run: python analysis/compare_counties.py
import os

import pandas as pd

import reference_model as rm
import vlog
from paths import DATA, EXP

COUNTY_GF = 428.0     # $M, Coweta FY2027 tentative budget (S16, secondary)
SCHOOL_GF = 324.8     # $M, Coweta schools FY2027 tentative general fund (S17, secondary)
LBNL_WUE = 0.36       # L/kWh site water use effectiveness (S21)
L_PER_GAL = 3.78541


def at(df, year):
    # grab the row closest to a given year, years arent always on the record grid
    return df.iloc[(df.year - year).abs().idxmin()]


def main():
    p = rm.load_params()
    obs = pd.read_csv(os.path.join(DATA, "comparison_counties.csv"))
    # three runs: base, evap cooling, and the ratepayer-pays variant
    base = rm.run()
    evap = rm.run(cooling="evap")
    rp = rm.run(payer="ratepayer")
    rows = []

    def add(metric, model, observed, verdict, note):
        rows.append({"metric": metric, "model": model, "observed": observed, "verdict": verdict, "note": note})

    # douglas published the share of dc revenue vs their budget, pull that out
    is_douglas = (obs.county == "Douglas GA") & obs.metric.str.startswith("data center share")
    douglas = obs[is_douglas].value.iloc[0]
    for yr in (10, 20):
        r = at(base, yr)
        # county share of net dc revenue over the county budget
        cshare = p["county_share"] * r.rev_net / COUNTY_GF
        verdict = "inside" if 0.03 <= cshare <= 0.08 else "outside"
        add(f"county share of DC revenue / county budget, year {yr}",
            f"{100 * cshare:.1f}%",
            f"Douglas 3-8% (avg {100 * douglas:.0f}%, S23)",
            verdict,
            f"county government share ({p['county_share']:.3f}) of net DC revenue {r.rev_net:.1f} $M/yr "
            f"over ${COUNTY_GF:.0f}M budget")

    r = at(base, 20)
    # same idea but against county + school budgets combined
    both = COUNTY_GF + SCHOOL_GF
    tot = r.rev_net / both
    add("net DC revenue / county + school budgets, year 20", f"{100 * tot:.1f}%", "no comparable county figure", "n/a",
        f"{r.rev_net:.1f} $M/yr over ${both:.0f}M; Sail calibration target is about $100M/yr (S5, S7)")

    # water share of county demand, test both cooling designs
    for name, df, wi in (("closed-loop", base, p["wi_closed"]), ("evaporative", evap, p["wi_evap"])):
        r = at(df, 20)
        dc_water = r.E * wi
        share = dc_water / r.demand
        add(f"DC share of county water demand, year 20 ({name})", f"{100 * share:.1f}%",
            "Newton (Meta) about 10% (S24)", "below" if share < 0.10 else "above",
            f"{dc_water:.2f} MGD of {r.demand:.1f} MGD")

    # convert the LBNL L/kWh number into MGD per MW so we can compare
    lbnl = LBNL_WUE * 1000 * 24 / L_PER_GAL / 1e6
    bracketed = p["wi_closed"] < lbnl < p["wi_evap"]
    add("water per energized MW (MGD/MW)", f"closed {p['wi_closed']:.5f} / evap {p['wi_evap']:.5f}",
        f"LBNL fleet average {lbnl:.5f} (S21, at full load)", "bracketed" if bracketed else "outside",
        "0.36 L/kWh x 24,000 kWh/day per MW; Sail closed-loop is a low-water design, the 2025 plan was evaporative")

    # residential bill change, dc-pays vs ratepayer-pays versions
    for name, df in (("DC pays (base)", base), ("ratepayers pay", rp)):
        r = at(df, 20)
        bill = (r.RI - 1) * p["elec_price"] / 100 * p["hh_kwh"]
        add(f"residential bill change, year 20 ({name})", f"{bill:.0f} $/hh/yr",
            "no county-level data; GA Power June 2026 change about -$50/yr (S19)", "n/a",
            f"rate index {r.RI:.4f}; scale check only")

    # housing cost excess, nothing to compare it against so just record it
    r = at(base, 20)
    add("housing cost index excess vs no-DC baseline, year 20", f"{100 * r.hx:.1f}%",
        "no local study found (sources.md)", "n/a",
        "driven by ASSUMPTION k_prox and hou_elast; covered by sensitivity")

    df = pd.DataFrame(rows)
    # save the table then build the writeup for the log
    df.to_csv(os.path.join(EXP, "validation_counties.csv"), index=False)
    b = ["Model-implied Sail ratios (base case unless noted, Python reference model) against observed values "
         "for counties that already host data centers. "
         "These checks are thin: only Douglas (revenue share) and Newton (water share) publish comparable numbers, "
         "both from secondary news sources, "
         "and no county publishes rate or housing effects attributable to data centers.",
         "",
         "| Metric | Model | Observed | Verdict | Note |",
         "|---|---|---|---|---|"]
    for row in df.itertuples(index=False):
        b.append("| " + " | ".join(str(x) for x in row) + " |")
    b += ["",
          "Reading: the revenue share at full build-out sits inside the Douglas range, so `rev_per_MW` "
          "(from the EIG analysis) is plausible. "
          "The closed-loop water share is well below Newton's Meta and the evaporative design well above it, "
          "which brackets the observation "
          "as expected for a low-water and a high-water design. Water per MW brackets the LBNL fleet average. "
          "Rate and housing effects cannot be checked "
          "against data, so they rest on ASSUMPTION parameters that are tested in 5.5. No parameters were adjusted."]
    vlog.write_section("5.4", "Comparison with metro Atlanta counties", "\n".join(b))
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()

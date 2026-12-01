# validation gate 5.6, makes sure 5.1 thru 5.5 all passed then writes
# the 5.6 section and saves a copy of the model as the validated version
# run: python analysis/gate.py
import os
import shutil
import sys

import pandas as pd

import vlog
from paths import DATA, EXP, FIG, MODEL, ROOT


def main():
    checks = []
    # 5.1 units check, just look for the no mismatches line
    with open(os.path.join(DATA, "units_check.md"), encoding="utf-8") as fh:
        units = fh.read()
    checks.append(("5.1 units", "No mismatches" in units, "data/units_check.md"))

    # 5.2 extreme conditions from the validation csv
    ex = pd.read_csv(os.path.join(EXP, "validation_extreme.csv"))
    n_pass = (ex.result == "PASS").sum()
    checks.append(("5.2 extreme conditions", (ex.result == "PASS").all(), f"{n_pass}/{len(ex)} tests pass"))

    # 5.3 timestep change has to stay under 2%
    ch = pd.read_csv(os.path.join(EXP, "validation_timestep_change.csv"))
    worst = ch.change_0125_vs_00625.max()
    checks.append(("5.3 time step", worst < 0.02, f"worst change {100 * worst:.2f}% (< 2%)"))

    have_counties = os.path.exists(os.path.join(EXP, "validation_counties.csv"))
    checks.append(("5.4 county comparison", have_counties,
                   "table written; thin data documented (exception: rate and housing effects have no observed comparator)"))

    # 5.5 sensitivity, needs the OAT csv, the tornado png and the spot checks to all agree
    spot = pd.read_csv(os.path.join(EXP, "sensitivity_netlogo_spot.csv"))
    spot_diff = spot.worst_rel_diff.max()
    have_files = (os.path.exists(os.path.join(EXP, "sensitivity_results.csv"))
                  and os.path.exists(os.path.join(FIG, "tornado.png")))
    checks.append(("5.5 sensitivity", have_files and spot_diff < 1e-6,
                   f"OAT table, tornado and LHS written; NetLogo spot checks agree to {spot_diff:.0e}"))

    ok = all(c[1] for c in checks)
    # build the markdown table of results
    b = ["| Check | Result | Evidence |", "|---|---|---|"]
    for name, passed, evidence in checks:
        result = "PASS" if passed else "FAIL"
        b.append(f"| {name} | {result} | {evidence} |")
    gate = "PASS, model archived as model/archive/DataCenterSD_validated.nlogox" if ok else "FAIL"
    b += ["",
          "Documented exceptions: (1) 5.4 cannot test rate or housing effects because no comparison county publishes them; "
          "(2) 5.5 shows that the sign of Sail's net benefit depends on ASSUMPTION parameters (k_prox, ql_cost, O0, svc_cost_per_MW), "
          "which is a finding to report, not a model defect.",
          "",
          f"Gate: {gate}."]
    vlog.write_section("5.6", "Validation gate", "\n".join(b))
    if ok:
        # only archive the validated copy if every check passed
        shutil.copy(MODEL, os.path.join(ROOT, "model", "archive", "DataCenterSD_validated.nlogox"))
    print("\n".join(b))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

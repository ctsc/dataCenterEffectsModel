# validation tests 5.2 (extreme conditions) + 5.3 (time step), run in netlogo
# headless. writes validation_extreme.csv, validation_timestep.csv and
# validation_log.md sections for 5.2/5.3, other sections come from their own
# scripts. run: python analysis/validate.py
import os
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

import nl
import reference_model as rm
import vlog
from paths import EXP, MODEL, ROOT

os.makedirs(EXP, exist_ok=True)

P = rm.load_params()
METRICS = ["ticks", "energized-mw", "grid-mw", "contracted-mw", "water-capacity", "net-fiscal", "population",
           "opposition", "cumulative-nb", "water-stress", "rate-index", "housing-index", "permit-factor", "rev-net",
           "net-benefit"]


def run(name, consts, model=MODEL, steps=2000, every=False):
    # thin wrapper around nl.run_setup
    xml = nl.experiment_xml(name, METRICS, constants=consts, every_step=every, steps=steps)
    return nl.run_setup(model, xml, name)


def ok(cond):
    return "PASS" if cond else "FAIL"


def extreme():
    # try to break the model, each test has an expectation and we record pass/fail
    rows = []

    def add(test, expectation, passed, detail):
        rows.append({"test": test, "expectation": expectation, "result": ok(passed), "detail": detail})

    # 1. zero build-out equals the no-data-center baseline
    z = run("zero", {"size-mw": 0}).iloc[-1]
    passed = (z["energized-mw"] == 0 and abs(z["net-fiscal"]) < 1e-6
              and abs(z["cumulative-nb"]) < 1e-6 and abs(z["opposition"] - P["O0"]) < 1e-9)
    add("zero build-out (size-mw = 0)",
        "no energized load, no fiscal impact, no net benefit, opposition stays at O0", passed,
        f"E={z['energized-mw']:.3g} F={z['net-fiscal']:.3g} nb={z['cumulative-nb']:.3g} O={z['opposition']:.4f}")

    # 2. 10x build-out (9,000 MW), stocks bounded
    big = run("tenx", {"size-mw": 9000, "t-sign": 5}).iloc[-1]
    E, G, C = big["energized-mw"], big["grid-mw"], big["contracted-mw"]
    vals = big[["energized-mw", "grid-mw", "contracted-mw", "water-capacity", "population", "opposition"]].astype(float)
    ordered = E <= G + 1e-6 <= C + 1e-6 <= 9000 + 1e-6
    passed = np.isfinite(vals).all() and (vals >= 0).all() and ordered and 0 <= big["opposition"] < 1
    add("10x build-out (9000 MW)",
        "stocks finite and non-negative, E <= G <= C <= size, opposition in [0,1)", passed,
        f"E={E:.0f} G={G:.0f} C={C:.0f} O={big['opposition']:.3f}")

    # 3. tiny water capacity
    w = run("lowwater", {"w0": 0.5}).iloc[-1]
    passed = (np.isfinite(w["water-stress"]) and 0.5 < w["water-capacity"] <= P["water_cap"] + 1e-6
              and 0 <= w["opposition"] < 1)
    add("near-zero water capacity (w0 = 0.5 MGD)",
        "stress very high but finite, supply expands toward the permit cap, no NaN", passed,
        f"stress={w['water-stress']:.2f} W={w['water-capacity']:.2f} O={w['opposition']:.3f}")

    # 4. abatement 0 and 100%
    a0 = run("abate0", {"abate0": 0.0}, every=True)
    a1 = run("abate1", {"abate0": 1.0, "t-abate": 1e9}, every=True)
    gross = P["rev_per_MW"] * a0["energized-mw"]
    add("abatement 0%", "net revenue equals gross rev_per_MW * E at every step",
        np.allclose(a0["rev-net"], gross, rtol=1e-9, atol=1e-9),
        f"max |rev-net - gross| = {np.abs(a0['rev-net'] - gross).max():.2e}")
    add("abatement 100% (never fades)", "net data center revenue is ~0 for all 20 years",
        a1["rev-net"].max() < 1e-3, f"max rev-net = {a1['rev-net'].max():.2e} $M/yr")

    # 5. opposition forced low and high through its driver
    lo = run("opplow", {"d-open0": 0.0, "tau-o": 0.125}, every=True)
    hi = run("opphigh", {"d-open0": 1e4, "tau-o": 0.125}, every=True)
    lo_end = lo["opposition"].iloc[-1]
    lo_m = lo["permit-factor"].max()
    add("opposition driven to 0", "O stays at or near 0 and permitting speeds up to at most m_max",
        lo_end < 0.05 and lo_m <= P["m_max"] + 1e-9,
        f"O_end={lo_end:.3f} m_max_seen={lo_m:.3f}")
    hi_max = hi["opposition"].max()
    hi_m = hi["permit-factor"].min()
    hi_c = hi["contracted-mw"].iloc[-1]
    add("opposition driven to 1",
        "O stays below 1, permitting factor reaches 0 and build-out stalls (contracted << 900 MW)",
        hi_max < 1 and hi_m == 0 and hi_c < 450,
        f"O_max={hi_max:.4f} m_min={hi_m:.3f} C_end={hi_c:.0f}")

    # 6. shortest delays (one time step) and very long delays
    sd = run("shortdelay", {"d-grid": P["dt"], "tau-energize": P["dt"]}, every=True)
    sd_end = sd["energized-mw"].iloc[-1]
    monotone = (sd["energized-mw"].diff().dropna() >= -1e-9).all()
    add("shortest delays (one time step)",
        "stable (no negative or oscillating stocks), E tracks C within a few steps",
        monotone and sd_end > 850, f"E_end={sd_end:.1f}, E monotone")
    ld = run("longdelay", {"d-grid": 1000, "tau-energize": 1000}).iloc[-1]
    add("very long delays (1000 years)", "almost nothing energized, revenue ~0",
        ld["energized-mw"] < 5 and ld["rev-net"] < 1,
        f"E_end={ld['energized-mw']:.3f} rev={ld['rev-net']:.4f}")

    # 7. no population growth and no jobs: population stays constant and no data center residents
    pop = run("pop0", {"g-pop": 0, "jobs-per-mw": 0}).iloc[-1]
    add("zero population growth and zero jobs",
        "population stays at P0 (housing excess only from proximity premium)",
        abs(pop["population"] - P["P0"]) < 1e-6,
        f"P_end={pop['population']:.2f} P0={P['P0']:.0f}")

    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(EXP, "validation_extreme.csv"), index=False)
    return df


def build_dt_model(dt, out):
    # build_nlogox.py can emit a model with a different dt, use that for the timestep test
    script = os.path.join(ROOT, "model", "build_nlogox.py")
    subprocess.run([sys.executable, script, "--dt", str(dt), "--out", out], check=True, capture_output=True)
    return out


def timestep():
    # run 3 scenarios at 4 different dts, check year-20 outputs dont move much
    rows = []
    scenarios = {
        "base": {},
        "big_fast": {"size-mw": 3500, "t-sign": 3},
        "stress": {"size-mw": 3500, "payer": '"ratepayer"', "cooling": '"evap"', "drought?": "true"},
    }
    outs = ["energized-mw", "net-fiscal", "population", "opposition", "water-capacity", "cumulative-nb", "water-stress"]
    with tempfile.TemporaryDirectory() as d:
        for dt in (0.5, 0.25, 0.125, 0.0625):
            # rebuild the model at this dt then run every scenario on it
            m = build_dt_model(dt, os.path.join(d, f"m_{dt}.nlogox"))
            for sc, consts in scenarios.items():
                r = run("dt", consts, model=m, steps=int(20 / dt) + 50).iloc[-1]
                row = {"dt": dt, "scenario": sc}
                for k in outs:
                    row[k] = float(r[k])
                rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(EXP, "validation_timestep.csv"), index=False)
    return df, outs


def write_log(ex, ts, chg, outs):
    # figure out if the timestep test passed, worst change has to be under 2%
    worst = chg.change_0125_vs_00625.max()
    ts_pass = worst < 0.02
    b = ["All runs in NetLogo 7.0.4 headless. Zero-build tolerance is 1e-6 "
         "(floating-point noise from the closed-form p-base path is about 1e-11, see D13).",
         "",
         "| Test | Expectation | Result | Detail |",
         "|---|---|---|---|"]
    for _, r in ex.iterrows():
        detail = str(r.detail).replace("|", "/")
        b.append(f"| {r.test} | {r.expectation} | {r.result} | {detail} |")
    vlog.write_section("5.2", "Extreme-condition tests", "\n".join(b))

    b = ["Year-20 outputs at dt = 0.5, 0.25, 0.125, 0.0625 for three scenarios "
         "(base, 3,500 MW fast, stress case), NetLogo headless. "
         "Criterion: change from dt = 0.125 to dt = 0.0625 under 2% for every output.",
         "",
         "| dt | scenario | " + " | ".join(outs) + " |",
         "|---|---|" + "---|" * len(outs)]
    for _, r in ts.iterrows():
        cells = " | ".join(f"{r[k]:.4g}" for k in outs)
        b.append(f"| {r['dt']} | {r['scenario']} | {cells} |")
    b += ["",
          f"Largest relative change between dt = 0.125 and dt = 0.0625: {100 * worst:.3f}% -> {ok(ts_pass)}",
          "",
          "| scenario | output | change 0.125 vs 0.0625 | change 0.25 vs 0.125 |",
          "|---|---|---|---|"]
    for _, r in chg.iterrows():
        b.append(f"| {r.scenario} | {r.output} | {100 * r.change_0125_vs_00625:.3f}% | {100 * r.change_025_vs_0125:.3f}% |")
    vlog.write_section("5.3", "Time-step test", "\n".join(b))
    return ts_pass


def main():
    if "--log-only" in sys.argv:
        # just regenerate the log sections from the existing csvs, skip the runs
        ts = pd.read_csv(os.path.join(EXP, "validation_timestep.csv"))
        outs = [c for c in ts.columns if c not in ("dt", "scenario")]
        ex = pd.read_csv(os.path.join(EXP, "validation_extreme.csv"))
        chg = pd.read_csv(os.path.join(EXP, "validation_timestep_change.csv"))
        write_log(ex, ts, chg, outs)
        return 0
    ex = extreme()
    print(ex.to_string(index=False))
    ts, outs = timestep()
    # pct change between dt=0.125 and 0.0625 (the pass criterion) plus 0.25 vs 0.125 for context
    chg = []
    for sc, g in ts.groupby("scenario"):
        a = g[g.dt == 0.125].iloc[0]
        b = g[g.dt == 0.0625].iloc[0]
        c = g[g.dt == 0.25].iloc[0]
        for k in outs:
            # divide by the finer-dt value, or 1 if its basically zero
            ref = abs(b[k]) if abs(b[k]) > 1e-9 else 1.0
            chg.append({
                "scenario": sc,
                "output": k,
                "change_0125_vs_00625": abs(a[k] - b[k]) / ref,
                "change_025_vs_0125": abs(c[k] - a[k]) / ref,
            })
    chg = pd.DataFrame(chg)
    chg.to_csv(os.path.join(EXP, "validation_timestep_change.csv"), index=False)
    print(ts.round(4).to_string(index=False))
    print(chg.round(5).to_string(index=False))
    worst = chg.change_0125_vs_00625.max()
    ts_pass = write_log(ex, ts, chg, outs)
    fails = (ex.result == "FAIL").sum()
    print(f"\nextreme-condition failures: {fails}; time-step worst change {100 * worst:.3f}% ({ok(ts_pass)})")
    return 0 if fails == 0 and ts_pass else 1


if __name__ == "__main__":
    sys.exit(main())

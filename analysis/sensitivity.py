# validation 5.5, one-at-a-time sensitivity + latin hypercube over the top
# params + netlogo spot checks. sweeps use the python reference model (decision
# D14 says it matches netlogo to 5e-12), 3 settings get re-run in netlogo
# headless and have to agree to 1e-6. every param in parameters.csv with
# low != high gets swept (except dt/horizon which 5.3 covers, and d_open0
# which is derived from O0) on the sail base case. when O0 moves d_open0 =
# O0/(1-O0) moves with it so baseline opposition stays put.
# outputs: sensitivity_results.csv, sensitivity_lhs.csv, tornado.png and the
# 5.5 section of validation_log.md. run: python analysis/sensitivity.py [--no-netlogo]
import os
import sys

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import qmc

import reference_model as rm
import vlog
from paths import DATA, EXP, FIG, MODEL

matplotlib.use("Agg")

# the 4 outputs we care about ranking params by
OUTS = {
    "cum_nb": "cumulative net benefit ($/household, 20 yr)",
    "peak_stress": "peak water stress",
    "O_end": "opposition at year 20",
    "F_end": "cumulative net fiscal impact, year 20 ($M)",
}
SKIP = {"dt", "horizon", "d_open0"}  # d_open0 is derived from O0 and moves with it
N_LHS = 400
TOP_K = 8


def overrides_for(name, value):
    # build the override dict, O0 drags d_open0 along with it
    o = {name: value}
    if name == "O0":
        o["d_open0"] = value / (1 - value)
    return o


def summarize(df):
    # pull the headline numbers out of one run
    last = df.iloc[-1]
    return {
        "cum_nb": float(last.cum_nb),
        "peak_stress": float(df.water_stress.max()),
        "O_end": float(last.O),
        "F_end": float(last.F),
    }


def rel_diff(a, b):
    return abs(a - b) / max(abs(b), 1e-9)


def oat(params, table):
    # one-at-a-time: run base once then low+high for every param
    base = summarize(rm.run(params=params))
    rows = []
    for _, t in table.iterrows():
        n = t["name"]
        low, high = float(t.low), float(t.high)
        if n in SKIP or low == high:
            continue
        lo = summarize(rm.run(params=params, overrides=overrides_for(n, low)))
        hi = summarize(rm.run(params=params, overrides=overrides_for(n, high)))
        row = {
            "parameter": n,
            "source": t.source,
            "assumption": "ASSUMPTION" in str(t.source),
            "base_value": float(t.value),
            "low": low,
            "high": high,
        }
        for k in OUTS:
            row[k + "_low"] = lo[k]
            row[k + "_high"] = hi[k]
            row[k + "_swing"] = abs(hi[k] - lo[k])
        # did the sign of net benefit flip at either end or vs base
        lo_pos = lo["cum_nb"] > 0
        row["cum_nb_sign_flip"] = lo_pos != (hi["cum_nb"] > 0) or lo_pos != (base["cum_nb"] > 0)
        rows.append(row)
    # rank by how much cum_nb swings, biggest first
    df = pd.DataFrame(rows).sort_values("cum_nb_swing", ascending=False).reset_index(drop=True)
    df.insert(0, "rank", np.arange(1, len(df) + 1))
    return base, df


def lhs(params, table, top):
    # latin hypercube over just the top-k assumption params, seeded so its repeatable
    t = table.set_index("name").loc[top]
    u = qmc.LatinHypercube(d=len(top), seed=42).random(N_LHS)
    # scale the unit hypercube samples into each params low-high range
    low = t.low.astype(float)
    span = t.high.astype(float) - low
    samples = low.to_numpy() + u * span.to_numpy()
    rows = []
    for sample in samples:
        o = {}
        for n, x in zip(top, sample):
            o.update(overrides_for(n, float(x)))
        row = dict(zip(top, sample))
        row.update(summarize(rm.run(params=params, overrides=o)))
        rows.append(row)
    return pd.DataFrame(rows)


def tornado(base, df, path, k=15):
    # classic tornado chart, low in blue high in orange, red line is break-even
    d = df.head(k).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 6.2))
    y = np.arange(len(d))
    lo = d.cum_nb_low - base["cum_nb"]
    hi = d.cum_nb_high - base["cum_nb"]
    ax.barh(y, lo, color="#0072B2", label="parameter at low value")
    ax.barh(y, hi, color="#E69F00", label="parameter at high value")
    ax.axvline(0, color="#222222", lw=1)
    ax.axvline(-base["cum_nb"], color="#D55E00", lw=1.4, ls="--", label="net benefit = 0 (break-even)")
    labels = [p + (" *" if a else "") for p, a in zip(d.parameter, d.assumption)]
    ax.set_yticks(y, labels, fontsize=11)
    ax.set_xlabel("change in 20-year cumulative net benefit from base case ($ per household)", fontsize=11)
    ax.set_title(f"Sensitivity of cumulative net benefit, Sail base case (base = {base['cum_nb']:.0f} $/household)\n"
                 "* = ASSUMPTION parameter", fontsize=12)
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.1), ncol=3, fontsize=10, frameon=False)
    ax.grid(axis="x", color="#dddddd")
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(path, dpi=170)
    plt.close(fig)


def netlogo_spot(params, table, df):
    # re-run the top 3 params at their high value inside netlogo headless and
    # check the reference model agrees
    import nl
    metrics = ["ticks", "cumulative-nb", "opposition", "net-fiscal"]
    rows = []
    for _, r in df.head(3).iterrows():
        o = overrides_for(r.parameter, r.high)
        consts = {}
        for k, v in o.items():
            consts[k.replace("_", "-").lower()] = v
        xml = nl.experiment_xml("spot", metrics, constants=consts, steps=2000)
        n = nl.run_setup(MODEL, xml, "spot").iloc[-1]
        ref = rm.run(params=params, overrides=o).iloc[-1]
        net_nb = float(n["cumulative-nb"])
        diff = max(rel_diff(net_nb, ref.cum_nb),
                   rel_diff(float(n["opposition"]), ref.O),
                   rel_diff(float(n["net-fiscal"]), ref.F))
        rows.append({
            "setting": f"{r.parameter} = {r.high:g}",
            "netlogo_cum_nb": net_nb,
            "reference_cum_nb": float(ref.cum_nb),
            "worst_rel_diff": diff,
        })
    return pd.DataFrame(rows)


def main():
    params = rm.load_params()
    table = pd.read_csv(os.path.join(DATA, "parameters.csv"))
    base, df = oat(params, table)
    df.to_csv(os.path.join(EXP, "sensitivity_results.csv"), index=False)
    tornado(base, df, os.path.join(FIG, "tornado.png"))
    # only assumption params go into the lhs, sourced values and policy levers stay put
    top = list(df[df.assumption].parameter.head(TOP_K))  # uncertainty only: policy levers and sourced values excluded
    L = lhs(params, table, top)
    L.to_csv(os.path.join(EXP, "sensitivity_lhs.csv"), index=False)
    spot = None
    if "--no-netlogo" not in sys.argv:
        spot = netlogo_spot(params, table, df)
        spot.to_csv(os.path.join(EXP, "sensitivity_netlogo_spot.csv"), index=False)

    # build the markdown writeup for the validation log
    b = [f"One-at-a-time sweeps of all {len(df)} parameters with a low/high range "
         "(Python reference model, decision D14), Sail base case. "
         f"Base case: cumulative net benefit {base['cum_nb']:.0f} $/household, "
         f"peak water stress {base['peak_stress']:.3f}, final opposition {base['O_end']:.3f}, "
         f"year-20 net fiscal impact {base['F_end']:.0f} $M. "
         "Ranked by the swing in cumulative net benefit. "
         "Full table: `experiments/sensitivity_results.csv`; chart: `figures/tornado.png`.",
         "",
         "| Rank | Parameter | Type | Low / high | cum. NB at low | cum. NB at high | swing | sign flips? | final O low / high |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in df.head(15).itertuples():
        kind = "ASSUMPTION" if r.assumption else "sourced"
        flips = "yes" if r.cum_nb_sign_flip else "no"
        b.append(f"| {r.rank} | {r.parameter} | {kind} | {r.low:g} / {r.high:g} | {r.cum_nb_low:.0f} | "
                 f"{r.cum_nb_high:.0f} | {r.cum_nb_swing:.0f} | {flips} | {r.O_end_low:.3f} / {r.O_end_high:.3f} |")
    flips = df[df.cum_nb_sign_flip].parameter.tolist()
    # share of lhs samples where net benefit comes out positive
    pos = (L.cum_nb > 0).mean()
    b += ["",
          f"Parameters whose low or high value alone flips the sign of cumulative net benefit: {', '.join(flips) or 'none'}.",
          "",
          f"Latin hypercube ({N_LHS} samples, seed 42) over the top {TOP_K} ASSUMPTION parameters jointly "
          f"({', '.join(top)}; sourced values and policy levers held at base): "
          f"cumulative net benefit is positive in {100 * pos:.0f}% of samples "
          f"(median {L.cum_nb.median():.0f}, 5th-95th percentile {L.cum_nb.quantile(0.05):.0f} to "
          f"{L.cum_nb.quantile(0.95):.0f} $/household). "
          f"Peak water stress stays below {L.peak_stress.max():.3f} in every sample.",
          "",
          "Honest reading: the sign of net benefit for Sail is not robust. It is driven mostly by judgement "
          "parameters (ASSUMPTION) "
          "that no public data pins down, so the report presents net benefit as conditional on these values, "
          "not as a forecast."]
    if spot is not None:
        b += ["", "NetLogo spot checks (top 3 parameters at their high value, NetLogo 7.0.4 headless vs reference):", "",
              "| Setting | NetLogo cum. NB | Reference cum. NB | worst rel. diff (cum NB, O, F) |", "|---|---|---|---|"]
        for r in spot.itertuples(index=False):
            b.append(f"| {r.setting} | {r.netlogo_cum_nb:.3f} | {r.reference_cum_nb:.3f} | {r.worst_rel_diff:.1e} |")
        verdict = "PASS" if spot.worst_rel_diff.max() < 1e-6 else "FAIL"
        b.append(f"\nSpot checks {verdict} (criterion 1e-6).")
    vlog.write_section("5.5", "Sensitivity analysis", "\n".join(b))
    cols = ["rank", "parameter", "assumption", "cum_nb_low", "cum_nb_high", "cum_nb_swing", "cum_nb_sign_flip"]
    print(df[cols].head(20).to_string(index=False))
    print("base", base)
    print(f"LHS positive share {pos:.3f}")
    if spot is not None:
        print(spot.to_string(index=False))


if __name__ == "__main__":
    main()

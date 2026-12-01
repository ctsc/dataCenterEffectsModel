# plan step 6.11, summarize E0-E10 + find the net benefit thresholds. writes
# findings.md, summary_runs.csv and thresholds.csv. summaries come from the
# netlogo csvs, exact thresholds use the python reference model (decision D12)
# via grid scan + brent, and 3 thresholds get re-run in netlogo to confirm
# cum nb is ~0 there.
# run: python analysis/findings.py
import os

import numpy as np
import pandas as pd
from scipy.optimize import brentq

import nl
import reference_model as rm
from paths import DATA, EXP, MODEL

P = rm.load_params()
SZ = rm.scenario_sizes(P)
SAIL = SZ["sail"]
ALL4 = SZ["sail+bridgeport+pegasus+peach"]
KEYS = ["size-mw", "t-sign", "cooling", "payer", "abate0", "drought?", "links-on?", "case", "param", "level", "param_value"]


def summarize(name):
    # one row per run, pull the year-20 values + a few peaks out of the series
    d = pd.read_csv(os.path.join(EXP, f"{name}_results.csv"))
    rows = []
    for run, x in d.groupby("[run number]"):
        f = x.iloc[-1]
        E = x["energized-mw"].to_numpy()
        cum = x["cumulative-nb"].to_numpy()
        t = x.ticks.to_numpy()
        # first year cum_nb goes and stays positive = payback year
        neg = np.where(cum < -1e-6)[0]
        if cum[-1] <= 0:
            payback = np.nan
        elif len(neg) == 0:
            payback = 0.0
        else:
            payback = t[neg[-1] + 1]
        t90 = t[E >= 0.9 * E[-1]].min() if E[-1] > 0 else np.nan
        row = {"experiment": name, "run": run}
        for k in KEYS:
            if k in x.columns:
                row[k] = f[k]
        row.update(
            E20=f["energized-mw"],
            t90=t90,
            F20=f["net-fiscal"],
            rev20=f["rev-net"],
            RI_max=x["rate-index"].max(),
            stress_peak=x["water-stress"].max(),
            hx20=f["housing-excess"],
            O_peak=x.opposition.max(),
            O20=f.opposition,
            m_min=x["permit-factor"].min(),
            pop20=f.population,
            nb20=f["net-benefit"],
            cum_nb=f["cumulative-nb"],
            cum_nb_min=cum.min(),
            payback_year=payback,
        )
        rows.append(row)
    return pd.DataFrame(rows)


def cum_nb(**kw):
    # convenience, just the year-20 cum nb for one run
    return float(rm.run(**kw).iloc[-1].cum_nb)


def root_scan(f, lo, hi, n=60):
    # coarse grid scan for sign changes then brent to nail each root
    xs = np.linspace(lo, hi, n + 1)
    ys = [f(x) for x in xs]
    roots = []
    for i in range(n):
        if np.sign(ys[i]) != np.sign(ys[i + 1]) and ys[i] != 0:
            roots.append(brentq(f, xs[i], xs[i + 1], xtol=1e-6))
    return roots, ys


def size_curves(combos):
    # cum nb vs size for each policy combo, feeds the threshold figure
    """Cumulative net benefit against size for each policy combination (reference model), for the threshold figure."""
    rows = []
    for name, kw in combos.items():
        for s in np.arange(0, 6001, 100):
            rows.append({"policy": name, "size": s, "cum_nb": cum_nb(size=s, **kw)})
    pd.DataFrame(rows).to_csv(os.path.join(EXP, "nb_vs_size_policies.csv"), index=False)


def sign_word(y):
    return "positive" if y > 0 else "negative"


def thresholds():
    rows = []
    # size thresholds under each policy combo (cum_nb(0) = 0 by construction
    # so start the scan at 50 MW)
    combos = {
        "base policy": {},
        "evaporative": {"cooling": "evap"},
        "evaporative + drought": {"cooling": "evap", "drought": True},
        "ratepayers pay": {"payer": "ratepayer"},
        "ratepayers pay + evaporative": {"payer": "ratepayer", "cooling": "evap"},
        "worst (evap, ratepayer, 100% abatement, drought)": {"cooling": "evap", "payer": "ratepayer", "abate0": 1.0,
                                                             "drought": True},
        "worst without drought": {"cooling": "evap", "payer": "ratepayer", "abate0": 1.0},
    }
    size_curves(combos)
    for name, kw in combos.items():
        roots, ys = root_scan(lambda s: cum_nb(size=s, **kw), 50, 6050)
        if roots:
            below = sign_word(ys[0])
            above = "negative" if ys[0] > 0 else "positive"
            note = f"net benefit {below} below, {above} above"
        else:
            note = f"no crossing 50-6050 MW; sign {sign_word(ys[0])} throughout"
        rows.append({"kind": "size (MW)", "condition": name, "value": roots[0] if roots else np.nan, "note": note})

    # break-even values of the params that matter most, at sail and all-4 sizes
    tab = pd.read_csv(os.path.join(DATA, "parameters.csv")).set_index("name")
    ranges = [("ql_cost", 0, 20000), ("k_prox", 0, 0.5), ("O0", 0.01, 0.9),
              ("svc_cost_per_MW", 0, 0.2), ("rev_per_MW", 0.0, 0.3), ("a_r", 0, 30)]
    for prm, lo, hi in ranges:
        for size in (SAIL, ALL4):
            # O0 needs d_open0 to move with it or baseline opposition shifts
            def f(v, prm=prm, size=size):
                o = {prm: v}
                if prm == "O0":
                    o["d_open0"] = v / (1 - v)
                return cum_nb(size=size, overrides=o)
            roots, ys = root_scan(f, lo, hi, n=40)
            if roots:
                t = tab.loc[prm]
                note = f"base value {P[prm]:g} ({t.source}); tested range {t.low:g}-{t.high:g}"
            else:
                note = f"no crossing in [{lo:g}, {hi:g}]"
            rows.append({"kind": f"parameter {prm}", "condition": f"{size:.0f} MW, base policy",
                         "value": roots[0] if roots else np.nan, "note": note})

    # policy-lever break-evens at all four campuses
    levers = [("share_ratepayer_pays", 0, 1, {"payer": "ratepayer"}), ("wi_evap", 0.0, 0.02, {"cooling": "evap"})]
    for prm, lo, hi, kw in levers:
        for size in (SAIL, ALL4):
            roots, ys = root_scan(lambda v: cum_nb(size=size, overrides={prm: v}, **kw), lo, hi, n=40)
            settings = ", ".join(f"{k}={v}" for k, v in kw.items())
            if roots:
                note = f"base value {P[prm]:g}"
            else:
                note = f"no crossing in [{lo:g}, {hi:g}]"
            rows.append({"kind": f"parameter {prm}", "condition": f"{size:.0f} MW, {settings}",
                         "value": roots[0] if roots else np.nan, "note": note})
    return pd.DataFrame(rows)


def netlogo_check(th):
    # re-run 3 thresholds inside actual netlogo to make sure cum_nb lands ~0
    picks = []
    r = th[(th.kind == "size (MW)") & (th.condition == "evaporative")]
    if r.value.notna().any():
        mw = r.value.iloc[0]
        picks.append((f"evaporative at {mw:.0f} MW", {"size-mw": mw, "cooling": '"evap"'}))
    for prm in ("ql_cost", "k_prox"):
        r = th[(th.kind == f"parameter {prm}") & th.condition.str.startswith(f"{SAIL:.0f}")]
        if r.value.notna().any():
            v = r.value.iloc[0]
            picks.append((f"{prm} = {v:.4g} at Sail", {prm.replace("_", "-").lower(): v}))
    out = []
    for label, consts in picks:
        xml = nl.experiment_xml("chk", ["ticks", "cumulative-nb"], constants=consts, steps=2000)
        d = nl.run_setup(MODEL, xml, "chk").iloc[-1]
        out.append((label, float(d["cumulative-nb"])))
    return out


def fmt(x, p=0):
    if pd.isna(x):
        return "n/a"
    return f"{x:.{p}f}"


def main():
    # summarize every experiment then compute the thresholds
    names = ["E0", "E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8", "E9", "E10"]
    S = pd.concat([summarize(n) for n in names], ignore_index=True)
    S.to_csv(os.path.join(EXP, "summary_runs.csv"), index=False)
    th = thresholds()
    th.to_csv(os.path.join(EXP, "thresholds.csv"), index=False)
    chk = netlogo_check(th)

    def g(e):
        # shorthand for grabbing one experiment
        return S[S.experiment == e]

    e1 = g("E1").iloc[0]
    e0_stress = g("E0").iloc[0].stress_peak
    L = ["# experiments/findings.md",
         "",
         "Answers to the five M&S goals, generated by `analysis/findings.py` from the NetLogo BehaviorSpace results "
         "(`experiments/E*_results.csv`, per-run summary in `summary_runs.csv`) and the thresholds in `thresholds.csv`. "
         "Net benefit is dollars per household relative to the no-data-center baseline "
         "(definition in `docs/decisions.md`, D4); "
         "cumulative values are 20-year undiscounted sums. "
         "All results are conditional on the ASSUMPTION parameters in `data/parameters.csv`.",
         "",
         "## Base case (E1, Project Sail, 900 MW)",
         "",
         f"- 90% of 900 MW energized by year {e1.t90:.2f}; {e1.E20:.0f} MW at year 20.",
         f"- Net data center revenue {e1.rev20:.1f} $M/yr at year 20; cumulative net fiscal impact {e1.F20:.0f} $M.",
         f"- Electricity rate index peaks at {e1.RI_max:.4f} (data centers pay); peak water stress "
         f"{e1.stress_peak:.3f} (baseline {e0_stress:.3f}); housing cost {100 * e1.hx20:.1f}% above baseline at year 20.",
         f"- Opposition peaks at {e1.O_peak:.2f} during construction and settles to {e1.O20:.2f} (initial 0.40); "
         f"permitting factor falls to {e1.m_min:.2f}.",
         f"- Cumulative net benefit {e1.cum_nb:.0f} $/household (low point {e1.cum_nb_min:.0f} during build-out; "
         f"positive for good from year {e1.payback_year:.1f}); {e1.nb20:.0f} $/household/yr at year 20.",
         ""]

    # Goal 1
    e2 = g("E2").sort_values("size-mw")
    nz = e2[e2["size-mw"] > 0]

    # slope per 1000 MW for each output, for the "scales linearly" claim
    def sl(col):
        return np.polyfit(nz["size-mw"] / 1000, nz[col], 1)[0]

    L += ["## Goal 1: effect of build-out size and speed", "", "Size (E2, t-sign = 5):", "",
          "| Size (MW) | 90% energized (yr) | rate index max | peak water stress | housing excess yr 20 "
          "| net fiscal yr 20 ($M) | peak opposition | cum. net benefit ($/hh) |",
          "|---|---|---|---|---|---|---|---|"]
    for _, r in e2.iterrows():
        L.append(f"| {r['size-mw']:.0f} | {fmt(r.t90, 2)} | {r.RI_max:.4f} | {r.stress_peak:.3f} | "
                 f"{100 * r.hx20:.1f}% | {r.F20:.0f} | {r.O_peak:.2f} | {r.cum_nb:.0f} |")
    L += ["",
          f"- Per 1,000 MW (linear fit, closed-loop, data centers pay): rate index +{sl('RI_max'):.4f}, "
          f"peak water stress +{sl('stress_peak'):.4f}, housing excess +{100 * sl('hx20'):.2f} points, "
          f"net fiscal +{sl('F20'):.0f} $M, cumulative net benefit +{sl('cum_nb'):.0f} $/household.",
          "- With closed-loop cooling and data centers paying for grid upgrades, rate and water effects are small "
          "at every size; finances and housing scale almost linearly.",
          "",
          "Speed (E3, 900 MW):",
          "",
          "| t-sign (yr) | 90% energized (yr) | MW at yr 20 | net fiscal yr 20 ($M) | peak opposition "
          "| cum. net benefit ($/hh) |",
          "|---|---|---|---|---|---|"]
    for _, r in g("E3").iterrows():
        L.append(f"| {r['t-sign']:g} | {fmt(r.t90, 2)} | {r.E20:.0f} | {r.F20:.0f} | {r.O_peak:.2f} | {r.cum_nb:.0f} |")
    e4 = g("E4")
    best = e4.loc[e4.cum_nb.idxmax()]
    slow = e4[e4["t-sign"] == 20]
    unbuilt = 100 * (1 - (slow.E20 / slow["size-mw"]))
    L += ["",
          "- Faster contracting raises peak opposition but brings revenue sooner. "
          "Over the E4 grid (7 sizes x 7 speeds) cumulative net benefit is positive "
          f"in all {len(e4)} cells (min {e4.cum_nb.min():.0f}, max {e4.cum_nb.max():.0f} $/household); "
          "for each size it peaks at t-sign 3-7.5 years; "
          f"the overall maximum is {best['size-mw']:.0f} MW at t-sign {best['t-sign']:g}. "
          f"Slow build-outs (t-sign 20) leave {unbuilt.min():.0f}-{unbuilt.max():.0f}% of capacity unbuilt at year 20.",
          ""]

    # Goal 2
    L += ["## Goal 2: when is development a net benefit or a net cost?", "",
          "Thresholds where 20-year cumulative net benefit crosses zero "
          "(Brent root on the reference model; NetLogo confirms below):",
          "",
          "| Threshold | Condition | Break-even value | Note |",
          "|---|---|---|---|"]
    for _, r in th.iterrows():
        value = f"{r.value:.4g}" if pd.notna(r.value) else "none"
        L.append(f"| {r.kind} | {r.condition} | {value} | {r.note} |")
    checks = "; ".join(f"{label} -> {v:.2f}" for label, v in chk)
    L += ["", f"NetLogo check at the thresholds (cumulative net benefit should be about 0 $/household): {checks}.", ""]
    sz = th[th.kind == "size (MW)"].set_index("condition")

    def size_at(cond):
        return fmt(sz.loc[cond].value)

    L += ["Reading:",
          "- Under base assumptions there is no size threshold: every term scales roughly with MW, so net benefit "
          "is positive at every size with closed-loop cooling and data-center-paid grid upgrades. "
          "Size changes the magnitude, not the sign.",
          f"- Evaporative cooling creates a real size threshold ({size_at('evaporative')} MW; "
          f"{size_at('evaporative + drought')} MW with a drought): above it, water stress exceeds 1 and "
          "shortage costs and opposition outweigh tax revenue.",
          f"- Socializing grid costs on ratepayers gives a threshold of {size_at('ratepayers pay')} MW; "
          f"with evaporative cooling as well, {size_at('ratepayers pay + evaporative')} MW; "
          "the worst policy combination is a net cost above "
          f"{size_at('worst (evap, ratepayer, 100% abatement, drought)')} MW "
          f"({size_at('worst without drought')} MW without drought).",
          "- The judgement parameters decide the sign at any size: see the ql_cost, k_prox and O0 break-evens above. "
          "They sit inside their plausible ranges, so the honest answer is that Sail is a modest net benefit only "
          "if its quality-of-life and housing costs are at or below the assumed values.",
          ""]

    # Goal 3
    e5, e6, e7, e8 = g("E5"), g("E6"), g("E7"), g("E8")
    L += ["## Goal 3: policy comparisons", "",
          "| Experiment | Setting | Size (MW) | peak water stress | rate index max | net fiscal yr 20 ($M) "
          "| peak opposition | cum. net benefit ($/hh) |",
          "|---|---|---|---|---|---|---|---|"]

    def policy_row(label, setting, r):
        return (f"| {label} | {setting} | {r['size-mw']:.0f} | {r.stress_peak:.3f} | {r.RI_max:.4f} | "
                f"{r.F20:.0f} | {r.O_peak:.2f} | {r.cum_nb:.0f} |")

    for _, r in e5.iterrows():
        drought = "on" if r["drought?"] else "off"
        L.append(policy_row("E5 cooling", f"{r.cooling}, drought {drought}", r))
    for _, r in e6.iterrows():
        L.append(policy_row("E6 payer", r.payer, r))
    for _, r in e7.iterrows():
        L.append(policy_row("E7 abatement", f"abate0 = {r.abate0:g}", r))
    for _, r in e8.iterrows():
        L.append(policy_row("E8 combination", r.case, r))

    def a(s, v):
        return e7[(e7["size-mw"] == s) & (e7.abate0 == v)].iloc[0]

    def w(c, s):
        return e8[(e8.case == c) & (e8["size-mw"] == s)].iloc[0]

    def e5_run(size, cooling, drought):
        return e5[(e5["size-mw"] == size) & (e5.cooling == cooling) & (e5["drought?"] == drought)].iloc[0]

    def e6_run(size, payer):
        return e6[(e6["size-mw"] == size) & (e6.payer == payer)].iloc[0]

    # helper grabs for the policy bullets below
    big_closed = e5_run(ALL4, "closed", False)
    big_evap = e5_run(ALL4, "evap", False)
    big_evap_dry = e5_run(ALL4, "evap", True)
    sail_cost = e5_run(SAIL, "closed", False).cum_nb - e5_run(SAIL, "evap", False).cum_nb
    sail_rp = e6_run(SAIL, "ratepayer")
    big_rp = e6_run(ALL4, "ratepayer")
    sail_drop = e6_run(SAIL, "dc").cum_nb - sail_rp.cum_nb
    big_drop = e6_run(ALL4, "dc").cum_nb - big_rp.cum_nb
    sail_step = (a(SAIL, 0).cum_nb - a(SAIL, 1).cum_nb) / 4
    big_step = (a(ALL4, 0).cum_nb - a(ALL4, 1).cum_nb) / 4
    L += ["",
          f"- Cooling matters most at large size: evaporative cooling at {ALL4:.0f} MW lifts peak water stress "
          f"from {big_closed.stress_peak:.2f} to {big_evap.stress_peak:.2f} ({big_evap_dry.stress_peak:.2f} with drought) "
          f"and turns net benefit from {big_closed.cum_nb:.0f} to {big_evap.cum_nb:.0f} $/household. "
          f"At Sail's size it lowers net benefit by {sail_cost:.0f} $/household but stays positive.",
          f"- Grid payer: socializing upgrades raises the rate index to {sail_rp.RI_max:.4f} at Sail and "
          f"{big_rp.RI_max:.4f} at {ALL4:.0f} MW and cuts cumulative net benefit by {sail_drop:.0f} and "
          f"{big_drop:.0f} $/household.",
          f"- Abatement: each 25 points of initial abatement costs about {sail_step:.0f} $/household at Sail "
          f"(from {a(SAIL, 0).cum_nb:.0f} with none to {a(SAIL, 1).cum_nb:.0f} with 100%) and about "
          f"{big_step:.0f} at {ALL4:.0f} MW; abatement never flips the sign on its own.",
          f"- Combinations (E8): the best combination gives {w('best', SAIL).cum_nb:.0f} (Sail) and "
          f"{w('best', ALL4).cum_nb:.0f} ({ALL4:.0f} MW) $/household; the worst gives "
          f"{w('worst', SAIL).cum_nb:.0f} and {w('worst', ALL4).cum_nb:.0f}. "
          "Sail under the worst combination is a net cost; drought alone has little effect with closed-loop cooling.",
          ""]

    # Goal 4
    e9 = g("E9")
    # split feedback-on vs off, keyed by (size, t-sign)
    links = e9["links-on?"].astype(bool)
    on = e9[links].set_index(["size-mw", "t-sign"])
    off = e9[~links].set_index(["size-mw", "t-sign"])
    L += ["## Goal 4: how much does cross-sector feedback matter? (E9)", "",
          "| Size (MW) | t-sign | 90% energized on / off (yr) | min permit factor | net fiscal yr 20 on / off ($M) "
          "| cum. NB on / off ($/hh) | difference |",
          "|---|---|---|---|---|---|---|"]
    for k in on.index:
        r_on = on.loc[k]
        r_off = off.loc[k]
        L.append(f"| {k[0]:.0f} | {k[1]:g} | {fmt(r_on.t90, 2)} / {fmt(r_off.t90, 2)} | {r_on.m_min:.2f} | "
                 f"{r_on.F20:.0f} / {r_off.F20:.0f} | {r_on.cum_nb:.0f} / {r_off.cum_nb:.0f} | "
                 f"{r_on.cum_nb - r_off.cum_nb:+.0f} |")
    # how much later does 90% energization land, and how much fiscal impact is lost
    dt90 = on.t90 - off.t90
    dF = (off.F20 - on.F20) / off.F20
    worst_size, worst_ts = on.m_min.idxmin()
    sizes = np.array([i[0] for i in on.index])
    reached = 100 * (on.E20 / sizes).min()
    L += ["",
          f"- With feedback on, opposition delays 90% energization by {dt90.min():.2f} to {dt90.max():.2f} years "
          f"and lowers year-20 net fiscal impact by {100 * dF.min():.1f}% to {100 * dF.max():.1f}%. "
          "The effect grows with size and with slower contracting (longer construction keeps opposition high).",
          f"- Opposition slows but never stalls build-out in these runs: the lowest permitting factor is "
          f"{on.m_min.min():.2f} ({worst_size:.0f} MW, t-sign {worst_ts:g}), and every run reaches at least "
          f"{reached:.0f}% of its target by year 20. "
          f"A stall (permit factor 0) needs opposition above 1/s_perm = {1 / P['s_perm']:.2f}, "
          "which only the forced-opposition extreme test reaches; "
          f"the closest policy case is the worst combination at {ALL4:.0f} MW, "
          f"where the permit factor falls to {w('worst', ALL4).m_min:.2f}.",
          f"- The relief loop (R1) pulls opposition below its starting value at large sizes "
          f"(year-20 opposition {on.loc[(ALL4, 5)].O20:.2f} at {ALL4:.0f} MW), "
          "which is why bigger campuses can face less opposition after construction ends.",
          ""]

    # Goal 5
    L += ["## Goal 5: validation", "",
          "See `experiments/validation_log.md`: units audit clean; 10/10 extreme-condition tests pass in NetLogo; "
          "year-20 outputs change by at most 0.40% from dt 0.125 to 0.0625; "
          "model revenue share (4.8% of the county budget at year 10, 7.8% at year 20) sits inside "
          "Douglas County's observed 3-8%; closed-loop and evaporative water shares bracket Newton County's 10%; "
          "sensitivity ranks k_prox, ql_cost, rev_per_MW and O0 as the most influential parameters; "
          "net benefit is positive in about half of a Latin hypercube over the top ASSUMPTION parameters.",
          ""]

    # E10 section, which sizes stay positive at each param level
    e10 = g("E10")
    L += ["## E10: sign of net benefit by size for the top ASSUMPTION parameters", "",
          f"| Parameter | Level (value) | sizes with positive cum. NB | cum. NB at Sail | cum. NB at {ALL4:.0f} MW |",
          "|---|---|---|---|---|"]
    for (prm, lev), x in e10.groupby(["param", "level"]):
        x = x[x["size-mw"] > 0]  # drop the size=0 rows, nb is 0 there by definition
        pos = x[x.cum_nb > 0]["size-mw"]
        if len(pos) == len(x):
            span = "all"
        elif len(pos) == 0:
            span = "none"
        else:
            span = f"{pos.min():.0f}-{pos.max():.0f} MW"
        at_sail = x[x["size-mw"] == SAIL].cum_nb.iloc[0]
        at_all4 = x[x["size-mw"] == ALL4].cum_nb.iloc[0]
        L.append(f"| {prm} | {lev} ({x.param_value.iloc[0]:g}) | {span} | {at_sail:.0f} | {at_all4:.0f} |")
    L += ["",
          "- At low or base values of each parameter net benefit is positive at every size; at the high value of "
          "k_prox, ql_cost or O0 it is negative at every size. svc_cost_per_MW at its high value makes small "
          "campuses a slight net cost and large ones a slight benefit. "
          "So the sign is set by the per-MW valuation of local costs, not by campus size."]
    # write the whole markdown file and print it so you see it in the console too
    with open(os.path.join(EXP, "findings.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

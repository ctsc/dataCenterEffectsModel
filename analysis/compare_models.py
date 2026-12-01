# compare the netlogo model against the python reference model, plan 4.1-4.2
# runs scenarios headless thru netlogo and thru reference_model.py and diffs
# every stock at year 20 (plus the whole series for the first scenario).
# pass bar is all stock diffs under 1%
# usage: python analysis/compare_models.py [--model model/DataCenterSD.nlogox]
import argparse
import sys

import numpy as np
import pandas as pd

import nl
import reference_model as rm
from paths import MODEL

# map the netlogo var names to the python ones so we can diff em
STOCKS = {
    "energized-mw": "E",
    "grid-mw": "G",
    "contracted-mw": "C",
    "water-capacity": "W",
    "net-fiscal": "F",
    "population": "P",
    "opposition": "O",
    "cumulative-nb": "cum_nb",
}
CONV = {
    "water-stress": "water_stress",
    "rate-index": "RI",
    "housing-index": "H",
    "permit-factor": "m",
    "net-benefit": "nb",
    "rev-net": "rev_net",
}

p = rm.load_params()
ALL4 = rm.scenario_sizes(p)["sail+bridgeport+pegasus+peach"]
# the test scenarios, covers base + all the policy switches + the big 4 campus case
SCENARIOS = {
    "base": {},
    "links_off": {"links_on": False},
    "evap_drought": {"cooling": "evap", "drought": True},
    "ratepayer": {"payer": "ratepayer"},
    "abate1": {"abate0": 1.0},
    "big_fast": {"size": ALL4, "t_sign": 3.0},
    "big_ratepayer_evap": {"size": ALL4, "payer": "ratepayer", "cooling": "evap", "drought": True},
    "zero": {"size": 0.0},
}


def to_constants(kw):
    # turn python kwargs into netlogo global names, strings need quotes in the xml
    c = {}
    if "size" in kw:
        c["size-mw"] = kw["size"]
    if "t_sign" in kw:
        c["t-sign"] = kw["t_sign"]
    if "cooling" in kw:
        c["cooling"] = f'"{kw["cooling"]}"'
    if "payer" in kw:
        c["payer"] = f'"{kw["payer"]}"'
    if "abate0" in kw:
        c["abate0"] = kw["abate0"]
    if "drought" in kw:
        c["drought?"] = "true" if kw["drought"] else "false"
    if "links_on" in kw:
        c["links-on?"] = "true" if kw["links_on"] else "false"
    return c


def run_netlogo(model, name, consts, every_step=False):
    # metrics list, converters only get pulled when we want the full series
    metrics = ["ticks"] + list(STOCKS)
    if every_step:
        metrics += list(CONV)
    xml = nl.experiment_xml(name, metrics, constants=consts, every_step=every_step)
    return nl.run_setup(model, xml, name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=MODEL)
    args = ap.parse_args()
    worst = 0.0
    rows = []
    for name, kw in SCENARIOS.items():
        # grab the last timestep from both models and diff each stock
        net = run_netlogo(args.model, name, to_constants(kw)).iloc[-1]
        ref = rm.run(**kw).iloc[-1]
        for k, v in STOCKS.items():
            r = float(ref[v])
            n = float(net[k])
            # relative diff, absolute when the reference is basically zero
            if abs(r) > 1e-6:
                rel = abs(n - r) / max(abs(r), 1e-9)
            else:
                rel = abs(n - r)
            worst = max(worst, rel)
            rows.append((name, k, r, n, rel))
    df = pd.DataFrame(rows, columns=["scenario", "stock", "reference", "netlogo", "rel_diff"])
    pd.set_option("display.width", 160)
    print(df.round(6).to_string(index=False))
    print(f"\nworst relative difference over all stocks and scenarios: {worst:.3e}")

    # time-series check for the base scenario, compare every recorded step
    net = run_netlogo(args.model, "ts", {}, every_step=True)
    ref = rm.run()
    if len(net) == len(ref):
        net = net.iloc[1:].reset_index(drop=True)
    n = min(len(net), len(ref))
    print(f"time series rows: netlogo={len(net)} reference={len(ref)}")
    for k, v in {**STOCKS, **CONV}.items():
        x = net[k].to_numpy(float)[-n:]
        y = ref[v].to_numpy(float)[-n:]
        # normalize by the biggest value in the series so small stocks arent noisy
        scale = max(np.abs(y).max(), 1e-9)
        print(f"  series {k:<16} max abs diff / scale = {np.abs(x - y).max() / scale:.2e}")
    ok = worst < 0.01
    print("PASS (<1%)" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

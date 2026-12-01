# Helloooooooooooooooooooooooooooooooooooooooooo, if you're reading this then congrats, you have found my secret message :)
# This is the file that Claude updated for netlogo visual updates and model structure, I had written it by hand originally but claude reformated to make it look much better visually
# generates model/DataCenterSD.nlogox (the NetLogo 7 system dynamics modeler
# file) from the equations in this script. every constant comes from parameters.csv and
# becomes an interface slider so behaviorspace can vary em. the equations
# mirror analysis/reference_model.py one to one.
# usage: python model/build_nlogox.py [--dt 0.125] [--out model/DataCenterSD.nlogox]
import argparse
import math
import os
import re
import xml.sax.saxutils as xs

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
# grab the shape defs outta a stock netlogo model, we only need those
NETLOGO_HOME = os.environ.get("NETLOGO_HOME", "C:/dev/nl704")
TEMPLATE = os.path.join(NETLOGO_HOME, "models", "Sample Models", "System Dynamics",
                        "Logistic Growth.nlogox")  # for shape definitions only

# params that dont get sliders, the structure handles em directly
NOT_SLIDERS = {"dt", "horizon", "E0", "G0", "C0", "F0"}
# string globals that show up as choosers instead of sliders
CHOOSERS = {"cooling": ["closed", "evap"], "payer": ["dc", "ratepayer"]}


def hy(name):
    # python names use _ but netlogo globals use -
    return name.replace("_", "-")


# the 8 stocks, tuples are (name, initial expr, allowNegative, x, y) for layout
STOCKS = [
    ("contracted-mw", "0", False, 130, 60),
    ("grid-mw", "0", False, 430, 60),
    ("energized-mw", "0", False, 730, 60),
    ("water-capacity", "w0", False, 130, 380),
    ("net-fiscal", "0", True, 130, 580),
    ("population", "p0", False, 1270, 300),
    ("opposition", "o0", False, 1270, 540),
    ("cumulative-nb", "0", True, 130, 790),
]

# the flows between stocks, (name, formula, target stock, bivalent). formulas
# are in netlogo's own expression syntax (mx/mn = max/min, ifelse-value)
RATES = [
    ("sign-rate", "mn (size-mw / t-sign * permit-factor) ((mx 0 (size-mw - contracted-mw)) / dt-step)", "contracted-mw", False),
    ("grid-build", "(contracted-mw - grid-mw) / d-grid", "grid-mw", False),
    ("energize", "energize-rate", "energized-mw", False),
    ("water-expansion", "ifelse-value (stress-struct > ws-trigger and water-capacity < water-cap) "
                        "[(mn (mx 0 (water-target - water-capacity)) (water-cap - water-capacity)) / d-water] [0]",
     "water-capacity", False),
    ("fiscal-flow", "rev-net - relief-cash - cost-svc - cost-pop", "net-fiscal", True),
    ("pop-growth", "population * g-pop * (mx 0 (1 - s-hm * housing-excess)) + persons-per-mw * energize-rate",
     "population", False),
    ("opp-flow", "(opp-target - opposition) / tau-o", "opposition", True),
    ("nb-flow", "net-benefit", "cumulative-nb", True),
]

# converters, name -> (formula, x, y). these are the auxiliaries, computed
# every tick before the stocks update
CONVERTERS = [
    # layout: electricity rows y 60-270, water y 380-470, finance y 580-660, population/opposition x >= 1100,
    # net benefit y 790-880 (columns 170 px apart so labels do not overlap in the SD Modeler)
    ("time-year", "ticks", 1100, 60),
    ("p-base", "p0 * (1 + g-pop * dt-step) ^ (time-year / dt-step)", 1270, 60),
    ("h-ref", "(p-base / p0) ^ hou-elast", 1440, 60),
    ("construction-gw", "(contracted-mw - energized-mw) / 1000", 400, 190),
    ("permit-factor", "ifelse-value links-on? [clip ((1 - s-perm * opposition) / (1 - s-perm * o0)) 0 m-max] [1]", 60, 190),
    ("energize-rate", "(grid-mw - energized-mw) / tau-energize", 910, 190),
    ("wi", "ifelse-value (cooling = \"evap\") [wi-evap] [wi-closed]", 570, 380),
    ("ratepayer-share", "ifelse-value (payer = \"ratepayer\") [share-ratepayer-pays] [share-dc-pays]", 230, 270),
    ("capex-annual", "grid-mw * cost-per-mw * carry-charge", 400, 270),
    ("rate-index", "1 + ratepayer-share * capex-annual / resid-rev-base", 570, 270),
    ("water-demand-base", "water-base0 * population / p0", 740, 380),
    ("water-demand", "water-demand-base + energized-mw * wi", 910, 380),
    ("drought-on", "ifelse-value (drought? and time-year >= drought-start and time-year < drought-start + drought-duration) [1] [0]", 60, 470),
    ("effective-capacity", "water-capacity * (1 - drought-severity * drought-on)", 230, 470),
    ("water-stress", "water-demand / effective-capacity", 400, 470),
    ("stress-struct", "water-demand / water-capacity", 570, 470),
    ("water-target", "water-demand / ws-target", 740, 470),
    ("housing-index", "(population / p0) ^ hou-elast * (1 + k-prox * energized-mw / 1000)", 1100, 190),
    ("housing-excess", "housing-index / h-ref - 1", 1270, 190),
    ("persons-per-mw", "jobs-per-mw * (1 + job-multiplier) * newhh-per-job * hh-size", 1440, 190),
    ("abatement", "abate0 * (mx 0 (1 - time-year / t-abate))", 400, 580),
    ("rev-net", "rev-per-mw * energized-mw * (1 - abatement)", 570, 580),
    ("relief-cash", "relief-share * rev-net", 740, 580),
    ("relief-index", "relief-cash / levy-base", 910, 580),
    ("cost-svc", "svc-cost-per-mw * energized-mw", 400, 660),
    ("pop-dc", "population - p-base", 570, 660),
    ("cost-pop", "percap-cost * pop-dc / 1000000", 740, 660),
    ("opp-driver", "d-open0 + a-c * construction-gw + a-w * (mx 0 (water-stress - ws-opp)) + a-e * (rate-index - 1) / 0.1 "
                   "+ a-h * housing-excess - a-r * relief-index", 1100, 660),
    ("opp-target", "(mx 0 opp-driver) / (1 + (mx 0 opp-driver))", 1270, 660),
    ("households", "population / hh-size", 1440, 330),
    ("fiscal-hh", "1000000 * (rev-net - cost-svc - cost-pop) / households", 400, 790),
    ("elec-hh", "(rate-index - 1) * elec-price / 100 * hh-kwh", 570, 790),
    ("house-hh", "housing-excess * house-cost-base", 740, 790),
    ("stress-base-eff", "water-base0 * p-base / p0 / (w0 * (1 - drought-severity * drought-on))", 910, 880),
    ("water-hh", "shortage-cost * ((mx 0 (water-stress - 1)) - (mx 0 (stress-base-eff - 1)))", 910, 790),
    ("ql-hh", "ql-cost * (energized-mw / 1000) * opposition", 1100, 790),
    ("net-benefit", "fiscal-hh - elec-hh - house-hh - water-hh - ql-hh", 230, 880),
]

# little netlogo procedures we need, mx/mn helpers + the preset buttons
HELPERS = """to-report mx [a b]
  report ifelse-value (a > b) [a] [b]
end

to-report mn [a b]
  report ifelse-value (a < b) [a] [b]
end

to-report clip [x lo hi]
  report mx lo (mn x hi)
end

to presets-sail
  set size-mw size-sail
end

to presets-sail-bridgeport-pegasus
  set size-mw size-sail + size-bridgeport + size-pegasus
end

to presets-all-four
  set size-mw size-sail + size-bridgeport + size-pegasus + size-peach
end
"""

INFO = """## WHAT IS IT?

A system dynamics model of how data center development affects Coweta County, Georgia over 20 years (CSC8840 final project, Option 2). The base case is Project Sail (900 MW, nine buildings, closed-loop cooling). Four linked sectors: electricity and grid, water, county finances, and population / housing / community opposition.

## HOW IT WORKS

Stocks: contracted-mw (supporting stock), grid-mw, energized-mw, water-capacity, net-fiscal, population, opposition (plus an accounting stock, cumulative-nb).
Loops: R1 (tax revenue funds property tax relief, lowering opposition and speeding build-out), B1 (grid capacity follows contracted load after a delay and caps energization), B2 (water stress triggers supply expansion after a delay), B3 (construction disruption, water stress, rates and housing raise opposition, which slows permitting).
Time unit is one year; dt is set when the model is generated (default 0.125). Equations are in model/build_nlogox.py (mirrored in analysis/reference_model.py); every constant is a slider whose default is in data/parameters.csv with its source or ASSUMPTION label.

## HOW TO USE IT

1. Choose scenario controls on the left: size-mw (or press a preset button), t-sign (speed), cooling, payer, abate0 (abatement level), drought?, and links-on? (opposition feedback).
2. Press setup, then go (stops at year 20).
3. Watch the plots and monitors. net-benefit is dollars per household per year relative to the no-data-center baseline, and cumulative-nb is its running total.

## THINGS TO TRY

- Compare links-on? on and off for a 3500 MW campus with t-sign = 3.
- Set cooling = evap with drought? on and compare water-stress.
- Set payer = ratepayer and watch rate-index.
- Set abate0 to 0 and to 1 and watch net-fiscal.

## CREDITS AND REFERENCES

Parameters come from public data listed in data/sources.md (Project Sail fiscal impact analysis by Economic Impact Group, Chattahoochee Riverkeeper fact sheets, Census, EPD permit notices, LBNL 2024 report). Parameters without public data are labeled ASSUMPTION and tested in the sensitivity analysis. Generated by model/build_nlogox.py. Built with AI assistance (see the project report's disclosure).
"""


def slider_xml(name, default, low, high, x, y, step=None, width=200, label=None):
    # pick sane slider bounds (always include the default) then a step size
    # thats a round power of ten so the number stays short
    lo = min(low, default)
    hi = max(high, default)
    if 0 <= lo < abs(hi):
        lo = 0
    hi = hi * 2 if hi > 0 else 1
    if step is None:  # a round power of ten so the slider shows a short number (e.g. 0.001, not 0.000110...)
        step = 10.0 ** math.floor(math.log10(max((hi - lo) / 1000.0, 1e-9)))
        if default:
            step = min(step, 10.0 ** math.floor(math.log10(abs(default)) - 2))
    return raw_slider(x, y, width, label or name, name, lo, hi, step, default)


def plot_xml(x, y, w, h, title, pens, ytitle=""):
    # emit one <plot> widget, pens is a list of (legend, color, expr) triples
    out = [f'    <plot x="{x}" autoPlotX="true" yMax="1.0" autoPlotY="true" yAxis="{ytitle}" y="{y}" xMin="0.0" '
           f'height="{h}" legend="true" xMax="20.0" yMin="0.0" width="{w}" xAxis="year" display="{title}">',
           "      <setup></setup>",
           "      <update></update>"]
    for name, color, expr in pens:
        out.append(f'      <pen interval="1.0" mode="0" display="{name}" color="{color}" legend="true">\n'
                   "        <setup></setup>\n"
                   f"        <update>plotxy ticks {expr}</update>\n"
                   "      </pen>")
    out.append("    </plot>")
    return "\n".join(out)


# ---- interface layout ------------------------------------------------------------------------------------
def argb(h):
    # hex color -> signed argb int the way netlogo wants it
    v = int(h.lstrip("#"), 16) | 0xFF000000
    return v - (1 << 32) if v >= 1 << 31 else v


NAVY, BLUE, TEAL, SLATE, PALE = "1F3A5F", "2F6EA5", "2A7F78", "5B7083", "EAF1F8"


def note_xml(x, y, w, h, text, size=11, bg=None, fg="000000"):
    # a text box widget, bg=None means transparent
    if bg:
        b, f = argb(bg), argb(fg)
        colors = f'backgroundLight="{b}" backgroundDark="{b}" textColorLight="{f}" textColorDark="{f}"'
    else:
        colors = 'backgroundLight="0" backgroundDark="0" textColorLight="-16777216" textColorDark="-1"'
    return (f'    <note x="{x}" y="{y}" width="{w}" height="{h}" fontSize="{size}" markdown="false" {colors}>'
            f"{xs.escape(text)}</note>")


def header(x, y, w, text, h=24, bg=BLUE, size=12):
    # section header, white text on a colored bar
    return note_xml(x, y, w, h, text, size=size, bg=bg, fg="FFFFFF")


def raw_slider(x, y, w, label, var, lo, hi, step, default):
    step, hi, lo, default = repr(float(step)), repr(float(hi)), repr(float(lo)), repr(float(default))
    return (f'    <slider x="{x}" step="{step}" y="{y}" max="{hi}" width="{w}" display="{xs.escape(label)}" '
            f'height="45" min="{lo}" direction="Horizontal" default="{default}" variable="{var}"></slider>')


def button_xml(x, y, w, h, label, cmd, forever=False):
    display = f' display="{xs.escape(label)}"' if label else ""
    fv = str(forever).lower()
    return (f'    <button x="{x}" y="{y}" height="{h}" disableUntilTicks="{fv}" forever="{fv}" kind="Observer" '
            f'width="{w}"{display}>{cmd}</button>')


def monitor_xml(x, y, w, h, label, expr, size=11, precision=2):
    return (f'    <monitor x="{x}" precision="{precision}" y="{y}" height="{h}" fontSize="{size}" width="{w}" '
            f'display="{xs.escape(label)}">{expr}</monitor>')


# advanced parameter groups, every csv name has to show up exactly once,
# layout_widgets asserts this at the end
ADV_COLUMNS = [
    [("CAMPUS SIZES (MW)", ["size_sail", "size_bridgeport", "size_pegasus", "size_peach"]),
     ("COUNTY FINANCES", ["rev_per_MW", "county_share", "T_abate", "svc_cost_per_MW", "percap_cost", "relief_share", "levy_base"])],
    [("ELECTRICITY AND GRID", ["D_grid", "tau_energize", "cost_per_MW", "carry_charge", "resid_rev_base", "share_dc_pays",
                               "share_ratepayer_pays", "elec_price", "hh_kwh"]),
     ("HOUSEHOLD COST VALUATION", ["house_cost_base", "shortage_cost", "ql_cost"])],
    [("WATER AND DROUGHT", ["W0", "water_base0", "water_cap", "wi_closed", "wi_evap", "ws_trigger", "ws_target", "D_water",
                            "drought_start", "drought_duration", "drought_severity"])],
    [("POPULATION AND HOUSING", ["P0", "g_pop", "hh_size", "jobs_per_MW", "job_multiplier", "newhh_per_job", "hou_elast", "k_prox", "s_hm"])],
    [("OPPOSITION AND PERMITTING", ["O0", "d_open0", "a_c", "a_w", "a_e", "a_h", "a_r", "ws_opp", "tau_O", "s_perm", "m_max"])],
]

PLOT_TITLES = {
    "load": "Power: MW signed, on the grid, and running",
    "water": "Water: demand / supply (above 1 = shortage)",
    "fiscal": "County budget: running total of tax gain minus costs, $ millions",
    "prices": "Prices: electric rate and housing cost (1.0 = no change)",
    "opp": "Community: opposition (0-1) and permit speed (1.0 = normal)",
    "benefit": "Bottom line: yearly gain or loss per household, $ per year",
}

# plain-English slider labels for the advanced parameters (keys are the csv names)
LABELS = {
    "size_sail": "Project Sail size (MW)", "size_bridgeport": "Bridgeport size (MW)",
    "size_pegasus": "Pegasus size (MW)", "size_peach": "Peach size (MW)",
    "rev_per_MW": "Tax revenue per MW ($M/yr)", "county_share": "County's share of tax (0-1)",
    "T_abate": "Years until tax break ends", "svc_cost_per_MW": "County service cost/MW ($M/yr)",
    "percap_cost": "Cost per new resident ($/yr)", "relief_share": "Share of tax given as relief",
    "levy_base": "Current property tax levy ($M)",
    "D_grid": "Years to build grid capacity", "tau_energize": "Years to switch on power",
    "cost_per_MW": "Grid cost per MW ($M)", "carry_charge": "Yearly charge on grid cost",
    "resid_rev_base": "Home electric revenue ($M/yr)", "share_dc_pays": "Home share if data center pays",
    "share_ratepayer_pays": "Home share if homes pay", "elec_price": "Home electric price (cents/kWh)",
    "hh_kwh": "Home electricity use (kWh/yr)",
    "house_cost_base": "Yearly housing cost ($/home)", "shortage_cost": "Water shortage cost ($/home)",
    "ql_cost": "Noise/rural-feel cost ($/home)",
    "W0": "Water supply today (MGD)", "water_base0": "County water use today (MGD)",
    "water_cap": "Max water permit (MGD)", "wi_closed": "Water use per MW, closed (MGD)",
    "wi_evap": "Water use per MW, evap (MGD)", "ws_trigger": "Stress that triggers expansion",
    "ws_target": "Stress utility plans for", "D_water": "Years to add water supply",
    "drought_start": "Drought starts (year)", "drought_duration": "Drought length (years)",
    "drought_severity": "Water lost in drought (0-1)",
    "P0": "Population today (people)", "g_pop": "Normal growth per year",
    "hh_size": "People per household", "jobs_per_MW": "Jobs per MW",
    "job_multiplier": "Extra jobs per direct job", "newhh_per_job": "New households per job",
    "hou_elast": "Housing cost vs. population", "k_prox": "Housing cost rise per GW",
    "s_hm": "Move-ins vs. housing cost",
    "O0": "Opposition today (0-1)", "d_open0": "Starting opposition pressure",
    "a_c": "Pressure: construction per GW", "a_w": "Pressure: water stress",
    "a_e": "Pressure: higher electric rates", "a_h": "Pressure: higher housing cost",
    "a_r": "Relief that eases opposition", "ws_opp": "Water stress people tolerate",
    "tau_O": "Years for opinion to shift", "s_perm": "Opposition slows permits by",
    "m_max": "Max permit speed-up",
}
STAR = "★ "
DATA_SOURCE = re.compile(r"^(proposal / )?S\d")  # csv source column cites a public source (S-number)


def starred(P, name):
    return bool(DATA_SOURCE.match(str(P[name]["source"])))


def label_xml(x, y, w, text, h=18):
    # plain-English caption placed above a control (sliders/choosers/switches must keep their variable name)
    return (f'    <note x="{x}" y="{y}" width="{w}" height="{h}" fontSize="11" markdown="false" '
            f'backgroundLight="0" backgroundDark="0" textColorLight="{argb(NAVY)}" textColorDark="{argb("BFD7EE")}">'
            f"{xs.escape(text)}</note>")


def layout_widgets(P, slider_params):
    w = []
    LX, LW = 10, 230           # left control panel
    CX, CW = 250, 1010         # results area
    # ---- banner ----
    w.append(header(10, 10, 1250, "COWETA COUNTY DATA CENTERS: 20-YEAR IMPACT MODEL   (system dynamics; 1 tick = 1 year)",
                    h=32, bg=NAVY, size=16))
    # ---- left: 1 scenario, 2 settings, 3 run ----
    w.append(header(LX, 50, LW, "1   PICK A SCENARIO", bg=BLUE))
    w.append(button_xml(LX, 78, LW, 30, "Sail only (900 MW)", "presets-sail"))
    w.append(button_xml(LX, 112, LW, 30, "Sail + Bridgeport + Pegasus (2,850 MW)", "presets-sail-bridgeport-pegasus"))
    w.append(button_xml(LX, 146, LW, 30, "All four campuses (3,550 MW)", "presets-all-four"))
    w.append(header(LX, 186, LW, "2   ADJUST SETTINGS", bg=BLUE))
    # each control gets a plain-English label above it; NetLogo requires the widget itself to show the variable name
    def labeled(y, text):
        return label_xml(LX, y, LW, text)
    w.append(labeled(214, "Total campus size (MW)"))
    w.append(raw_slider(LX, 232, LW, "size-mw", "size-mw", 0, 4000, 50, float(P["size_sail"]["value"])))
    w.append(labeled(281, "Years to sign contracts"))
    w.append(raw_slider(LX, 299, LW, "t-sign", "t-sign", 1, 20, 0.5, float(P["t_sign"]["value"])))
    w.append(labeled(348, STAR + "Starting tax break (0-1)"))
    w.append(raw_slider(LX, 366, LW, "abate0", "abate0", 0, 1, 0.001, float(P["abate0"]["value"])))
    # cooling + payer are choosers since theyre strings not numbers
    ch_lab = {"cooling": "Cooling: closed-loop or evaporative", "payer": "Who pays for grid: dc or ratepayer"}
    for i, (var, choices) in enumerate(CHOOSERS.items()):
        w.append(labeled(415 + 72 * i, ch_lab[var]))
        opts = "\n".join(f'      <choice type="string" value="{c}"></choice>' for c in choices)
        w.append(f'    <chooser x="{LX}" y="{433 + 72 * i}" height="50" variable="{var}" current="0" width="{LW}" '
                 f'display="{var}">\n{opts}\n    </chooser>')
    w.append(label_xml(LX, 559, 112, "Drought on?"))
    w.append(label_xml(LX + 118, 559, 112, "Opposition feedback on?", h=32))
    w.append(f'    <switch x="{LX}" y="593" height="35" on="false" variable="drought?" width="112" '
             'display="drought?"></switch>')
    w.append(f'    <switch x="{LX + 118}" y="593" height="35" on="true" variable="links-on?" width="112" '
             'display="links-on?"></switch>')
    w.append(header(LX, 636, LW, "3   RUN IT", bg=TEAL))
    w.append(button_xml(LX, 664, 112, 40, "", "setup"))
    w.append(button_xml(LX + 118, 664, 112, 40, "", "go", forever=True))
    w.append(f'    <view x="{LX}" wrappingAllowedX="true" y="712" frameRate="30.0" minPycor="0" height="12" '
             'showTickCounter="true" patchSize="4.0" fontSize="10" wrappingAllowedY="true" width="164" '
             'tickCounterLabel="year" maxPycor="0" updateMode="1" maxPxcor="39" minPxcor="0"></view>')
    w.append(note_xml(LX, 738, LW, 240,
                      "QUICK GUIDE\n"
                      "Demo 1: press 'Sail only', then setup, go.\n"
                      "Demo 2: press 'All four campuses', set cooling = evap, turn drought? on, then setup, go.\n\n"
                      "closed / evap = closed-loop or evaporative water cooling\n"
                      "dc / ratepayer = data center or homes pay for grid upgrades\n"
                      "links-on? = community opposition can slow permits\n\n"
                      "★ = based on real public data. No star = our assumption or educated estimate.",
                      size=11, bg=PALE))
    # ---- key results: 4 headline numbers, then 8 supporting numbers ----
    w.append(header(CX, 50, CW, "KEY RESULTS (update live while the model runs)", bg=BLUE))
    heads = [("Total net benefit per household ($)", "cumulative-nb", 0),
             ("County net tax gain so far ($ millions)", "net-fiscal", 0),
             ("Water stress (above 1 = not enough water)", "water-stress", 2),
             ("Opposition (0 none, 1 high)", "opposition", 2)]
    for i, (lab, expr, pr) in enumerate(heads):
        w.append(monitor_xml(CX + i * 254, 78, 247, 54, lab, expr, size=14, precision=pr))
    more = [("Year (0 to 20)", "ticks", 2),
            ("Data center power running (MW)", "energized-mw", 0),
            ("Power connected to the grid (MW)", "grid-mw", 0),
            ("Net benefit this year ($ per household)", "net-benefit", 0),
            ("Electric rate index (1.0 = no increase)", "rate-index", 3),
            ("Housing cost index (1.0 = today)", "housing-index", 3),
            ("Permit speed (1.0 = normal)", "permit-factor", 2),
            ("County population (people)", "population", 0)]
    for i, (lab, expr, pr) in enumerate(more):
        w.append(monitor_xml(CX + (i % 4) * 254, 138 + (i // 4) * 54, 247, 50, lab, expr, size=11, precision=pr))
    # ---- plots (2 x 3, grouped by area) ----
    w.append(header(CX, 250, CW, "WHAT IS HAPPENING OVER THE 20 YEARS, BY AREA (x axis = year)", bg=BLUE))
    # plot widget positions, 2 columns of 3 rows
    px, py, pw, ph, gap = CX, 278, 500, 215, 5
    # pens are (legend, color, expression), colors are netlogo's packed ints
    spec = [
        ("load", [("signed", -7500403, "contracted-mw"), ("on the grid", -955883, "grid-mw"),
                  ("running", -13345367, "energized-mw")], "MW"),
        ("water", [("with drought", -2674135, "water-stress"), ("no drought", -13791810, "stress-struct")], "ratio"),
        ("fiscal", [("county budget", -13345367, "net-fiscal")], "$ million"),
        ("prices", [("electric rate", -955883, "rate-index"), ("housing cost", -10899396, "housing-index")], "index"),
        ("opp", [("opposition", -2674135, "opposition"), ("permit speed", -13791810, "permit-factor")], "level"),
        ("benefit", [("net benefit", -10899396, "net-benefit")], "$ / yr"),
    ]
    for i, (key, pens, yl) in enumerate(spec):
        x = px + (i % 2) * (pw + 10)
        y = py + (i // 2) * (ph + gap)
        w.append(plot_xml(x, y, pw, ph, PLOT_TITLES[key], pens, yl))
    # ---- advanced parameters, below the fold ----
    ay = 1005
    w.append(header(10, ay, 1250, "ADVANCED PARAMETERS (scroll down to here; not needed for the demo).   "
                    "★ = based on real public data.   No star = our assumption or educated estimate.", h=28, bg=NAVY, size=12))
    placed = set()
    # lay out each group of params as a labeled column of sliders
    for ci, groups in enumerate(ADV_COLUMNS):
        x, y = 10 + ci * 252, ay + 36
        for title, names in groups:
            w.append(header(x, y, 240, title, h=22, bg=SLATE, size=11))
            y += 26
            for n in names:
                r = P[n]
                # star goes on params backed by a real source (S-number)
                w.append(label_xml(x, y, 240, (STAR if starred(P, n) else "") + LABELS[n]))
                w.append(slider_xml(hy(n), float(r["value"]), float(r["low"]), float(r["high"]), x, y + 18, width=240))
                placed.add(n)
                y += 67
            y += 8
    # make sure every param got a slider exactly once and every slider has a label
    expected = set(slider_params) - {"t_sign", "abate0"}
    assert placed == expected, ("parameter groups out of sync", sorted(expected - placed), sorted(placed - expected))
    assert set(LABELS) == expected, ("labels out of sync", sorted(expected ^ set(LABELS)))
    return w


def build(dt, out_path):
    # main entry, reads parameters.csv and writes the whole .nlogox file
    params = pd.read_csv(os.path.join(ROOT, "data", "parameters.csv"))
    P = {r["name"]: r for _, r in params.iterrows()}
    slider_params = [n for n in params["name"] if n not in NOT_SLIDERS]

    # names of everything that is a variable
    stock_names = [s[0] for s in STOCKS]
    rate_names = [r[0] for r in RATES]
    conv_names = [c[0] for c in CONVERTERS] + ["dt-step"]

    # ----- widgets (layout lives in layout_widgets) -----
    w = layout_widgets(P, slider_params)

    # ----- experiments come from experiments/*.xml via --setup-file -----
    # setup clears + inits the sd modeler, go runs until the horizon tick
    horizon = int(float(P["horizon"]["value"]))
    code = ("; Generated by model/build_nlogox.py. Do not edit by hand; edit the generator.\n\n"
            "to setup\n  clear-all\n  system-dynamics-setup\n  update-plots\nend\n\n"
            f"to go\n  if ticks >= {horizon} [ stop ]\n  system-dynamics-go\n  update-plots\nend\n\n"
            + HELPERS)

    # ----- system dynamics block -----
    figs = []  # (kind, name) in the order they appear in the xml
    sd = []
    # emit each stock first
    for name, init, neg, x, yy in STOCKS:
        sd.append(f'    <stock name="{name}" allowNegative="{str(neg).lower()}" x="{x}" y="{yy}">{xs.escape(init)}</stock>')
        figs.append(("stock", name))
    # each rate needs a reservoir, placed just left+below its target stock
    reservoirs = []
    stock_pos = {s[0]: (s[3], s[4]) for s in STOCKS}
    for i, (name, f, tgt, biv) in enumerate(RATES):
        sx, sy = stock_pos[tgt]
        rx, ry = sx - 90, sy + 70
        reservoirs.append((rx, ry))
        sd.append(f'    <reservoir x="{rx}" y="{ry}"></reservoir>')
        figs.append(("reservoir", f"res-{i}"))
    # build the name -> figure-index map, rates and converters get appended after
    idx = {}
    for i, (k, n) in enumerate(figs):
        idx[n] = i
    for i, (name, f, tgt, biv) in enumerate(RATES):
        idx[name] = len(figs)
        figs.append(("rate", name))
    for name, f, x, yy in CONVERTERS:
        idx[name] = len(figs)
        figs.append(("converter", name))
    idx["dt-step"] = len(figs)
    figs.append(("converter", "dt-step"))

    # now write the rate + converter elements themselves
    for i, (name, f, tgt, biv) in enumerate(RATES):
        start = idx[f"res-{i}"]
        end = idx[tgt]
        sd.append(f'    <rate name="{name}" bivalent="{str(biv).lower()}" startFigure="{start}" endFigure="{end}">'
                  f"{xs.escape(f)}</rate>")
    for name, f, x, yy in CONVERTERS:
        sd.append(f'    <converter name="{name}" x="{x}" y="{yy}">{xs.escape(f)}</converter>')
    # dt-step is a fixed converter holding the timestep
    sd.append(f'    <converter name="dt-step" x="1440" y="130">{float(dt)!r}</converter>')

    # bindings: figure -> figure for every variable a formula references
    known = set(stock_names) | set(rate_names) | set(conv_names)
    token = re.compile(r"[a-z][a-z0-9\-\?]*")
    formulas = [(n, f) for n, f, *_ in RATES] + [(n, f) for n, f, *_ in CONVERTERS]
    bindings = []
    for consumer, f in formulas:
        # find every known variable name inside the formula text
        refs = {t for t in token.findall(f) if t in known and t != consumer}
        # rate names are not referenced by formulas; flows depend on stocks and converters only
        for r in sorted(refs):
            if r in rate_names:
                continue
            bindings.append((idx[r], idx[consumer]))
    for a, b in bindings:
        sd.append(f'    <binding startFigure="{a}" endFigure="{b}"></binding>')

    # ----- assemble the file, steal the turtle shapes from the template -----
    with open(TEMPLATE, encoding="utf-8") as fh:
        tpl = fh.read()
    shapes = tpl[tpl.index("  <turtleShapes>"):tpl.index("  <systemDynamics")]
    xml = ['<?xml version="1.0" encoding="utf-8"?>',
           '<model version="NetLogo 7.0.4" snapToGrid="false">',
           "  <code>" + xs.escape(code) + "</code>",
           "  <widgets>"]
    xml += w
    xml += ["  </widgets>",
            "  <info><![CDATA[" + INFO + "]]></info>",
            shapes.rstrip(),
            f'  <systemDynamics dt="{float(dt)!r}">']
    xml += sd
    xml += ["  </systemDynamics>",
            "  <previewCommands>need-to-manually-make-preview-for-this-model</previewCommands>",
            "</model>",
            ""]
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(xml))
    return out_path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dt", type=float, default=0.125)
    ap.add_argument("--out", default=os.path.join(HERE, "DataCenterSD.nlogox"))
    a = ap.parse_args()
    # regenerate the model file, --dt and --out let the timestep test make variants
    print("wrote", build(a.dt, a.out))

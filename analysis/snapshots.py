# plan step 7.2, grab real NetLogo gui snapshots of the two demo configs
# plus the SD Modeler diagram. compiles Snap.java against NetLogo 7.0.4 and
# drives the gui thru the Controlling API (a window pops up ~20 sec per shot).
# writes figures/snapshot_1.png (Sail base), snapshot_2.png (3550 MW, evap,
# drought) and figures/sd_modeler.png. run: python analysis/snapshots.py
import os
import shutil
import subprocess
import tempfile

import nl

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
SRC = os.path.join(HERE, "snapshot")
MODEL = os.path.abspath(os.path.join(ROOT, "model", "DataCenterSD.nlogox")).replace("\\", "/")
FIG = os.path.join(ROOT, "figures")
# the two configs, snapshot_2 is the big stressed one
CONFIGS = {"snapshot_1": [], "snapshot_2": ["set size-mw 3550", 'set cooling "evap"', "set drought? true"]}


def main():
    h = nl.NETLOGO_HOME
    cp = h + "/app/*"
    # compile the snap helper first
    subprocess.run(["javac", "-cp", cp, "Snap.java"], cwd=SRC, check=True)
    base = nl.java_cmd()
    # strip off everything after -classpath so we can reuse the jvm flags
    jvm = base[:base.index("-classpath")]
    with tempfile.TemporaryDirectory() as d:
        for name, cmds in CONFIGS.items():
            # run snap, it prints SNAP_DONE when the png is written
            r = subprocess.run(jvm + ["-cp", cp + os.pathsep + ".", "Snap", MODEL, d, name] + cmds, cwd=SRC,
                               capture_output=True, text=True, timeout=300)
            if "SNAP_DONE" not in r.stdout:
                raise RuntimeError(r.stdout[-2000:] + r.stderr[-2000:])
            shutil.copy(os.path.join(d, name + ".png"), os.path.join(FIG, name + ".png"))
        # the sd modeler shot comes out of the same run
        shutil.copy(os.path.join(d, "snapshot_1_sd_modeler.png"), os.path.join(FIG, "sd_modeler.png"))
    print("wrote figures/snapshot_1.png, snapshot_2.png, sd_modeler.png")


if __name__ == "__main__":
    main()

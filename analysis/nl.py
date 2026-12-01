# runs NetLogo 7 BehaviorSpace experiments headless from python, no .bat no gui
# NETLOGO_HOME defaults to C:/dev/nl704 (a copy of the 7.0.4 install without
# spaces in the path, the shipped headless bat breaks on spaced paths, see
# decisions.md D17)
import io
import os
import subprocess
import tempfile

import pandas as pd

NETLOGO_HOME = os.environ.get("NETLOGO_HOME", "C:/dev/nl704")
JAVA = os.environ.get("JAVA_EXE", "java")


def java_cmd():
    h = NETLOGO_HOME
    # jvm flags NetLogo needs to run headless, encoding + module exports mostly
    return [
        JAVA,
        "-XX:MaxRAMPercentage=50",
        "-Dfile.encoding=UTF-8",
        "-Dnetlogo.docs.dir=" + h,
        "-Dnetlogo.models.dir=" + h + "/models",
        "-Dnetlogo.extensions.dir=" + h + "/extensions",
        "--add-exports=java.base/java.lang=ALL-UNNAMED",
        "--add-exports=java.desktop/sun.awt=ALL-UNNAMED",
        "--add-exports=java.desktop/sun.java2d=ALL-UNNAMED",
        "-classpath", h + "/app/netlogo-7.0.4.jar",
        "org.nlogo.headless.Main",
    ]


def xml_quote(v):
    return str(v).replace('"', "&quot;")


def experiment_xml(name, metrics, constants=None, every_step=False, steps=200,
                   setup="setup", go="go", values=None):
    # build one <experiment> block, constants get fixed values, values get swept
    # (cross product if theres more than one)
    sets = ""
    for var, v in (constants or {}).items():
        sets += f'<enumeratedValueSet variable="{var}"><value value="{xml_quote(v)}"/></enumeratedValueSet>'
    for var, options in (values or {}).items():
        opts = "".join(f'<value value="{xml_quote(x)}"/>' for x in options)
        sets += f'<enumeratedValueSet variable="{var}">{opts}</enumeratedValueSet>'
    metric_tags = "".join(f"<metric>{m}</metric>" for m in metrics)
    every = str(every_step).lower()
    return (f'<experiment name="{name}" repetitions="1" sequentialRunOrder="true" '
            f'runMetricsEveryStep="{every}" timeLimit="{steps}">'
            f"<setup>{setup}</setup><go>{go}</go><metrics>{metric_tags}</metrics>"
            f"<constants>{sets}</constants></experiment>")


def run_setup(model, setup_xml, experiment, threads=1, keep_xml=None):
    # run one experiment from a setup-file string, returns the BehaviorSpace
    # table as a pandas dataframe
    with tempfile.TemporaryDirectory() as d:
        setup_file = os.path.join(d, "setup.xml")
        # write the setup file
        with open(setup_file, "w", encoding="utf-8") as fh:
            fh.write(f'<?xml version="1.0" encoding="utf-8"?><experiments>{setup_xml}</experiments>')
        if keep_xml:
            # optionally keep a copy of the setup xml for the record
            with open(keep_xml, "w", encoding="utf-8") as fh:
                fh.write(f'<?xml version="1.0" encoding="utf-8"?>\n<experiments>\n{setup_xml}\n</experiments>\n')
        out = os.path.join(d, "out.csv")
        cmd = java_cmd() + [
            "--model", os.path.abspath(model).replace("\\", "/"),
            "--setup-file", setup_file.replace("\\", "/"),
            "--experiment", experiment,
            "--table", out.replace("\\", "/"),
            "--threads", str(threads),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if not os.path.exists(out):
            # no csv means netlogo blew up, dump the tail of the logs
            raise RuntimeError("NetLogo failed:\n" + result.stdout[-1500:] + result.stderr[-1500:])
        with open(out, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        # find the header row, skip whatever preamble netlogo writes
        start = next(i for i, line in enumerate(lines) if line.startswith('"[run number]"'))
        return pd.read_csv(io.StringIO("\n".join(lines[start:])))

# writes one '## <heading>' section into the validation log and leaves the rest alone
import os
import re

from paths import EXP

LOG = os.path.join(EXP, "validation_log.md")
# default text used if the log dont exist yet
HEADER = (
    "# experiments/validation_log.md\n\n"
    "Validation record (plan Step 5). Sections are written by analysis/validate.py (5.2, 5.3), "
    "analysis/compare_counties.py (5.4), analysis/sensitivity.py (5.5) and analysis/gate.py (5.6).\n\n"
)
ORDER = ["5.2", "5.3", "5.4", "5.5", "5.6"]


def section_rank(key):
    if key in ORDER:
        return ORDER.index(key)
    return 99


def write_section(key, title, body):
    # grab current log text or fall back to the header
    text = HEADER
    if os.path.exists(LOG):
        with open(LOG, encoding="utf-8") as fh:
            text = fh.read()
    # split on each '## ' so we can replace just one section
    parts = re.split(r"(?m)^(?=## )", text)
    head = parts[0]
    sections = {}
    for s in parts[1:]:
        k = s[3:].split(" ", 1)[0]
        sections[k] = s
    sections[key] = f"## {key} {title}\n\n{body.strip()}\n\n"
    if not head.startswith("# "):
        head = HEADER
    # sort sections by our known order, anything unknown goes last
    with open(LOG, "w", encoding="utf-8") as fh:
        fh.write(head)
        for k in sorted(sections, key=section_rank):
            fh.write(sections[k].rstrip() + "\n\n")

# builds submission/ folder, the slides pptx and the code zip.
# report is a google doc linked in submission/README.md.
# run: python analysis/package.py
import os
import shutil
import zipfile

from paths import ROOT

SUB = os.path.join(ROOT, "submission")
NAME = "FinalProject_2026_CTierney"
# stuff that goes in the zip, data + model + analysis + figures etc
INCLUDE = [
    "model/DataCenterSD.nlogox",
    "model/build_nlogox.py",
    "data",
    "notes/model_spec.md",
    "notes/demo_script.md",
    "experiments",
    "analysis",
    "figures",
]
SKIP_DIRS = {"__pycache__", "render"}
SKIP_EXT = {".pyc", ".class"}


def files():
    # walk the include list, single files get yielded direct
    for item in INCLUDE:
        path = os.path.join(ROOT, item)
        if os.path.isfile(path):
            yield path
            continue
        for folder, dirs, names in os.walk(path):
            # prune junk dirs and skip compiled junk
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for f in names:
                if os.path.splitext(f)[1] not in SKIP_EXT:
                    yield os.path.join(folder, f)


def main():
    os.makedirs(SUB, exist_ok=True)
    # pptx just gets copied over from slides
    shutil.copy(os.path.join(ROOT, "slides", NAME + ".pptx"), os.path.join(SUB, NAME + ".pptx"))
    zip_path = os.path.join(SUB, NAME + ".zip")
    count = 0
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(os.path.join(SUB, "README.md"), NAME + "/README.md")
        for f in files():
            # keep paths relative to repo root inside the zip
            rel = os.path.relpath(f, ROOT).replace("\\", "/")
            z.write(f, NAME + "/" + rel)
            count += 1
    size_mb = os.path.getsize(zip_path) / 1e6
    print(f"wrote {zip_path} ({count + 1} files, {size_mb:.1f} MB)")


if __name__ == "__main__":
    main()

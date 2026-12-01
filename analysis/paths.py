# shared folder locations so every script agrees on where things live
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
EXP = os.path.join(ROOT, "experiments")
FIG = os.path.join(ROOT, "figures")
MODEL = os.path.join(ROOT, "model", "DataCenterSD.nlogox")

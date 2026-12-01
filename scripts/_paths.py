import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.environ.get("PRT_TOOLKIT", os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
DATA = os.environ.get("STUDY028_DATA", os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "datasets", "study-028", "ijcnn1.bz2"))
for p in (os.path.join(PKG, "src"), TOOLKIT):
    if p not in sys.path:
        sys.path.insert(0, p)

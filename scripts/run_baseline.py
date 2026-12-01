"""Figure 2 baseline on development block 0: CRAIG against 5 uniform random subsets, shared SGD path points."""
import json
import os
import sys
import time

import numpy as np

import _paths
import craig_check as cc
from prt import integrity

SEED = 20261201
FRACTIONS = [round(0.1 * i, 1) for i in range(1, 10)]

if __name__ == "__main__":
    out_dir = os.path.join(_paths.PKG, "results", "baseline")
    out = os.path.join(out_dir, "baseline-block0.json")
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    t0 = time.time()
    X, y = cc.load_libsvm(_paths.DATA)
    blocks = cc.partition(len(X), 2000, SEED)
    Xb, yb = X[blocks[0]], y[blocks[0]]
    path = cc.sgd_path(Xb, yb, epochs=20, step0=0.1, seed=SEED)
    orders = cc.class_orders(Xb, yb, max(FRACTIONS))
    rows = cc.block_summary(Xb, yb, path, FRACTIONS, 5, np.random.SeedSequence([SEED, 0, 1]), orders, "uniform")
    for r in rows:
        r["facility_cost_per_point"] = cc.facility_cost(orders, r["fraction"]) / len(Xb)
    record = {
        "data_points_total": int(len(X)), "positives_total": int((y > 0).sum()), "block": 0, "block_size": int(len(Xb)),
        "block_positives": int((yb > 0).sum()), "path_points": int(len(path)),
        "path_norms": [float(v) for v in np.linalg.norm(path, axis=1)],
        "full_grad_norms": [float(v) for v in cc.full_grad_norms(Xb, yb, path)],
        "rows": rows, "seconds": round(time.time() - t0, 2),
        "craig_below_random": int(sum(r["craig"] < r["random_mean"] for r in rows)), "fractions": len(rows),
    }
    with integrity.open_new(out) as f:
        json.dump(record, f, indent=1)
    for r in rows:
        print(f"f={r['fraction']:.1f} craig={r['craig']:.4f} random_mean={r['random_mean']:.4f} ratio={r['ratio']:.3f}")
    print(f"craig below random at {record['craig_below_random']} of {record['fractions']} fractions; {record['seconds']} s")

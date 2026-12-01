"""Discriminating-power check on development blocks 0 to 2 (before the seal)."""
import json
import os
import sys

import numpy as np

import _paths
import craig_check as cc
import endpoint as ep
from prt import integrity

DEV_BLOCKS = (0, 1, 2)
AVAILABLE = 21

if __name__ == "__main__":
    out = os.path.join(_paths.PKG, "results", sys.argv[1] if len(sys.argv) > 1 else "power-check.json")
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    X, y = cc.load_libsvm(_paths.DATA)
    blocks = cc.partition(len(X), ep.BLOCK_SIZE, ep.SEED)
    per_block = [ep.block_endpoint(X[blocks[b]], y[blocks[b]], b) for b in DEV_BLOCKS]
    summary = {}
    for key in ("stratified_D", "uniform_D", "stratified_D10"):
        D = [r["f0.1"][key] for r in per_block]
        sd = float(np.std(D, ddof=1))
        summary[key] = {"D": D, "mean": float(np.mean(D)), "sd": sd,
                        "blocks_for_half_width_margin_over_2": ep.blocks_needed(sd, ep.MARGIN / 2, AVAILABLE),
                        "blocks_for_half_width_margin_over_2_sd_doubled": ep.blocks_needed(2 * sd, ep.MARGIN / 2, AVAILABLE)}
    summary["on_path_ratio_below_1"] = {c: [r["f0.1"][f"{c}_on"]["ratio"] < 1 for r in per_block] for c in ("stratified", "uniform")}
    with integrity.open_new(out) as f:
        json.dump({"dev_blocks": DEV_BLOCKS, "n_random": ep.N_RANDOM, "per_block": per_block, "summary": summary}, f, indent=1)
    for r in per_block:
        a = r["f0.1"]
        print(r["block"], {k: round(a[k]["ratio"], 3) for k in a if k.endswith(("_on", "_off", "_off10")) and isinstance(a[k], dict)},
              "D_strat", round(a["stratified_D"], 3), "D_unif", round(a["uniform_D"], 3),
              "straddle on/off", round(a["straddle_on"], 3), round(a["straddle_off"], 3))
    print(json.dumps(summary, indent=1))

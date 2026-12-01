"""Clean rerun of the sealed extension into results/rerun/. Not sealed; it calls the sealed src code unchanged."""
import json
import os
import sys
import time

import _paths
import craig_check as cc
import endpoint as ep
from prt import integrity

COHORT = tuple(range(3, 23))
OUT = os.path.join("results", "rerun")


def main(pkg=_paths.PKG):
    problems = integrity.check_seal(pkg)
    if os.path.exists(os.path.join(pkg, OUT)):
        problems.append(f"{OUT} exists; a rerun never overwrites an earlier one")
    if sys.dont_write_bytecode is not True:
        problems.append("bytecode writing is on; start with -B")
    if problems:
        sys.exit("refusing to run: " + "; ".join(problems))
    out_dir = os.path.join(pkg, OUT)
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    X, y = cc.load_libsvm(_paths.DATA)
    blocks = cc.partition(len(X), ep.BLOCK_SIZE, ep.SEED)
    rows = []
    for b in COHORT:
        t0 = time.time()
        r = ep.block_endpoint(X[blocks[b]], y[blocks[b]], b)
        with integrity.open_new(os.path.join(out_dir, f"block-{b:02d}.json")) as f:
            json.dump(r, f, indent=1)
        rows.append(r)
        integrity.append_progress(progress, {"block": b, "seconds": round(time.time() - t0, 2),
                                             "stratified_D": r["f0.1"]["stratified_D"]})
    f1 = [r["f0.1"] for r in rows]
    summary = {
        "cohort": list(COHORT),
        "primary": ep.analyze([a["stratified_D"] for a in f1]),
        "secondary": {
            "uniform_D": ep.analyze([a["uniform_D"] for a in f1]),
            "stratified_D10": ep.analyze([a["stratified_D10"] for a in f1]),
            "stratified_D_f0.3": ep.analyze([r["f0.3"]["stratified_D"] for r in rows]),
            "on_path_ratio_below_1": sum(a["stratified_on"]["ratio"] < 1 for a in f1),
        },
        "mechanism": {
            "blocks_top_decile_share_on_above_off": sum(a["top_decile_share_on"] > a["top_decile_share_off"] for a in f1),
            "blocks_straddle_off_above_on": sum(a["straddle_off"] > a["straddle_on"] for a in f1),
            "blocks": len(f1),
        },
        "pycache_prefix": sys.pycache_prefix,
        "dont_write_bytecode": sys.dont_write_bytecode,
    }
    with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary["primary"], indent=1))


if __name__ == "__main__":
    main()

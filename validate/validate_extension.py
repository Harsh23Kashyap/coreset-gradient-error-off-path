"""Independent validator for results/extension/ (PROTOCOL.md). Reads raw outputs only; imports no package code.

Run with the locked venv (numpy is needed only to rebuild the partition):
  environment/.venv/bin/python -B validate/validate_extension.py [--write]
"""
import bz2
import copy
import hashlib
import json
import math
import os
import re
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "datasets", "study-028", "ijcnn1.bz2")
EXT = "results/extension"
OUT = "results/extension-validation.json"
TOL = 1e-12
ARMS = ("stratified", "uniform")
SETS = ("on", "off", "off10")

# Ranges and counts stated in CONTINUATION.md, Stage 9, checked at the printed precision.
REPORTED_RANGES = {
    "f0.1.stratified_D": (-0.959, -0.367),
    "f0.1.top_decile_share_on": (0.475, 0.550),
    "f0.1.top_decile_share_off": (0.199, 0.284),
    "f0.1.stratified_on.ratio": (0.390, 0.852),
    "f0.1.stratified_off.ratio": (0.228, 0.360),
    "f0.1.straddle_on": (0.005, 0.020),
    "f0.1.straddle_off": (0.041, 0.059),
    "f0.1.triangle_bound_on": (0.061, 0.080),
    "f0.1.triangle_bound_off": (0.130, 0.155),
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return f.read()


def protocol_facts(text):
    m = re.search(r"blocks (\d+) to (\d+), (\d+) blocks", text)
    lo, hi, k = int(m.group(1)), int(m.group(2)), int(m.group(3))
    return {
        "cohort": list(range(lo, hi + 1)), "k": k,
        "data_sha256": re.search(r"sha256 ([0-9a-f]{64})", text).group(1),
        "n_points": int(re.search(r"ijcnn1 training file, LIBSVM binary datasets page, ([\d,]+) points", text).group(1).replace(",", "")),
        "n_positive": int(re.search(r"features, ([\d,]+) positive", text).group(1).replace(",", "")),
        "partition_seed": int(re.search(r"default_rng\((\d+)\)", text).group(1)),
        "n_blocks": int(re.search(r"cut into (\d+) blocks of ([\d,]+) points", text).group(1)),
        "block_size": int(re.search(r"cut into (\d+) blocks of ([\d,]+) points", text).group(2).replace(",", "")),
        "margin": math.log(1.25),
        "sign_floor": int(re.search(r"at least (\d+) of 20 blocks", text).group(1)),
    }


def betacf(a, b, x):
    tiny, c, d = 1e-300, 1.0, 1.0 - (a + b) * x / (a + 1.0)
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 300):
        for num in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)), -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1.0 + num * d
            d = 1.0 / (d if abs(d) > tiny else tiny)
            c = 1.0 + num / c
            c = c if abs(c) > tiny else tiny
            h *= d * c
        if abs(d * c - 1.0) < 1e-16:
            break
    return h


def reg_inc_beta(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lbt) * betacf(a, b, x) / a
    return 1.0 - math.exp(lbt) * betacf(b, a, 1 - x) / b


def t_quantile_975(df):
    lo, hi = 0.0, 50.0
    for _ in range(200):
        mid = (lo + hi) / 2
        cdf = 1 - 0.5 * reg_inc_beta(df / 2, 0.5, df / (df + mid * mid))
        lo, hi = (mid, hi) if cdf < 0.975 else (lo, mid)
    return (lo + hi) / 2


def cohort_stats(values, facts):
    k = len(values)
    mean = math.fsum(values) / k
    sd = math.sqrt(math.fsum((v - mean) ** 2 for v in values) / (k - 1))
    hw = t_quantile_975(k - 1) * sd / math.sqrt(k)
    lo, hi = mean - hw, mean + hw
    pos, neg = sum(v > 0 for v in values), sum(v < 0 for v in values)
    m, floor = facts["margin"], facts["sign_floor"]
    if hi < 0 and mean <= -m and neg >= floor:
        verdict = "advantage grows off path"
    elif lo > 0 and mean >= m and pos >= floor:
        verdict = "advantage shrinks off path"
    elif lo >= -m and hi <= m:
        verdict = "tie"
    else:
        verdict = "inconclusive"
    return {"k": k, "mean": mean, "sd": sd, "ci95": [lo, hi], "half_width": hw, "positive_blocks": pos,
            "sign_share": (neg if mean < 0 else pos) / k, "margin": m, "verdict": verdict}


def get(d, path):
    node = d[path[:4]]
    for p in path[5:].split("."):
        node = node[p]
    return node


def load_labels(data_bytes):
    labels = []
    for line in bz2.decompress(data_bytes).decode().splitlines():
        if line.strip():
            labels.append(1 if float(line.split(None, 1)[0]) > 0 else -1)
    return labels


def load_bundle():
    files = {}
    for name in sorted(os.listdir(os.path.join(PKG, EXT))):
        files[f"{EXT}/{name}"] = read(f"{EXT}/{name}")
    for rel in ("results/extension-run.json", "results/extension-run.runner.json", "results/extension-console.log", "results/freeze.json", "PROTOCOL.md"):
        files[rel] = read(rel)
    with open(DATA, "rb") as f:
        data = f.read()
    return {"files": files, "data": data, "labels": load_labels(data)}


def close(a, b, tol=TOL):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def run_checks(bundle):
    F = bundle["files"]
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    facts = protocol_facts(F["PROTOCOL.md"].decode())
    run = json.loads(F["results/extension-run.json"])
    seal = json.loads(F["results/freeze.json"])

    # Hashes
    check("data sha256 matches PROTOCOL.md", sha(bundle["data"]) == facts["data_sha256"], sha(bundle["data"]))
    recorded = run["output_sha256"]
    bad = [p for p, h in recorded.items() if p not in F or sha(F[p]) != h]
    check("output sha256 match extension-run.json", not bad, f"mismatched: {bad}" if bad else f"{len(recorded)} files")
    rr = run["runner_record"]
    check("runner record sha256", sha(F[rr["path"]]) == rr["sha256"])
    seal_bad = [rel for rel, h in seal["files"].items() if sha(read(rel)) != h]
    check("seal files unchanged", not seal_bad, f"changed: {seal_bad}" if seal_bad else f"{len(seal['files'])} files")

    # Splits and membership
    block_files = sorted(p for p in F if re.fullmatch(rf"{EXT}/block-\d\d\.json", p))
    blocks = {}
    id_ok = True
    for p in block_files:
        r = json.loads(F[p])
        id_ok &= r["block"] == int(p[-7:-5])
        blocks[r["block"]] = r
    check("block id equals file name", id_ok)
    ids = sorted(int(p[-7:-5]) for p in block_files)
    check("block files are exactly the protocol cohort", ids == facts["cohort"], f"{ids}")
    check("no development or spare block used", not set(ids) & {0, 1, 2, 23})
    summary = json.loads(F[f"{EXT}/summary.json"])
    check("summary cohort equals protocol cohort", summary["cohort"] == facts["cohort"])
    check("block size", all(blocks[b]["n"] == facts["block_size"] for b in blocks), f"{facts['block_size']}")
    labels = np.array(bundle["labels"])
    check("data size and positives match PROTOCOL.md", len(labels) == facts["n_points"] and int((labels > 0).sum()) == facts["n_positive"],
          f"{len(labels)} points, {int((labels > 0).sum())} positive")
    perm = np.random.default_rng(facts["partition_seed"]).permutation(len(labels))
    pos_bad = [b for b in blocks if int((labels[perm[b * facts["block_size"]:(b + 1) * facts["block_size"]]] > 0).sum()) != blocks[b]["positives"]]
    check("positives per block match the rebuilt partition", not pos_bad, f"mismatched blocks: {pos_bad}")

    # Per-block identities
    ident = []
    for b, r in sorted(blocks.items()):
        for f in ("f0.1", "f0.3"):
            a = r[f]
            for arm in ARMS:
                for s in SETS:
                    x = a[f"{arm}_{s}"]
                    if not close(x["ratio"], x["craig_norm_err"] / x["random_norm_err"]):
                        ident.append(f"{b}:{f}:{arm}_{s} ratio")
                if not close(a[f"{arm}_D"], math.log(a[f"{arm}_off"]["ratio"]) - math.log(a[f"{arm}_on"]["ratio"])):
                    ident.append(f"{b}:{f}:{arm}_D")
                if not close(a[f"{arm}_D10"], math.log(a[f"{arm}_off10"]["ratio"]) - math.log(a[f"{arm}_on"]["ratio"])):
                    ident.append(f"{b}:{f}:{arm}_D10")
            for s in SETS:
                if a[f"stratified_{s}"]["craig_norm_err"] != a[f"uniform_{s}"]["craig_norm_err"]:
                    ident.append(f"{b}:{f}:craig err differs between arms ({s})")
                if not (0 <= a[f"straddle_{s}"] <= 1 and 0 <= a[f"top_decile_share_{s}"] <= 1 and a[f"triangle_bound_{s}"] >= 0):
                    ident.append(f"{b}:{f}:{s} out of range")
        for s in SETS:
            if r["f0.1"][f"top_decile_share_{s}"] != r["f0.3"][f"top_decile_share_{s}"]:
                ident.append(f"{b}: top decile share depends on fraction ({s})")
    check("per-block identities (ratio, D, D10, arm-shared CRAIG error, ranges)", not ident, "; ".join(ident[:5]))

    # Progress log
    prog = [json.loads(line) for line in F[f"{EXT}/progress.jsonl"].decode().splitlines() if line.strip()]
    check("progress log: one row per block, in order, same D",
          [p["block"] for p in prog] == ids and all(p["stratified_D"] == blocks[p["block"]]["f0.1"]["stratified_D"] for p in prog), f"{len(prog)} rows")

    # Recompute the primary endpoint and every reported count
    order = sorted(blocks)
    f1 = [blocks[b]["f0.1"] for b in order]
    rec = {
        "primary": cohort_stats([a["stratified_D"] for a in f1], facts),
        "uniform_D": cohort_stats([a["uniform_D"] for a in f1], facts),
        "stratified_D10": cohort_stats([a["stratified_D10"] for a in f1], facts),
        "stratified_D_f0.3": cohort_stats([blocks[b]["f0.3"]["stratified_D"] for b in order], facts),
        "on_path_ratio_below_1": sum(a["stratified_on"]["ratio"] < 1 for a in f1),
        "blocks_top_decile_share_on_above_off": sum(a["top_decile_share_on"] > a["top_decile_share_off"] for a in f1),
        "blocks_straddle_off_above_on": sum(a["straddle_off"] > a["straddle_on"] for a in f1),
        "negative_blocks_primary": sum(a["stratified_D"] < 0 for a in f1),
    }

    def same_stats(mine, theirs):
        diffs = []
        for key in ("k", "positive_blocks", "verdict"):
            if mine[key] != theirs[key]:
                diffs.append(key)
        for key in ("mean", "sd", "half_width", "sign_share", "margin"):
            if not close(mine[key], theirs[key], 1e-10):
                diffs.append(key)
        diffs += [f"ci95[{i}]" for i in (0, 1) if not close(mine["ci95"][i], theirs["ci95"][i], 1e-10)]
        return diffs

    d = same_stats(rec["primary"], summary["primary"])
    check("primary endpoint recomputed equals summary.json", not d, f"mean {rec['primary']['mean']:.6f}, CI {rec['primary']['ci95'][0]:.6f} to {rec['primary']['ci95'][1]:.6f}; diffs {d}")
    rp = run["primary"]
    check("primary in extension-run.json equals recomputation",
          close(rp["mean_D"], rec["primary"]["mean"], 1e-10) and close(rp["sd"], rec["primary"]["sd"], 1e-10) and rp["k"] == rec["primary"]["k"]
          and rp["positive_blocks"] == rec["primary"]["positive_blocks"] and rp["verdict"] == rec["primary"]["verdict"]
          and all(close(rp["ci95"][i], rec["primary"]["ci95"][i], 1e-10) for i in (0, 1)))
    for key in ("uniform_D", "stratified_D10", "stratified_D_f0.3"):
        d = same_stats(rec[key], summary["secondary"][key])
        check(f"secondary {key} recomputed equals summary.json", not d, f"diffs {d}")
    check("on-path ratio below 1 count", rec["on_path_ratio_below_1"] == summary["secondary"]["on_path_ratio_below_1"], f"{rec['on_path_ratio_below_1']} of {len(f1)}")
    mech = summary["mechanism"]
    check("mechanism counts", rec["blocks_top_decile_share_on_above_off"] == mech["blocks_top_decile_share_on_above_off"]
          and rec["blocks_straddle_off_above_on"] == mech["blocks_straddle_off_above_on"] and mech["blocks"] == len(f1),
          f"top decile {rec['blocks_top_decile_share_on_above_off']} of {len(f1)}, straddle {rec['blocks_straddle_off_above_on']} of {len(f1)}")
    p = rec["primary"]
    check("H1 numerical targets", p["mean"] <= -facts["margin"] and p["ci95"][1] < 0 and rec["negative_blocks_primary"] >= facts["sign_floor"],
          f"mean {p['mean']:.3f}, upper {p['ci95'][1]:.3f}, negative {rec['negative_blocks_primary']} of {p['k']}")

    rng_bad = []
    for path, (lo, hi) in REPORTED_RANGES.items():
        vals = [get(blocks[b], path) for b in order]
        if (round(min(vals), 3), round(max(vals), 3)) != (lo, hi):
            rng_bad.append(f"{path}: {min(vals):.4f} to {max(vals):.4f}")
    check("ranges stated in CONTINUATION.md Stage 9", not rng_bad, "; ".join(rng_bad))
    return checks, rec


def failed(bundle):
    checks, _ = run_checks(bundle)
    return [c["name"] for c in checks if not c["ok"]]


def edit_block(bundle, b, fn):
    rel = f"{EXT}/block-{b:02d}.json"
    r = json.loads(bundle["files"][rel])
    fn(r)
    bundle["files"][rel] = json.dumps(r, indent=1).encode()


def corruptions(base):
    tests = []

    def t(name, mutate):
        bundle = copy.deepcopy(base)
        mutate(bundle)
        names = failed(bundle)
        tests.append({"name": name, "rejected": bool(names), "failed_checks": names})

    def reorder(bd):
        a, b = bd["files"][f"{EXT}/block-03.json"], bd["files"][f"{EXT}/block-04.json"]
        bd["files"][f"{EXT}/block-03.json"], bd["files"][f"{EXT}/block-04.json"] = b, a

    def reorder_relabelled(bd):
        reorder(bd)
        edit_block(bd, 3, lambda r: r.update(block=3))
        edit_block(bd, 4, lambda r: r.update(block=4))

    def score(r):
        r["f0.1"]["stratified_D"] += 0.01

    def score_consistent(r):
        a = r["f0.1"]
        a["stratified_off"]["craig_norm_err"] *= 0.9
        a["stratified_off"]["ratio"] = a["stratified_off"]["craig_norm_err"] / a["stratified_off"]["random_norm_err"]
        a["uniform_off"]["craig_norm_err"] = a["stratified_off"]["craig_norm_err"]
        a["uniform_off"]["ratio"] = a["uniform_off"]["craig_norm_err"] / a["uniform_off"]["random_norm_err"]
        for arm in ARMS:
            a[f"{arm}_D"] = math.log(a[f"{arm}_off"]["ratio"]) - math.log(a[f"{arm}_on"]["ratio"])

    def membership_swap(bd):
        rel = f"{EXT}/block-22.json"
        r = json.loads(bd["files"].pop(rel))
        r["block"] = 23
        bd["files"][f"{EXT}/block-23.json"] = json.dumps(r, indent=1).encode()

    def membership_drop(bd):
        del bd["files"][f"{EXT}/block-12.json"]

    def label_flip_data(bd):
        perm = np.random.default_rng(20261201).permutation(len(bd["labels"]))
        i = int(perm[5 * 2000])
        bd["labels"][i] = -bd["labels"][i]
        lines = bz2.decompress(bd["data"]).decode().splitlines(True)
        head, rest = lines[i].split(None, 1)
        lines[i] = ("-1 " if float(head) > 0 else "1 ") + rest
        bd["data"] = bz2.compress("".join(lines).encode())

    def verdict_flip(bd):
        s = json.loads(bd["files"][f"{EXT}/summary.json"])
        s["primary"]["verdict"] = "tie"
        bd["files"][f"{EXT}/summary.json"] = json.dumps(s, indent=1).encode()

    t("reorder: swap the contents of block-03 and block-04", reorder)
    t("reorder: swap block-03 and block-04 and rewrite their block ids", reorder_relabelled)
    t("score change: block 7 stratified_D + 0.01", lambda bd: edit_block(bd, 7, score))
    t("score change, internally consistent: block 9 off-path CRAIG error x 0.9 with ratio and D rewritten", lambda bd: edit_block(bd, 9, score_consistent))
    t("membership change: block 22 replaced by spare block 23", membership_swap)
    t("membership change: block 12 dropped", membership_drop)
    t("label flip: one data label flipped in cohort block 5", label_flip_data)
    t("label flip: primary verdict relabelled tie in summary.json", verdict_flip)
    return tests


def main():
    base = load_bundle()
    checks, rec = run_checks(base)
    tests = corruptions(base)
    out = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": {**{p: sha(b) for p, b in sorted(base["files"].items())},
                   "cache/datasets/study-028/ijcnn1.bz2": sha(base["data"])},
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {"primary_endpoint": rec["primary"]["mean"], **rec},
        "scope": "recomputes block and cohort statistics from the block JSON files; it does not recompute per-point gradient errors, CRAIG subsets or SGD paths",
    }
    text = json.dumps(out, indent=1)
    if "--write" in sys.argv:
        with open(os.path.join(PKG, OUT), "x") as f:
            f.write(text + "\n")
    print(text if "--verbose" in sys.argv else json.dumps({"passed": out["passed"], "failed_checks": [c["name"] for c in checks if not c["ok"]],
                                                          "not_rejected": [t["name"] for t in tests if not t["rejected"]]}, indent=1))
    return 0 if out["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())

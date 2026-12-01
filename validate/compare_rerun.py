"""Compare results/rerun/ with results/extension/ by the PROTOCOL.md rerun rule; writes results/rerun.json.

Rule (PROTOCOL.md, Rerun tolerance): on this laptop every block's D within 1e-9 and the same verdict.
Every other numeric field is also compared and its largest difference reported.
  python3 -B validate/compare_rerun.py [--write]
"""
import gzip
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST, RERUN = "results/extension", "results/rerun"
D_TOL = 1e-9
D_FIELDS = ("stratified_D", "stratified_D10", "uniform_D", "uniform_D10")
RERUN_ONLY = ("pycache_prefix", "dont_write_bytecode")

COMMAND = (
    "set -C; P=.; PY=$P/environment/.venv/bin/python; "
    "NOPYC=$P/results/rerun-nopycache; cd ../../toolkit && "
    "command env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$NOPYC python3 -B -m prt heavy -- "
    "$PY -B -X pycache_prefix=$NOPYC $P/scripts/receipt_run.py $P/results/receipts/rerun.json.gz "
    "../../cache/datasets/study-028/ijcnn1.bz2 -- "
    "$PY -B -X pycache_prefix=$NOPYC $P/scripts/rerun_extension.py > $P/results/rerun-console.log 2>&1"
)


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def sha(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def leaves(node, prefix=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from leaves(v, f"{prefix}.{k}" if prefix else k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from leaves(v, f"{prefix}[{i}]")
    else:
        yield prefix, node


def main():
    names = sorted(n for n in os.listdir(os.path.join(PKG, FIRST)) if n.startswith("block-"))
    rerun_names = sorted(n for n in os.listdir(os.path.join(PKG, RERUN)) if n.startswith("block-"))
    differences, compared = [], []
    n_fields = n_exact = 0
    max_abs = {"D": 0.0, "other": 0.0}
    if names != rerun_names:
        differences.append({"field": "block file set", "first": names, "rerun": rerun_names})
    for name in names:
        if name not in rerun_names:
            continue
        a = dict(leaves(load(f"{FIRST}/{name}")))
        b = dict(leaves(load(f"{RERUN}/{name}")))
        if a.keys() != b.keys():
            differences.append({"field": f"{name} keys", "first_only": sorted(a.keys() - b.keys()), "rerun_only": sorted(b.keys() - a.keys())})
        for key in sorted(a.keys() & b.keys()):
            n_fields += 1
            x, y = a[key], b[key]
            n_exact += x == y
            if isinstance(x, (int, float)) and isinstance(y, (int, float)):
                diff = abs(x - y)
                is_d = key.split(".")[-1] in D_FIELDS
                max_abs["D" if is_d else "other"] = max(max_abs["D" if is_d else "other"], diff)
                if is_d and diff > D_TOL:
                    differences.append({"field": f"{name}:{key}", "first": x, "rerun": y, "abs_diff": diff})
            elif x != y:
                differences.append({"field": f"{name}:{key}", "first": x, "rerun": y})
    compared.append(f"{FIRST}/block-*.json vs {RERUN}/block-*.json: every leaf field ({n_fields} values)")

    s1, s2 = load(f"{FIRST}/summary.json"), load(f"{RERUN}/summary.json")
    s2_meta = {k: s2.get(k) for k in RERUN_ONLY}
    with gzip.open(os.path.join(PKG, "results", "receipts", "rerun.json.gz")) as f:
        receipt = json.load(f)
    for k in RERUN_ONLY:
        s2.pop(k, None)
    a, b = dict(leaves(s1)), dict(leaves(s2))
    verdict_keys = [k for k in a if k.endswith("verdict")]
    for k in verdict_keys:
        if a[k] != b.get(k):
            differences.append({"field": f"summary:{k}", "first": a[k], "rerun": b.get(k)})
    summary_exact = a == b
    compared.append(f"{FIRST}/summary.json vs {RERUN}/summary.json: verdicts ({len(verdict_keys)}) and every leaf field ({len(a)} values)")

    p1 = [json.loads(line) for line in open(os.path.join(PKG, FIRST, "progress.jsonl"))]
    p2 = [json.loads(line) for line in open(os.path.join(PKG, RERUN, "progress.jsonl"))]
    progress_d_exact = [(r["block"], r["stratified_D"]) for r in p1] == [(r["block"], r["stratified_D"]) for r in p2]
    compared.append("progress.jsonl block order and stratified_D")
    if not progress_d_exact:
        differences.append({"field": "progress.jsonl block and stratified_D", "first": len(p1), "rerun": len(p2)})

    rec = {
        "label": "clean rerun",
        "environment": "same locked venv (environment/.venv from environment/uv.lock, no new build); python -B with PYTHONDONTWRITEBYTECODE=1 and pycache_prefix set to a directory that does not exist, so no cached bytecode was read or written; no data or result caches exist in the code",
        "commands": [COMMAND],
        "runner": "scripts/rerun_extension.py (unsealed; calls the sealed src/craig_check.py and src/endpoint.py unchanged; the sealed runner refuses to write anywhere but results/extension/)",
        "first_run": FIRST,
        "rerun_dir": RERUN,
        "compared": compared,
        "excluded_fields": ["progress.jsonl seconds (timings)", "summary.json pycache_prefix and dont_write_bytecode (written by the rerun only)"],
        "tolerances": {"block D fields " + ", ".join(D_FIELDS) + " at f0.1 and f0.3": D_TOL, "verdicts": "exact", "other fields": "reported, not gated"},
        "matched": not differences,
        "differences": differences,
        "stats": {"block_fields": n_fields, "block_fields_bitwise_equal": n_exact, "max_abs_diff_D": max_abs["D"],
                  "max_abs_diff_other": max_abs["other"], "summary_bitwise_equal": summary_exact, "progress_D_equal": progress_d_exact},
        "rerun_receipt": "results/receipts/rerun.json.gz",
        "receipt": {k: receipt[k] for k in ("returncode", "timed_out", "seconds")},
        "started": open(os.path.join(PKG, "results", "rerun-started.txt")).read().strip(),
        "bytecode_flags_seen_by_runner": {k: s2_meta.get(k) for k in RERUN_ONLY},
        "rerun_output_sha256": {f"{RERUN}/{n}": sha(f"{RERUN}/{n}") for n in sorted(os.listdir(os.path.join(PKG, RERUN)))},
    }
    text = json.dumps(rec, indent=1)
    if "--write" in sys.argv:
        with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
            f.write(text + "\n")
    print(json.dumps({"matched": rec["matched"], "stats": rec["stats"], "differences": differences[:5]}, indent=1))
    return 0 if rec["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())

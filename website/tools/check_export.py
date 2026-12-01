"""Check a block record downloaded from the site against claims.json, the validation record and the block files.

Usage, from the package folder: python3 website/tools/check_export.py <export.json>
"""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FIELDS = ("on_ratio", "off_ratio", "D", "craig_err_on", "random_err_on", "craig_err_off", "random_err_off")
SOURCE_KEYS = {"on_ratio": ("_on", "ratio"), "off_ratio": ("_off", "ratio"), "craig_err_on": ("_on", "craig_norm_err"),
               "random_err_on": ("_on", "random_norm_err"), "craig_err_off": ("_off", "craig_norm_err"), "random_err_off": ("_off", "random_norm_err")}


def main(path):
    exp = json.load(open(path))
    problems = []
    site = None
    for rel in ("website/dist/data.json", "website/public/data.json"):
        if os.path.exists(os.path.join(PKG, rel)):
            site = json.load(open(os.path.join(PKG, rel)))
            break
    if site is None:
        problems.append("no built data.json to compare against")
    else:
        if exp.get("data_sha256") != site["data_sha256"]:
            problems.append("data_sha256 differs from the site data")
        if exp.get("package_version") != site["package_version"]:
            problems.append("package_version differs from the site data")
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= claim_ids:
        problems.append(f"claim ids {exp.get('claim_ids')} are not all in claims.json")
    control = exp.get("control")
    if control not in ("stratified", "uniform"):
        problems.append(f"unknown control {control!r}")
    validation = json.load(open(os.path.join(PKG, "results/extension-validation.json")))
    if validation.get("passed") is not True:
        problems.append("the validation record does not pass")
    blocks = exp.get("blocks", [])
    if not 1 <= len(blocks) <= 2:
        problems.append(f"expected 1 or 2 blocks, found {len(blocks)}")
    for rec in blocks:
        rel = f"results/extension/block-{int(rec['block']):02d}.json"
        if rec.get("source") != rel:
            problems.append(f"block {rec['block']}: source {rec.get('source')} is not {rel}")
            continue
        digest = hashlib.sha256(open(os.path.join(PKG, rel), "rb").read()).hexdigest()
        if rec.get("source_sha256") != digest or validation["inputs"].get(rel) != digest:
            problems.append(f"block {rec['block']}: sha256 does not match the file and the validation record")
        raw = json.load(open(os.path.join(PKG, rel)))["f0.1"]
        if control in ("stratified", "uniform"):
            for field in FIELDS:
                truth = raw[f"{control}_D"] if field == "D" else raw[control + SOURCE_KEYS[field][0]][SOURCE_KEYS[field][1]]
                if rec.get(field) != truth:
                    problems.append(f"block {rec['block']}: {field} {rec.get(field)} != {truth}")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({len(blocks)} blocks, control {control})")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

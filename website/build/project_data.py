"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
VALIDATION = "results/extension-validation.json"
ARMS = ("stratified", "uniform")


def sha256(path):
    # The dataset lives in the shared cache beside projects/, so its recorded path is relative to the research root.
    if not os.path.exists(path):
        rel = os.path.relpath(path, PKG)
        path = os.path.join(PKG, "..", "..", rel)
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def block_record(rel, digest):
    raw = json.load(open(os.path.join(PKG, rel)))
    f = raw["f0.1"]
    rec = {"block": raw["block"], "n": raw["n"], "source": rel, "source_sha256": digest,
           "top_decile_share_on": f["top_decile_share_on"], "top_decile_share_off": f["top_decile_share_off"]}
    for arm in ARMS:
        rec[arm] = {"on_ratio": f[f"{arm}_on"]["ratio"], "off_ratio": f[f"{arm}_off"]["ratio"], "D": f[f"{arm}_D"],
                    "craig_err_on": f[f"{arm}_on"]["craig_norm_err"], "random_err_on": f[f"{arm}_on"]["random_norm_err"],
                    "craig_err_off": f[f"{arm}_off"]["craig_norm_err"], "random_err_off": f[f"{arm}_off"]["random_norm_err"]}
    return rec


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    inputs = json.load(open(os.path.join(PKG, VALIDATION)))["inputs"]
    cohort = json.load(open(os.path.join(PKG, "results/extension/summary.json")))["cohort"]
    blocks = []
    for b in cohort:
        rel = f"results/extension/block-{b:02d}.json"
        assert rel in inputs, f"{rel} is not covered by {VALIDATION}"
        blocks.append(block_record(rel, inputs[rel]))
    mean_d = sum(r["stratified"]["D"] for r in blocks) / len(blocks)
    example = min(blocks, key=lambda r: (abs(r["stratified"]["D"] - mean_d), r["block"]))["block"]
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "validation": VALIDATION,
            "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
            "blocks": blocks, "example_block": example}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(data["blocks"]), "blocks, example block", data["example_block"])


if __name__ == "__main__":
    main()

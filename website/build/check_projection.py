"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import build  # noqa: E402

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    expected = build()
    for key in sorted(set(expected) | set(data)):
        if expected.get(key) != data.get(key):
            problems.append(f"field {key} differs from a fresh projection of results/")
    inputs = json.load(open(os.path.join(PKG, data["validation"])))["inputs"]
    for rec in data["blocks"]:
        raw = json.load(open(os.path.join(PKG, rec["source"])))
        if hashlib.sha256(open(os.path.join(PKG, rec["source"]), "rb").read()).hexdigest() != inputs.get(rec["source"]):
            problems.append(f"{rec['source']} hash differs from the validation record")
        if raw["block"] != rec["block"] or raw["f0.1"]["stratified_D"] != rec["stratified"]["D"]:
            problems.append(f"block {rec['block']} differs from {rec['source']}")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['claims'])} claims, {len(data['blocks'])} blocks)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()

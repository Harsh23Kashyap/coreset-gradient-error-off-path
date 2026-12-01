"""Per-block endpoint and cohort analysis for the off-path test (PROTOCOL.md)."""
import math

import numpy as np
from scipy import stats

import craig_check as cc

SEED = 20261201
BLOCK_SIZE = 2000
FRACTION = 0.1
SECONDARY_FRACTION = 0.3
N_RANDOM = 20
MARGIN = math.log(1.25)
SIGN_SHARE = 0.8


def _ratio(X, y, points, craig, randoms):
    e_c = cc.subset_errors(X, y, points, *craig)[0].max()
    e_r = [cc.subset_errors(X, y, points, s, w)[0].max() for s, w in randoms]
    scale = cc.full_grad_norms(X, y, points).max()
    return float(e_c / np.mean(e_r)), float(e_c / scale), float(np.mean(e_r) / scale)


def block_endpoint(X, y, block_id):
    """log(ratio off path) - log(ratio on path), ratio = CRAIG max error / mean random max error, at FRACTION."""
    path = cc.sgd_path(X, y, epochs=20, step0=0.1, seed=SEED + block_id)
    sets = {
        "on": path[1:],
        "off": cc.matched_directions(path[1:], np.random.SeedSequence([SEED, block_id, 2])),
        "off10": cc.matched_directions(path[1:], np.random.SeedSequence([SEED, block_id, 3]), scale=10.0),
    }
    orders = cc.class_orders(X, y, SECONDARY_FRACTION)
    out = {"block": block_id, "n": int(len(X)), "positives": int((y > 0).sum()),
           "path_end_norm": float(np.linalg.norm(path[-1]))}
    for f in (FRACTION, SECONDARY_FRACTION):
        sel, wts, owner = cc.craig_subset(orders, f)
        rng = np.random.default_rng(np.random.SeedSequence([SEED, block_id, int(round(100 * f))]))
        controls = {
            "stratified": [cc.stratified_random_subset(y, f, rng) for _ in range(N_RANDOM)],
            "uniform": [cc.uniform_random_subset(len(X), f, rng) for _ in range(N_RANDOM)],
        }
        res = {}
        for cname, randoms in controls.items():
            for sname, pts in sets.items():
                ratio, e_c, e_r = _ratio(X, y, pts, (sel, wts), randoms)
                res[f"{cname}_{sname}"] = {"ratio": ratio, "craig_norm_err": e_c, "random_norm_err": e_r}
            res[f"{cname}_D"] = math.log(res[f"{cname}_off"]["ratio"]) - math.log(res[f"{cname}_on"]["ratio"])
            res[f"{cname}_D10"] = math.log(res[f"{cname}_off10"]["ratio"]) - math.log(res[f"{cname}_on"]["ratio"])
        for sname, pts in sets.items():
            res[f"straddle_{sname}"] = float(np.mean([cc.straddle_fraction(X, t, owner) for t in pts]))
            res[f"triangle_bound_{sname}"] = float(np.mean([cc.triangle_bound(X, y, t, owner) for t in pts]))
            res[f"top_decile_share_{sname}"] = float(np.mean([cc.top_decile_share(X, y, t) for t in pts]))
        out[f"f{f:.1f}"] = res
    return out


def analyze(D, margin=MARGIN, sign_share=SIGN_SHARE):
    """Mean of per-block D with a 95 percent t interval and the decision rule from PROTOCOL.md."""
    D = np.asarray(D, dtype=float)
    k = len(D)
    mean = float(D.mean())
    sd = float(D.std(ddof=1)) if k > 1 else float("nan")
    half = float(stats.t.ppf(0.975, k - 1) * sd / math.sqrt(k)) if k > 1 else float("inf")
    lo, hi = mean - half, mean + half
    pos = int((D > 0).sum())
    share = max(pos, k - pos) / k
    if lo > 0 and mean >= margin and pos / k >= sign_share:
        verdict = "advantage shrinks off path"
    elif hi < 0 and mean <= -margin and (k - pos) / k >= sign_share:
        verdict = "advantage grows off path"
    elif -margin < lo and hi < margin:
        verdict = "tie within margin"
    else:
        verdict = "inconclusive"
    return {"k": k, "mean": mean, "sd": sd, "ci95": [lo, hi], "half_width": half, "positive_blocks": pos,
            "sign_share": share, "margin": margin, "verdict": verdict}


def blocks_needed(sd, half_width, k_max):
    """Smallest k whose 95 percent t interval half-width is at most `half_width` for a given SD."""
    for k in range(2, k_max + 1):
        if stats.t.ppf(0.975, k - 1) * sd / math.sqrt(k) <= half_width:
            return k
    return None

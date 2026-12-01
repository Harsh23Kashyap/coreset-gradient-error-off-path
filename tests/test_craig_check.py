import json
import math
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import _paths  # noqa: E402,F401
import craig_check as cc  # noqa: E402
import endpoint as ep  # noqa: E402
import run_extension  # noqa: E402
from prt import integrity  # noqa: E402


def toy(n=60, d=4, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.uniform(-1, 1, size=(n, d))
    y = np.where(X[:, 0] + 0.3 * rng.standard_normal(n) > 0, 1.0, -1.0)
    return X, y


def test_first_greedy_pick_maximizes_total_similarity():
    X, _ = toy()
    from sklearn.metrics import pairwise_distances
    dist = pairwise_distances(X)
    order = cc.greedy_order(dist, 10)
    sim = dist.max() - dist
    assert order[0] == int(np.argmax(sim.sum(axis=1)))
    assert len(set(order.tolist())) == 10


def test_craig_weights_cover_each_class_and_full_subset_is_exact():
    X, y = toy()
    orders = cc.class_orders(X, y, 1.0)
    sel, wts, owner = cc.craig_subset(orders, 0.2)
    for c in cc.CLASSES:
        assert wts[y[sel] == c].sum() == (y == c).sum()
    assert np.all(owner[sel] == sel)
    assert np.all(y[owner] == y)
    sel, wts, _ = cc.craig_subset(orders, 1.0)
    theta = np.random.default_rng(1).standard_normal(X.shape[1] + 1)
    err, norm = cc.subset_errors(X, y, theta[None, :], sel, wts)
    assert err[0] < 1e-12 and norm[0] > 0


def test_point_gradients_match_finite_differences():
    X, y = toy(n=8)
    theta = np.random.default_rng(2).standard_normal(X.shape[1] + 1)

    def loss(t):
        return float(np.sum(np.log1p(np.exp(-y * (X @ t[:-1] + t[-1]))) + 0.5 * cc.LAM * t[:-1] @ t[:-1]))

    g = cc.point_grads(X, y, theta).sum(axis=0)
    num = np.array([(loss(theta + h) - loss(theta - h)) / 2e-6 for h in 1e-6 * np.eye(len(theta))])
    assert np.allclose(g, num, atol=1e-5)


def test_random_subset_weights_sum_to_class_sizes():
    X, y = toy()
    rng = np.random.default_rng(3)
    sel, wts = cc.stratified_random_subset(y, 0.25, rng)
    for c in cc.CLASSES:
        assert math.isclose(wts[y[sel] == c].sum(), (y == c).sum())
    sel, wts = cc.uniform_random_subset(len(X), 0.25, rng)
    assert len(set(sel.tolist())) == len(sel) == 15 and math.isclose(wts.sum(), 60.0)


def test_matched_directions_keep_norms():
    pts = np.random.default_rng(4).standard_normal((5, 7))
    off = cc.matched_directions(pts, 5, scale=10.0)
    assert np.allclose(np.linalg.norm(off, axis=1), 10.0 * np.linalg.norm(pts, axis=1))


def test_analyze_decision_rule():
    rng = np.random.default_rng(5)
    assert ep.analyze(-0.5 + 0.05 * rng.standard_normal(20))["verdict"] == "advantage grows off path"
    assert ep.analyze(0.5 + 0.05 * rng.standard_normal(20))["verdict"] == "advantage shrinks off path"
    assert ep.analyze(0.02 * rng.standard_normal(20))["verdict"] == "tie within margin"
    assert ep.analyze(rng.standard_normal(20))["verdict"] == "inconclusive"


def test_blocks_needed_matches_t_interval():
    k = ep.blocks_needed(0.232, ep.MARGIN / 2, 21)
    assert k == 20
    assert ep.blocks_needed(0.464, ep.MARGIN / 2, 21) is None


def test_runner_refuses_without_seal_changed_seal_or_existing_output(tmp_path):
    pkg = str(tmp_path)
    assert run_extension.preflight(pkg) == ["no seal: results/freeze.json is missing"]
    (tmp_path / "PROTOCOL.md").write_text("x\n")
    integrity.seal(pkg, ["PROTOCOL.md"])
    assert run_extension.preflight(pkg) == []
    (tmp_path / "PROTOCOL.md").write_text("changed\n")
    assert run_extension.preflight(pkg) == ["changed: PROTOCOL.md"]
    (tmp_path / "PROTOCOL.md").write_text("x\n")
    os.makedirs(tmp_path / "results" / "extension")
    assert "first results are never overwritten" in run_extension.preflight(pkg)[0]
    with pytest.raises(SystemExit):
        run_extension.main(pkg)


def test_open_new_refuses_existing_file(tmp_path):
    p = tmp_path / "a.json"
    with integrity.open_new(str(p)) as f:
        json.dump({}, f)
    with pytest.raises(FileExistsError):
        integrity.open_new(str(p))

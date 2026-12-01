"""Gradient approximation error of CRAIG coresets against random subsets for L2-regularized logistic regression.

Written from the paper's description (arXiv 1906.01827v3, Sections 3 and 5.1). The released code has no license
and is not used here.
"""
import numpy as np
from sklearn.datasets import load_svmlight_file
from sklearn.metrics import pairwise_distances

LAM = 1e-5
CLASSES = (-1.0, 1.0)


def load_libsvm(path, n_features=22):
    X, y = load_svmlight_file(path, n_features=n_features)
    return np.asarray(X.todense(), dtype=np.float64), np.where(y > 0, 1.0, -1.0)


def partition(n, block_size, seed):
    order = np.random.default_rng(seed).permutation(n)
    return [order[i * block_size:(i + 1) * block_size] for i in range(n // block_size)]


def class_size(fraction, n_c):
    return max(1, int(np.floor(fraction * n_c + 0.5)))


def greedy_order(dist, k):
    """Facility location greedy with similarity = largest distance minus distance. Prefixes of the order are
    the greedy solutions for every smaller k."""
    sim = dist.max() - dist
    cover = np.zeros(len(dist))
    picks = []
    for _ in range(k):
        gains = np.maximum(sim - cover, 0.0).sum(axis=1)
        gains[picks] = -1.0
        j = int(np.argmax(gains))
        picks.append(j)
        cover = np.maximum(cover, sim[j])
    return np.array(picks, dtype=int)


def class_orders(X, y, max_fraction):
    out = {}
    for c in CLASSES:
        idx = np.flatnonzero(y == c)
        dist = pairwise_distances(X[idx], metric="euclidean")
        out[c] = (idx, dist, greedy_order(dist, class_size(max_fraction, len(idx))))
    return out


def craig_subset(orders, fraction):
    """Returns selected indices, weights (points assigned to each pick) and each point's assigned pick."""
    sel, wts = [], []
    assigned = {}
    for c, (idx, dist, order) in orders.items():
        picks = order[:class_size(fraction, len(idx))]
        nearest = dist[:, picks].argmin(axis=1)
        sel.append(idx[picks])
        wts.append(np.bincount(nearest, minlength=len(picks)).astype(float))
        assigned.update(zip(idx.tolist(), idx[picks][nearest].tolist()))
    n = sum(len(v[0]) for v in orders.values())
    owner = np.array([assigned[i] for i in range(n)], dtype=int)
    return np.concatenate(sel), np.concatenate(wts), owner


def facility_cost(orders, fraction):
    return float(sum(dist[:, order[:class_size(fraction, len(idx))]].min(axis=1).sum()
                     for idx, dist, order in orders.values()))


def uniform_random_subset(n, fraction, rng):
    k = int(fraction * n)
    return rng.choice(n, size=k, replace=False), np.full(k, 1.0 / fraction)


def stratified_random_subset(y, fraction, rng):
    sel, wts = [], []
    for c in CLASSES:
        idx = np.flatnonzero(y == c)
        k = class_size(fraction, len(idx))
        sel.append(rng.choice(idx, size=k, replace=False))
        wts.append(np.full(k, len(idx) / k))
    return np.concatenate(sel), np.concatenate(wts)


def sigmoid(z):
    return 0.5 * (1.0 + np.tanh(0.5 * z))


def point_grads(X, y, theta, lam=LAM):
    """Per-point gradients of log(1 + exp(-y (w.x + b))) + 0.5 lam ||w||^2 at theta = [w, b]."""
    w, b = theta[:-1], theta[-1]
    s = -y * sigmoid(-y * (X @ w + b))
    G = np.empty((len(X), len(theta)))
    G[:, :-1] = s[:, None] * X + lam * w
    G[:, -1] = s
    return G


def sgd_path(X, y, epochs, step0, seed, lam=LAM):
    rng = np.random.default_rng(seed)
    theta = np.zeros(X.shape[1] + 1)
    path = [theta.copy()]
    for e in range(epochs):
        step = step0 / (1.0 + e)
        for i in rng.permutation(len(X)):
            s = -y[i] * sigmoid(-y[i] * (X[i] @ theta[:-1] + theta[-1]))
            theta[:-1] -= step * (s * X[i] + lam * theta[:-1])
            theta[-1] -= step * s
        path.append(theta.copy())
    return np.array(path)


def matched_directions(points, seed, scale=1.0):
    """Random directions with the same norms as `points` (times `scale`)."""
    u = np.random.default_rng(seed).standard_normal(points.shape)
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    return u * (scale * np.linalg.norm(points, axis=1, keepdims=True))


def subset_errors(X, y, points, sel, wts):
    """Per-point ||full gradient - weighted subset gradient|| / n, and per-point ||full gradient|| / n."""
    n = len(X)
    err, norm = [], []
    for theta in points:
        G = point_grads(X, y, theta)
        full = G.sum(axis=0)
        sub = (wts[:, None] * G[sel]).sum(axis=0)
        err.append(np.linalg.norm(full - sub) / n)
        norm.append(np.linalg.norm(full) / n)
    return np.array(err), np.array(norm)


def full_grad_norms(X, y, points):
    return np.array([np.linalg.norm(point_grads(X, y, t).sum(axis=0)) / len(X) for t in points])


def straddle_fraction(X, theta, owner):
    """Share of points on the other side of the decision boundary from the pick they are assigned to."""
    score = X @ theta[:-1] + theta[-1]
    return float(np.mean(np.sign(score) != np.sign(score[owner])))


def triangle_bound(X, y, theta, owner):
    """Sum over points of ||grad_i - grad_owner(i)|| / n at theta: the Section 3.1 upper bound evaluated at theta."""
    G = point_grads(X, y, theta)
    return float(np.linalg.norm(G - G[owner], axis=1).sum() / len(X))


def top_decile_share(X, y, theta):
    """Share of the summed per-point gradient norms carried by the 10 percent of points with the largest norms."""
    g = np.sort(np.linalg.norm(point_grads(X, y, theta), axis=1))[::-1]
    return float(g[:max(1, len(g) // 10)].sum() / g.sum())


def block_summary(X, y, points, fractions, n_random, seed_seq, orders, control="uniform"):
    """Normalized max error over `points` for CRAIG and for `n_random` random subsets at each fraction."""
    scale = full_grad_norms(X, y, points).max()
    rows = []
    for fi, f in enumerate(fractions):
        sel, wts, _ = craig_subset(orders, f)
        e_c = subset_errors(X, y, points, sel, wts)[0].max() / scale
        rand = []
        for r in range(n_random):
            rng = np.random.default_rng(seed_seq.spawn(1)[0])
            if control == "uniform":
                rs, rw = uniform_random_subset(len(X), f, rng)
            else:
                rs, rw = stratified_random_subset(y, f, rng)
            rand.append(subset_errors(X, y, points, rs, rw)[0].max() / scale)
        rows.append({"fraction": round(f, 2), "craig": float(e_c), "random_runs": [float(v) for v in rand],
                     "random_mean": float(np.mean(rand)), "ratio": float(e_c / np.mean(rand))})
    return rows

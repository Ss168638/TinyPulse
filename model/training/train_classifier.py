"""Pure-NumPy CART Random Forest trainer for TinyPulse ESP8266."""

import numpy as np

CLASS_NAMES = ["NO_FINGER", "VALID_PULSE", "MOTION_NOISE"]


def _gini(y: np.ndarray) -> float:
    _, counts = np.unique(y, return_counts=True)
    probs = counts / len(y)
    return float(1.0 - np.sum(probs * probs))


def _fit_tree(x, y, depth, max_depth, min_leaf, rng):
    if depth >= max_depth or len(y) < 2 * min_leaf or len(np.unique(y)) == 1:
        return {"leaf": int(np.bincount(y).argmax())}

    best_score, best_split = 1e9, None
    feat_subset = rng.choice(x.shape[1], size=max(2, int(np.sqrt(x.shape[1]))), replace=False)
    for feat in feat_subset:
        vals = np.unique(x[:, feat])
        if len(vals) < 2:
            continue
        thresholds = np.quantile(vals, np.linspace(0.1, 0.9, min(12, len(vals))))
        for thresh in thresholds:
            left = y[x[:, feat] <= thresh]
            right = y[x[:, feat] > thresh]
            if len(left) < min_leaf or len(right) < min_leaf:
                continue
            score = (len(left) * _gini(left) + len(right) * _gini(right)) / len(y)
            if score < best_score:
                best_score = score
                best_split = (int(feat), float(thresh))

    if best_split is None:
        return {"leaf": int(np.bincount(y).argmax())}
    feat, thresh = best_split
    mask = x[:, feat] <= thresh
    return {
        "feat": feat,
        "thresh": thresh,
        "left": _fit_tree(x[mask], y[mask], depth + 1, max_depth, min_leaf, rng),
        "right": _fit_tree(x[~mask], y[~mask], depth + 1, max_depth, min_leaf, rng),
    }


def _predict_tree(node: dict, row: np.ndarray) -> int:
    while "leaf" not in node:
        node = node["left"] if row[node["feat"]] <= node["thresh"] else node["right"]
    return node["leaf"]


def train_and_evaluate(features: np.ndarray, labels: np.ndarray, seed: int = 42):
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(labels))
    split = int(0.8 * len(labels))
    x_tr, y_tr = features[idx[:split]], labels[idx[:split]]
    x_val, y_val = features[idx[split:]], labels[idx[split:]]

    trees = []
    for _ in range(7):
        boot = rng.integers(0, len(y_tr), size=len(y_tr))
        trees.append(_fit_tree(x_tr[boot], y_tr[boot], 0, 5, 3, rng))

    preds = np.array([
        np.bincount([_predict_tree(t, row) for t in trees], minlength=3).argmax()
        for row in x_val
    ])
    acc = float(np.mean(preds == y_val))
    for c, name in enumerate(CLASS_NAMES):
        c_mask = y_val == c
        c_acc = float(np.mean(preds[c_mask] == c)) if np.any(c_mask) else 0.0
        print(f"  {name:14s}: {c_acc:.1%} ({int(np.sum(c_mask))} val windows)")
    return trees, acc

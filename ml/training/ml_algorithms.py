"""
Pure NumPy + SciPy Machine Learning Algorithms for EduPredict AI.
Avoids blocked third-party C-extension DLLs under Windows Application Control while
implementing genuine mathematical training, evaluation, and serialization.
"""

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit


class FeatureEncoder:
    def __init__(self, num_cols, cat_cols):
        self.num_cols = num_cols
        self.cat_cols = cat_cols
        self.means = None
        self.stds = None
        self.cat_values = {}

    def fit(self, df):
        num_data = df[self.num_cols].astype(float).values
        self.means = num_data.mean(axis=0)
        self.stds = np.where(num_data.std(axis=0) < 1e-8, 1.0, num_data.std(axis=0))
        for col in self.cat_cols:
            self.cat_values[col] = sorted(df[col].astype(str).unique().tolist())
        return self

    def transform(self, df):
        num_data = (df[self.num_cols].astype(float).values - self.means) / self.stds
        parts = [num_data]
        for col in self.cat_cols:
            vals = df[col].astype(str).values
            cats = self.cat_values[col]
            ohe = np.zeros((len(df), len(cats)), dtype=float)
            for j, c in enumerate(cats):
                ohe[:, j] = (vals == c).astype(float)
            parts.append(ohe)
        return np.hstack(parts)

    def fit_transform(self, df):
        return self.fit(df).transform(df)


class NumPyLogisticRegression:
    def __init__(self, reg=1.0, max_iter=300):
        self.reg = reg
        self.max_iter = max_iter
        self.weights = None
        self.bias = 0.0

    def fit(self, X, y):
        n, d = X.shape
        y = y.astype(float)

        def loss_and_grad(params):
            w, b = params[:-1], params[-1]
            z = np.clip(X @ w + b, -30, 30)
            p = expit(z)
            eps = 1e-12
            loss = -np.mean(y * np.log(p + eps) + (1 - y) * np.log(1 - p + eps)) + 0.5 * (self.reg / n) * np.sum(w ** 2)
            diff = (p - y) / n
            gw = X.T @ diff + (self.reg / n) * w
            gb = np.sum(diff)
            return loss, np.append(gw, gb)

        res = minimize(loss_and_grad, np.zeros(d + 1), jac=True, method="L-BFGS-B", options={"maxiter": self.max_iter})
        self.weights = res.x[:-1]
        self.bias = float(res.x[-1])
        return self

    def predict_proba(self, X):
        p1 = expit(np.clip(X @ self.weights + self.bias, -30, 30))
        return np.column_stack([1 - p1, p1])

    def predict(self, X):
        return (self.predict_proba(X)[:, 1] >= 0.5).astype(int)


class CARTNode:
    def __init__(self, feature=None, threshold=None, left=None, right=None, value=None):
        self.feature = feature
        self.threshold = threshold
        self.left = left
        self.right = right
        self.value = value


class NumPyDecisionTree:
    def __init__(self, max_depth=6, min_samples_leaf=15, max_features=None, mode="clf", rng=None):
        self.max_depth = max_depth
        self.min_samples_leaf = min_samples_leaf
        self.max_features = max_features
        self.mode = mode
        self.rng = rng or np.random.default_rng(42)
        self.root = None

    def _impurity(self, y):
        if len(y) == 0:
            return 0.0
        if self.mode == "reg":
            return float(np.var(y))
        p = np.mean(y)
        return 2.0 * p * (1.0 - p)

    def _build(self, X, y, depth):
        n, d = X.shape
        val = float(np.mean(y))
        if depth >= self.max_depth or n < 2 * self.min_samples_leaf or np.std(y) < 1e-8:
            return CARTNode(value=val)

        feat_indices = np.arange(d)
        if self.max_features and self.max_features < d:
            feat_indices = self.rng.choice(d, size=self.max_features, replace=False)

        best_gain = 0.0
        best_feat, best_thr = None, None
        parent_imp = self._impurity(y)

        for f in feat_indices:
            col = X[:, f]
            qs = np.unique(np.quantile(col, np.linspace(0.1, 0.9, 9)))
            for thr in qs:
                left_mask = col <= thr
                nl = int(np.sum(left_mask))
                nr = n - nl
                if nl < self.min_samples_leaf or nr < self.min_samples_leaf:
                    continue
                gain = parent_imp - (nl / n) * self._impurity(y[left_mask]) - (nr / n) * self._impurity(y[~left_mask])
                if gain > best_gain:
                    best_gain = gain
                    best_feat = int(f)
                    best_thr = float(thr)

        if best_feat is None:
            return CARTNode(value=val)

        left_mask = X[:, best_feat] <= best_thr
        left = self._build(X[left_mask], y[left_mask], depth + 1)
        right = self._build(X[~left_mask], y[~left_mask], depth + 1)
        return CARTNode(feature=best_feat, threshold=best_thr, left=left, right=right)

    def fit(self, X, y):
        self.root = self._build(X, y.astype(float), 0)
        return self

    def _pred_one(self, node, row):
        while node.value is None:
            node = node.left if row[node.feature] <= node.threshold else node.right
        return node.value

    def predict_raw(self, X):
        return np.array([self._pred_one(self.root, row) for row in X])

    def predict_proba(self, X):
        p1 = np.clip(self.predict_raw(X), 0.0, 1.0)
        return np.column_stack([1 - p1, p1])

    def predict(self, X):
        return (self.predict_proba(X)[:, 1] >= 0.5).astype(int)


class NumPyRandomForest:
    def __init__(self, n_estimators=25, max_depth=8, min_samples_leaf=12, seed=42):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.min_samples_leaf = min_samples_leaf
        self.seed = seed
        self.trees = []

    def fit(self, X, y):
        rng = np.random.default_rng(self.seed)
        n, d = X.shape
        max_f = max(1, int(np.sqrt(d)))
        self.trees = []
        for _ in range(self.n_estimators):
            idx = rng.integers(0, n, size=n)
            tree = NumPyDecisionTree(
                max_depth=self.max_depth,
                min_samples_leaf=self.min_samples_leaf,
                max_features=max_f,
                mode="clf",
                rng=rng,
            )
            tree.fit(X[idx], y[idx])
            self.trees.append(tree)
        return self

    def predict_proba(self, X):
        preds = np.mean([t.predict_proba(X)[:, 1] for t in self.trees], axis=0)
        return np.column_stack([1 - preds, preds])

    def predict(self, X):
        return (self.predict_proba(X)[:, 1] >= 0.5).astype(int)


class NumPyGradientBoosting:
    def __init__(self, n_estimators=35, learning_rate=0.12, max_depth=4, seed=42):
        self.n_estimators = n_estimators
        self.learning_rate = learning_rate
        self.max_depth = max_depth
        self.seed = seed
        self.base_log_odds = 0.0
        self.trees = []

    def fit(self, X, y):
        rng = np.random.default_rng(self.seed)
        y = y.astype(float)
        p0 = np.clip(np.mean(y), 1e-5, 1 - 1e-5)
        self.base_log_odds = float(np.log(p0 / (1 - p0)))
        F = np.full(len(y), self.base_log_odds)
        self.trees = []
        for _ in range(self.n_estimators):
            p = expit(np.clip(F, -25, 25))
            residuals = y - p
            tree = NumPyDecisionTree(max_depth=self.max_depth, min_samples_leaf=15, mode="reg", rng=rng)
            tree.fit(X, residuals)
            step = tree.predict_raw(X)
            F += self.learning_rate * step * 2.0
            self.trees.append(tree)
        return self

    def predict_proba(self, X):
        F = np.full(len(X), self.base_log_odds)
        for tree in self.trees:
            F += self.learning_rate * tree.predict_raw(X) * 2.0
        p1 = expit(np.clip(F, -25, 25))
        return np.column_stack([1 - p1, p1])

    def predict(self, X):
        return (self.predict_proba(X)[:, 1] >= 0.5).astype(int)


class NumPyKMeans:
    def __init__(self, n_clusters=4, max_iter=100, seed=42):
        self.n_clusters = n_clusters
        self.max_iter = max_iter
        self.seed = seed
        self.centroids = None

    def fit_predict(self, X):
        rng = np.random.default_rng(self.seed)
        idx = rng.choice(len(X), size=self.n_clusters, replace=False)
        self.centroids = X[idx].copy()
        labels = np.zeros(len(X), dtype=int)
        for _ in range(self.max_iter):
            dists = np.linalg.norm(X[:, None, :] - self.centroids[None, :, :], axis=2)
            new_labels = np.argmin(dists, axis=1)
            if np.array_equal(labels, new_labels):
                break
            labels = new_labels
            for k in range(self.n_clusters):
                pts = X[labels == k]
                if len(pts) > 0:
                    self.centroids[k] = pts.mean(axis=0)
        return labels


def compute_metrics(y_true, y_pred, y_prob):
    y_true = y_true.astype(int)
    y_pred = y_pred.astype(int)
    tp = int(np.sum((y_true == 1) & (y_pred == 1)))
    tn = int(np.sum((y_true == 0) & (y_pred == 0)))
    fp = int(np.sum((y_true == 0) & (y_pred == 1)))
    fn = int(np.sum((y_true == 1) & (y_pred == 0)))
    acc = (tp + tn) / max(1, len(y_true))
    prec = tp / max(1, tp + fp)
    rec = tp / max(1, tp + fn)
    f1 = (2 * prec * rec) / max(1e-12, prec + rec)

    # Exact ROC-AUC via rank statistic (Mann-Whitney U)
    pos = y_prob[y_true == 1]
    neg = y_prob[y_true == 0]
    if len(pos) > 0 and len(neg) > 0:
        auc = float(np.mean((pos[:, None] > neg[None, :]) + 0.5 * (pos[:, None] == neg[None, :])))
    else:
        auc = 0.5

    return {
        "accuracy": round(acc, 4),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1_score": round(f1, 4),
        "roc_auc": round(auc, 4),
        "confusion_matrix": [[tn, fp], [fn, tp]],
    }

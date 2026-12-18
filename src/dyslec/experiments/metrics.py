"""Evaluation metrics and inner-CV scorers for binary dyslexia classification."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    make_scorer,
    matthews_corrcoef,
    precision_score,
    recall_score,
    roc_auc_score,
)


def get_inner_scoring_dict() -> dict[str, Any]:
    """Return multi-metric dictionary for inner cross-validation (dyslexic=1 positive)."""
    return {
        "balanced_accuracy": "balanced_accuracy",
        "f1": make_scorer(f1_score, pos_label=1, zero_division=0),
        "roc_auc": "roc_auc",
        "sensitivity": make_scorer(recall_score, pos_label=1, zero_division=0),
        "specificity": make_scorer(recall_score, pos_label=0, zero_division=0),
    }


def compute_binary_classification_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_score: np.ndarray,
) -> dict[str, Any]:
    """Compute full suite of binary classification metrics with dyslexic=1 as positive class."""
    y_t = np.asarray(y_true, dtype=int)
    y_p = np.asarray(y_pred, dtype=int)
    y_s = np.asarray(y_score, dtype=float)

    cm = confusion_matrix(y_t, y_p, labels=[0, 1])
    tn, fp, fn, tp = (int(cm[0, 0]), int(cm[0, 1]), int(cm[1, 0]), int(cm[1, 1]))
    specificity = float(tn / (tn + fp)) if (tn + fp) > 0 else float("nan")
    sensitivity = float(recall_score(y_t, y_p, pos_label=1, zero_division=0))

    has_both_classes = len(np.unique(y_t)) == 2
    valid_scores = np.all(np.isfinite(y_s))
    roc_auc = (
        float(roc_auc_score(y_t, y_s))
        if (has_both_classes and valid_scores)
        else float("nan")
    )
    pr_auc = (
        float(average_precision_score(y_t, y_s))
        if (np.any(y_t == 1) and valid_scores)
        else float("nan")
    )

    return {
        "accuracy": float(accuracy_score(y_t, y_p)),
        "balanced_accuracy": float(balanced_accuracy_score(y_t, y_p)),
        "precision": float(precision_score(y_t, y_p, pos_label=1, zero_division=0)),
        "recall": sensitivity,
        "sensitivity": sensitivity,
        "specificity": specificity,
        "f1": float(f1_score(y_t, y_p, pos_label=1, zero_division=0)),
        "roc_auc": roc_auc,
        "pr_auc": pr_auc,
        "mcc": float(matthews_corrcoef(y_t, y_p)),
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
    }

"""Evaluation metrics. Every function takes plain arrays, so each can be checked by hand."""

import math

import numpy as np
from sklearn.metrics import (
    average_precision_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_recall_fscore_support,
)

Z_95 = 1.959963984540054


def wilson_interval(successes: int, trials: int) -> list[float] | None:
    """Return a 95% interval for a proportion, valid even for small counts or 0 and 100%."""
    if trials == 0:
        return None
    rate = successes / trials
    denominator = 1 + Z_95**2 / trials
    centre = (rate + Z_95**2 / (2 * trials)) / denominator
    margin = Z_95 * math.sqrt(rate * (1 - rate) / trials + Z_95**2 / (4 * trials**2)) / denominator
    return [max(0.0, centre - margin), min(1.0, centre + margin)]


def threshold_for_fpr(benign_scores: np.ndarray, budget: float) -> float:
    """Return the lowest threshold keeping `score > threshold` within the budget on benign rows.

    Scores that tie at the threshold are all left unflagged, so the budget is never exceeded.
    """
    return float(np.quantile(benign_scores, 1 - budget, method="higher"))


def threshold_for_best_f1(target: np.ndarray, scores: np.ndarray) -> float:
    """Return the threshold with the highest F1, for use as `score > threshold`."""
    precision, recall, thresholds = precision_recall_curve(target, scores)
    if len(thresholds) == 0:
        return float(np.max(scores))
    with np.errstate(invalid="ignore", divide="ignore"):
        f1 = np.nan_to_num(2 * precision[:-1] * recall[:-1] / (precision[:-1] + recall[:-1]))
    # The curve flags scores >= threshold, so step just below it to match `>`.
    return float(np.nextafter(thresholds[int(np.argmax(f1))], -np.inf))


def precision_at_base_rate(recall: float, fpr: float, base_rate: float) -> float | None:
    """Restate precision for a different attack rate, holding recall and FPR fixed."""
    flagged = recall * base_rate + fpr * (1 - base_rate)
    return None if flagged == 0 else recall * base_rate / flagged


def binary_counts(target: np.ndarray, flagged: np.ndarray) -> dict[str, int]:
    return {
        "true_positive": int((flagged & (target == 1)).sum()),
        "false_positive": int((flagged & (target == 0)).sum()),
        "false_negative": int((~flagged & (target == 1)).sum()),
        "true_negative": int((~flagged & (target == 0)).sum()),
    }


def binary_metrics(target: np.ndarray, flagged: np.ndarray, base_rates: list[float]) -> dict:
    """Compute metrics at one operating point. Undefined values are None, never zero."""
    counts = binary_counts(target, flagged)
    tp, fp = counts["true_positive"], counts["false_positive"]
    fn, tn = counts["false_negative"], counts["true_negative"]
    attacks, benign = tp + fn, fp + tn
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / attacks if attacks else None
    fpr = fp / benign if benign else None
    f1 = 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else None
    restated = {}
    if recall is not None and fpr is not None:
        restated = {str(r): precision_at_base_rate(recall, fpr, r) for r in base_rates}
    return {
        **counts,
        "precision": precision,
        "recall": recall,
        "recall_interval": wilson_interval(tp, attacks),
        "f1": f1,
        "false_positive_rate": fpr,
        "false_positive_rate_interval": wilson_interval(fp, benign),
        "precision_at_base_rate": restated,
    }


def pr_auc(target: np.ndarray, scores: np.ndarray) -> float | None:
    """Average precision. Undefined without both classes."""
    if target.min() == target.max():
        return None
    return float(average_precision_score(target, scores))


def per_label_detection(
    labels: np.ndarray, flagged: np.ndarray, low_confidence_flows: int
) -> dict[str, dict]:
    """Report the flagged share of each label, with intervals and low-confidence flags."""
    result = {}
    for label in sorted(set(labels)):
        rows = labels == label
        total = int(rows.sum())
        detected = int(flagged[rows].sum())
        result[str(label)] = {
            "flows": total,
            "flagged": detected,
            "flagged_share": detected / total,
            "interval": wilson_interval(detected, total),
            "low_confidence": total < low_confidence_flows,
        }
    return result


def multiclass_metrics(
    target: np.ndarray, predicted: np.ndarray, classes: list[str], low_confidence_flows: int
) -> dict:
    """Per-class results and a confusion matrix over a fixed class order."""
    precision, recall, f1, support = precision_recall_fscore_support(
        target, predicted, labels=classes, zero_division=0
    )
    per_class = {}
    for index, label in enumerate(classes):
        flows = int(support[index])
        correct = int(((target == label) & (predicted == label)).sum())
        per_class[label] = {
            "flows": flows,
            "precision": float(precision[index]),
            "recall": float(recall[index]),
            "recall_interval": wilson_interval(correct, flows),
            "f1": float(f1[index]),
            "low_confidence": flows < low_confidence_flows,
        }
    attack_classes = [label for label in classes if label != "BENIGN"]
    return {
        "classes": classes,
        "macro_f1": float(f1_score(target, predicted, labels=classes, average="macro")),
        "macro_f1_attacks_only": float(
            f1_score(target, predicted, labels=attack_classes, average="macro", zero_division=0)
        ),
        "balanced_accuracy": float(balanced_accuracy_score(target, predicted)),
        "per_class": per_class,
        "confusion_matrix": confusion_matrix(target, predicted, labels=classes).tolist(),
    }

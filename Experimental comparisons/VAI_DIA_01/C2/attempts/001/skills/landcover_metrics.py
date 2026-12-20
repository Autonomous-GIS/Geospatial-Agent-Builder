"""Small categorical accuracy summaries; not a design-based estimator by itself."""
from math import isfinite


def confusion_summary(reference, mapped, labels, weights=None):
    """Return matrix[reference][mapped], OA, producer and user accuracies.

    If weights are supplied, matrix entries are weighted sums. Supply valid
    design weights and perform design-consistent uncertainty analysis separately.
    """
    labels = list(labels)
    if len(set(labels)) != len(labels):
        raise ValueError("labels must be unique")
    ref, pred = list(reference), list(mapped)
    if len(ref) != len(pred):
        raise ValueError("reference and mapped must have equal length")
    if weights is None:
        w = [1.0] * len(ref)
    else:
        w = list(weights)
        if len(w) != len(ref):
            raise ValueError("weights must match observations")
    index = {label: i for i, label in enumerate(labels)}
    matrix = [[0.0 for _ in labels] for _ in labels]
    for r, p, weight in zip(ref, pred, w):
        if r not in index or p not in index:
            raise ValueError("observed class absent from labels")
        weight = float(weight)
        if not isfinite(weight) or weight < 0:
            raise ValueError("weights must be finite and non-negative")
        matrix[index[r]][index[p]] += weight
    total = sum(map(sum, matrix))
    if total <= 0:
        raise ValueError("no positive-weight observations")
    row_totals = [sum(row) for row in matrix]  # reference support
    col_totals = [sum(matrix[i][j] for i in range(len(labels))) for j in range(len(labels))]
    diag = [matrix[i][i] for i in range(len(labels))]
    divide = lambda a, b: a / b if b else None
    return {
        "labels": labels,
        "matrix": matrix,
        "total_weight": total,
        "overall_accuracy": sum(diag) / total,
        "producer_accuracy": [divide(diag[i], row_totals[i]) for i in range(len(labels))],
        "user_accuracy": [divide(diag[i], col_totals[i]) for i in range(len(labels))],
        "reference_support": row_totals,
        "mapped_support": col_totals,
    }

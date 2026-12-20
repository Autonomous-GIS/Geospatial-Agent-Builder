"""Small pure-Python summaries for categorical proximity scenarios.

Input layout: one sequence per scenario, with values in a consistent feature order.
None is preserved as an explicit missing/unmatched state. This helper does not do GIS.
"""
import json
import math


def _key(value):
    if value is None:
        return "null:None"
    if isinstance(value, bool):
        return "bool:" + json.dumps(value)
    if isinstance(value, (int, float)):
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError("scenario categories must be finite JSON scalars")
        return type(value).__name__ + ":" + json.dumps(value, sort_keys=True)
    if isinstance(value, str):
        return "str:" + json.dumps(value, ensure_ascii=False)
    raise TypeError("scenario categories must be str, int, finite float, bool, or None")


def categorical_stability(scenarios):
    """Summarize per-feature labels over scenarios.

    Args:
        scenarios: Iterable of scenario sequences (scenario-major). Each sequence
            must contain one scalar label per feature in identical feature order.
            Use None for missing/unmatched; it is counted as a state and included
            in baseline agreement, but excluded from observed-label modal fraction.

    Returns:
        A list indexed by feature position. Each record includes scenario count,
        missing count, category counts, modal fractions (ties not resolved), and
        fraction agreeing with scenario 0. An empty scenario collection returns [].

    Raises:
        ValueError: ragged scenario input or non-finite numeric label.
        TypeError: unsupported label type.
    """
    columns = [list(s) for s in scenarios]
    if not columns:
        return []
    n = len(columns[0])
    if any(len(col) != n for col in columns):
        raise ValueError("all scenarios must have the same number of features")
    result = []
    for i in range(n):
        vals = [col[i] for col in columns]
        counts = {}
        original = {}
        for value in vals:
            k = _key(value)
            counts[k] = counts.get(k, 0) + 1
            original[k] = value
        ordered = sorted(counts, key=lambda k: k)
        count_rows = [{"value": original[k], "count": counts[k]} for k in ordered]
        n_missing = sum(v is None for v in vals)
        observed = len(vals) - n_missing
        mode_all = max(counts.values()) / len(vals) if vals else None
        obs_counts = [counts[k] for k in ordered if original[k] is not None]
        mode_observed = max(obs_counts) / observed if observed else None
        baseline_agreement = (sum(_key(v) == _key(vals[0]) for v in vals) / len(vals)) if vals else None
        result.append({
            "feature_index": i,
            "n_scenarios": len(vals),
            "n_missing": n_missing,
            "counts": count_rows,
            "modal_fraction_including_missing": mode_all,
            "modal_fraction_observed": mode_observed,
            "baseline_agreement": baseline_agreement,
        })
    return result

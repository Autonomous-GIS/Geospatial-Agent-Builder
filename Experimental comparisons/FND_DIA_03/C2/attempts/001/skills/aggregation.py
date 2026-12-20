from collections import OrderedDict
from math import isfinite


def aggregate_ratio(rows, group_key, numerator_key, denominator_key, scale=1.0):
    """Aggregate compatible ratio components, exposing incomplete and zero-denominator groups.

    Each row is a mapping. Missing component rows are excluded from partial sums,
    but the group rate is withheld unless every row is complete. This helper does
    not establish that components are conceptually compatible or spatially valid.
    """
    if not isinstance(scale, (int, float)) or not isfinite(scale):
        raise ValueError("scale must be finite numeric")
    groups = OrderedDict()
    for row in rows:
        key = row[group_key]
        state = groups.setdefault(key, {"numerator": 0.0, "denominator": 0.0,
                                        "rows": 0, "complete_rows": 0})
        state["rows"] += 1
        n, d = row.get(numerator_key), row.get(denominator_key)
        if n is None or d is None:
            continue
        if not isinstance(n, (int, float)) or not isinstance(d, (int, float)) or not isfinite(n) or not isfinite(d):
            raise ValueError("ratio components must be finite numeric or None")
        if d < 0:
            raise ValueError("denominator cannot be negative")
        state["numerator"] += n
        state["denominator"] += d
        state["complete_rows"] += 1
    result = []
    for key, state in groups.items():
        complete = state["complete_rows"] == state["rows"]
        d = state["denominator"]
        rate = (state["numerator"] / d * scale
                if complete and d > 0 else None)
        result.append({group_key: key, **state, "complete": complete, "rate": rate})
    return result

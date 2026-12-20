"""Small, schema-agnostic guard for already-normalized paired monitor rows.

This helper checks explicit match keys and semantic fields; it cannot determine
whether timestamps, QA status, units, or monitor metadata were interpreted right.
"""
from math import isfinite
from numbers import Real


def paired_differences(left, right, key_fields, value_field, match_fields):
    """Pair list-of-dict observations; return left-minus-right and unmatched keys.

    Keys must uniquely identify one comparable interval per side. ``match_fields``
    must list semantic fields (e.g. pollutant, unit, duration, method) required to
    agree within a pair. Invalid input returns ``{"error": message}``.
    """
    if not key_fields or not match_fields:
        return {"error": "key_fields and match_fields must be non-empty"}
    if len(set(key_fields)) != len(key_fields) or len(set(match_fields)) != len(match_fields):
        return {"error": "field lists must not contain duplicates"}
    def index_rows(rows, side):
        indexed = {}
        for i, row in enumerate(rows):
            required = list(key_fields) + [value_field] + list(match_fields)
            missing = [f for f in required if f not in row or row[f] is None]
            if missing:
                raise ValueError(f"{side} row {i} missing required values: {missing}")
            key = tuple(row[f] for f in key_fields)
            try:
                hash(key)
            except TypeError:
                raise ValueError(f"{side} row {i} has an unhashable key")
            if key in indexed:
                raise ValueError(f"duplicate {side} key: {key}")
            value = row[value_field]
            if isinstance(value, bool) or not isinstance(value, Real) or not isfinite(float(value)):
                raise ValueError(f"{side} row {i} value must be finite numeric")
            indexed[key] = row
        return indexed
    try:
        li = index_rows(left, "left")
        ri = index_rows(right, "right")
        pairs = []
        for row in left:
            key = tuple(row[f] for f in key_fields)
            if key not in ri:
                continue
            other = ri[key]
            differences = [f for f in match_fields if row[f] != other[f]]
            if differences:
                return {"error": f"semantic metadata mismatch for key {key}: {differences}"}
            lv, rv = float(row[value_field]), float(other[value_field])
            pairs.append({"key": {f: row[f] for f in key_fields},
                          "left": lv, "right": rv, "difference": lv - rv})
        unmatched_left = [
            {f: row[f] for f in key_fields} for row in left
            if tuple(row[f] for f in key_fields) not in ri
        ]
        left_keys = set(li)
        unmatched_right = [
            {f: row[f] for f in key_fields} for row in right
            if tuple(row[f] for f in key_fields) not in left_keys
        ]
        return {"pairs": pairs, "unmatched_left": unmatched_left,
                "unmatched_right": unmatched_right}
    except (ValueError, TypeError) as exc:
        return {"error": str(exc)}

"""Small, dependency-free descriptive ranking helper. See SKILL.md for limits."""
from math import isfinite, isnan
from numbers import Real


def rank_records(records, value_key="estimate", id_key="geoid", descending=True, tie_method="min"):
    """Return copied records sorted by value; missing estimates receive rank=None.

    tie_method: "min" (1,1,3), "dense" (1,1,2), or "ordinal" (1,2,3).
    Ordinal ties are ordered by stringified id_key for deterministic results.
    Numeric strings should be parsed before calling. No inference is performed.
    """
    if tie_method not in {"min", "dense", "ordinal"}:
        raise ValueError("tie_method must be 'min', 'dense', or 'ordinal'")
    if not isinstance(records, (list, tuple)):
        raise TypeError("records must be a list or tuple of mappings")
    prepared = []
    seen = set()
    for row in records:
        if not isinstance(row, dict):
            raise TypeError("each record must be a dict")
        if id_key not in row:
            raise KeyError(id_key)
        if value_key not in row:
            raise KeyError(value_key)
        ident = row[id_key]
        if ident is None:
            raise ValueError("geography identifiers must not be missing")
        stable_id = str(ident)
        if stable_id in seen:
            raise ValueError(f"duplicate geography identifier: {stable_id}")
        seen.add(stable_id)
        value = row[value_key]
        if value is None:
            value = None
        else:
            if isinstance(value, bool) or not isinstance(value, Real):
                raise TypeError("estimates must be real numeric values or None/NaN")
            value = float(value)
            if isnan(value):
                value = None
            elif not isfinite(value):
                raise ValueError("infinite estimates are invalid")
        prepared.append((dict(row), stable_id, value))

    valid = [(r, i, v) for r, i, v in prepared if v is not None]
    missing = [(r, i, v) for r, i, v in prepared if v is None]
    valid.sort(key=lambda item: ((-item[2] if descending else item[2]), item[1]))
    missing.sort(key=lambda item: item[1])

    out = []
    previous = object()
    competition_rank = 0
    dense_rank = 0
    for position, (row, ident, value) in enumerate(valid, start=1):
        if position == 1 or value != previous:
            competition_rank = position
            dense_rank += 1
        if tie_method == "min":
            rank = competition_rank
        elif tie_method == "dense":
            rank = dense_rank
        else:
            rank = position
        row["rank"] = rank
        out.append(row)
        previous = value
    for row, ident, value in missing:
        row["rank"] = None
        out.append(row)
    return out

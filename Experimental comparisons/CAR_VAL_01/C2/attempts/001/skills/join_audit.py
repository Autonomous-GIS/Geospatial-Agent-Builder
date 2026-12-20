"""Small pure-Python diagnostic for already-normalized, non-null join IDs."""
from collections import Counter


def audit_join_keys(left_keys, right_keys, relationship="one_to_one"):
    """Report duplicate and unmatched IDs; does not perform a join.

    Inputs must be canonicalized, hashable scalar IDs with nulls removed/reported
    separately. relationship uses pandas merge.validate naming.
    """
    allowed = {"one_to_one", "one_to_many", "many_to_one", "many_to_many"}
    if relationship not in allowed:
        raise ValueError(f"relationship must be one of {sorted(allowed)}")
    left, right = list(left_keys), list(right_keys)
    try:
        lc, rc = Counter(left), Counter(right)
    except TypeError as exc:
        raise TypeError("join IDs must be hashable scalar values") from exc
    left_dupes = sorted((k for k, n in lc.items() if n > 1), key=repr)
    right_dupes = sorted((k for k, n in rc.items() if n > 1), key=repr)
    # A None is treated as a missing ID, never a matchable key.
    left_missing = sum(k is None for k in left)
    right_missing = sum(k is None for k in right)
    left_set = {k for k in left if k is not None}
    right_set = {k for k in right if k is not None}
    # Preserve unique input order and exclude missing IDs.
    left_unmatched = list(dict.fromkeys(k for k in left if k is not None and k not in right_set))
    right_unmatched = list(dict.fromkeys(k for k in right if k is not None and k not in left_set))
    valid = not left_missing and not right_missing
    if relationship in {"one_to_one", "one_to_many"}:
        valid = valid and not left_dupes
    if relationship in {"one_to_one", "many_to_one"}:
        valid = valid and not right_dupes
    return {
        "left_count": len(left), "right_count": len(right),
        "left_missing_count": left_missing, "right_missing_count": right_missing,
        "left_duplicates": left_dupes, "right_duplicates": right_dupes,
        "left_unmatched": left_unmatched, "right_unmatched": right_unmatched,
        "relationship": relationship, "relationship_valid": valid,
    }

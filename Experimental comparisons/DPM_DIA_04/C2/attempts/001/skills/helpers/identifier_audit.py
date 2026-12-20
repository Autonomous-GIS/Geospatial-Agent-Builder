"""Generic identifier diagnostics; no identifier-system semantics are inferred."""
import math
import re


def _is_missing(value):
    """Recognize only None, float NaN, and the empty string."""
    if value is None:
        return True
    if isinstance(value, str):
        return value == ""
    return isinstance(value, float) and math.isnan(value)


def audit_values(values, scope=None, pattern=None, require_unique=False):
    """Audit scalar identifiers without changing them.

    Args:
        values: Iterable of scalar, hashable values.
        scope: Optional iterable aligned to values. Each item is a hashable
            scope value (e.g. parent ID or tuple of parent and vintage).
        pattern: Optional regex string; values must be strings and fully match.
        require_unique: Whether to report duplicate nonmissing IDs in scope.

    Returns JSON-serializable counts and zero-based row indices. Null/missing
    values are excluded from regex and duplicate checks. Does not establish
    that a regex or uniqueness rule is authoritative.
    """
    vals = list(values)
    scopes = [None] * len(vals) if scope is None else list(scope)
    if len(scopes) != len(vals):
        raise ValueError("scope must have the same length as values")
    rx = re.compile(pattern) if pattern is not None else None
    missing, bad_format, duplicate_rows = [], [], []
    seen, duplicate_keys = set(), set()
    for i, (value, group) in enumerate(zip(vals, scopes)):
        if _is_missing(value):
            missing.append(i)
            continue
        if rx is not None and (not isinstance(value, str) or rx.fullmatch(value) is None):
            bad_format.append(i)
        if require_unique:
            key = (group, value)
            if key in seen:
                duplicate_rows.append(i)
                duplicate_keys.add(key)
            else:
                seen.add(key)
    return {
        "rows": len(vals),
        "missing_count": len(missing),
        "missing_indices": missing,
        "format_error_count": len(bad_format),
        "format_error_indices": bad_format,
        "duplicate_row_count": len(duplicate_rows),
        "duplicate_indices": duplicate_rows,
        "duplicate_key_count": len(duplicate_keys),
    }


def unmatched_indices(values, reference_values):
    """Return nonmissing row indices absent from a reference value iterable."""
    ref = set(reference_values)
    return [i for i, value in enumerate(values) if not _is_missing(value) and value not in ref]

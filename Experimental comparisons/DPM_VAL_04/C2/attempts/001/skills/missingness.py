"""Small, non-mutating pandas missingness summary helper.

This does not infer missing-value conventions: sentinel values must be supplied
explicitly by the caller based on metadata/provenance.
"""
from collections.abc import Mapping
import pandas as pd

def summarize_missing(frame, columns=None, sentinels=None):
    """Return per-column counts/rates using pandas NA plus explicit sentinels.

    Parameters
    ----------
    frame : pandas.DataFrame
    columns : iterable of column labels, optional (default all columns)
    sentinels : mapping from column label to iterable or scalar of values known
        to mean missing. Empty string/zero are not special unless explicitly
        listed. Missing scalars (None/NaN/pd.NA) need not be listed.

    Rate is None for a zero-row frame. The input is never modified.
    """
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("frame must be a pandas DataFrame")
    cols = list(frame.columns) if columns is None else list(columns)
    if len(set(cols)) != len(cols):
        raise ValueError("columns must not contain duplicates")
    unknown = [c for c in cols if c not in frame.columns]
    if unknown:
        raise KeyError(f"unknown columns: {unknown!r}")
    sentinels = {} if sentinels is None else sentinels
    if not isinstance(sentinels, Mapping):
        raise TypeError("sentinels must map column labels to values")
    extra = [c for c in sentinels if c not in frame.columns]
    if extra:
        raise KeyError(f"sentinels supplied for unknown columns: {extra!r}")

    out = []
    n = len(frame)
    for col in cols:
        values = sentinels.get(col, ())
        if isinstance(values, (str, bytes)) or not hasattr(values, "__iter__"):
            values = [values]
        values = list(values)
        # Nulls are already handled by isna; require explicit non-null sentinels.
        for value in values:
            if not pd.api.types.is_scalar(value):
                raise ValueError("sentinels must be scalar values")
            if bool(pd.isna(value)):
                raise ValueError("sentinels must be non-null scalar values")
        mask = frame[col].isna()
        if values:
            mask = mask | frame[col].isin(values)
        missing = int(mask.sum())
        out.append({
            "column": col,
            "eligible": n,
            "missing": missing,
            "observed": n - missing,
            "missing_rate": (missing / n) if n else None,
        })
    return out


def summarize_records(records, columns=None, sentinels=None):
    """JSON-friendly wrapper for a list of mapping records (test/demo use)."""
    if records:
        frame = pd.DataFrame.from_records(records)
    else:
        schema = list(columns) if columns is not None else list((sentinels or {}).keys())
        frame = pd.DataFrame(columns=schema)
    return summarize_missing(frame, columns, sentinels)

"""Counting helper for an already-read categorical NumPy raster array."""
from __future__ import annotations

import numpy as np


def summarize_classes(values, valid_mask=None, categories=None):
    """Return valid-cell counts and proportions, without assigning GIS semantics.

    `values` may be a NumPy array or masked array. `valid_mask`, if supplied,
    has True=include polarity and must have exactly the same shape. Masked cells
    and non-finite numeric values are excluded. If `categories` is supplied it
    is the expected domain: absent values are returned as zero and unexpected
    observed values raise ValueError rather than disappearing silently.
    """
    arr = np.ma.asarray(values)
    data = np.asarray(arr.data)
    if data.dtype.kind not in "iuf":
        raise TypeError("values must contain real numeric categorical codes")
    valid = ~np.ma.getmaskarray(arr)
    if valid_mask is not None:
        extra = np.asarray(valid_mask, dtype=bool)
        if extra.shape != data.shape:
            raise ValueError("valid_mask must have exactly the same shape as values")
        valid &= extra
    if data.dtype.kind == "f":
        valid &= np.isfinite(data)

    observed_values, observed_counts = np.unique(data[valid], return_counts=True)
    count_map = {v.item() if hasattr(v, "item") else v: int(n)
                 for v, n in zip(observed_values, observed_counts)}
    if categories is None:
        class_values = [v.item() if hasattr(v, "item") else v
                        for v in observed_values]
    else:
        class_values = [v.item() if hasattr(v, "item") else v for v in categories]
        if len(set(class_values)) != len(class_values):
            raise ValueError("categories must not contain duplicates")
        unexpected = set(count_map) - set(class_values)
        if unexpected:
            raise ValueError("observed codes outside categories: " + repr(sorted(unexpected)))

    total = int(sum(count_map.values()))
    rows = []
    for code in class_values:
        count = count_map.get(code, 0)
        rows.append({"class": code, "count": count,
                     "proportion": (count / total if total else None)})
    return {"valid_cells": total, "classes": rows}

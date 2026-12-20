"""Small, dependency-free population allocation helpers.

Weights must already represent the intended allocation fractions and sum to 1
within each source zone; this helper does not decide spatial coverage or create
geometry intersections.
"""
from collections import defaultdict
import math


def allocate_counts(counts, intersections, tolerance=1e-9):
    """Allocate source counts by precomputed weights.

    Args:
        counts: mapping source_id -> finite, nonnegative numeric count.
        intersections: iterable of (source_id, target_id, weight); multiple
            fragments for a source-target pair are allowed and summed.
        tolerance: absolute tolerance for source-zone weight sums.

    Returns:
        dict target_id -> float allocated count.

    Raises ValueError for missing/extra source IDs, invalid counts/weights,
    empty targets, or weights that do not sum to one.
    """
    if not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError("tolerance must be finite and nonnegative")
    parsed_counts = {}
    for sid, value in counts.items():
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"invalid count for source {sid!r}")
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"count for source {sid!r} must be finite and nonnegative")
        parsed_counts[sid] = value
    if not parsed_counts:
        raise ValueError("counts must contain at least one source")

    weight_sums = defaultdict(float)
    allocated = defaultdict(float)
    seen = set()
    for sid, tid, raw_weight in intersections:
        if sid not in parsed_counts:
            raise ValueError(f"unknown source ID {sid!r}")
        if tid is None:
            raise ValueError("target ID cannot be missing")
        try:
            weight = float(raw_weight)
        except (TypeError, ValueError):
            raise ValueError(f"invalid weight for source {sid!r}")
        if not math.isfinite(weight) or weight < 0:
            raise ValueError(f"weight for source {sid!r} must be finite and nonnegative")
        weight_sums[sid] += weight
        allocated[tid] += parsed_counts[sid] * weight
        seen.add(sid)
    missing = set(parsed_counts) - seen
    if missing:
        raise ValueError(f"sources without intersections: {sorted(map(str, missing))}")
    bad = {sid: total for sid, total in weight_sums.items()
           if abs(total - 1.0) > tolerance}
    if bad:
        raise ValueError(f"weights must sum to 1 per source: {bad}")
    return dict(allocated)

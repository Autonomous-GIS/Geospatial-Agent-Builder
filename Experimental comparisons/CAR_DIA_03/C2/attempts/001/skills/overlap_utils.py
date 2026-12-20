"""Small, dependency-free utilities for point-overlap audits."""
from collections import Counter
import math


def summarize_exact_coordinate_overlaps(coordinates):
    """Count finite exact (x, y) coordinate pairs without changing input.

    ``None`` entries and pairs containing NaN/inf are counted as invalid and
    omitted. Malformed pairs or nonnumeric non-null values raise ValueError.
    This summarizes exact equality only; it does not snap/round nearby points.
    """
    counts = Counter()
    invalid = 0
    for item in coordinates:
        if item is None:
            invalid += 1
            continue
        try:
            if len(item) != 2:
                raise ValueError("each coordinate must contain exactly x and y")
            x_raw, y_raw = item
            if isinstance(x_raw, bool) or isinstance(y_raw, bool):
                raise ValueError("boolean values are not coordinates")
            x, y = float(x_raw), float(y_raw)
        except (TypeError, OverflowError) as exc:
            raise ValueError("coordinates must be numeric x/y pairs or None") from exc
        if not (math.isfinite(x) and math.isfinite(y)):
            invalid += 1
            continue
        counts[(x, y)] += 1

    groups = [
        {"x": x, "y": y, "n": n}
        for (x, y), n in sorted(counts.items())
    ]
    valid = sum(counts.values())
    return {
        "valid_records": valid,
        "invalid_records": invalid,
        "unique_locations": len(counts),
        "locations_with_overlap": sum(n > 1 for n in counts.values()),
        "records_at_overlapped_locations": sum(n for n in counts.values() if n > 1),
        "groups": groups,
    }

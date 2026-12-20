"""Small Shapely-only helper for auditing records already supplied as WKT."""
from collections import Counter
import shapely


def audit_wkt_records(records):
    """Classify (feature_id, WKT-or-None) pairs without changing source data.

    Returns stable input-order feature records and counts for valid, invalid,
    empty, missing and parse_error. This is not a full GIS data validator.
    """
    features = []
    counts = Counter()
    for feature_id, wkt in records:
        if wkt is None:
            geom = None
            state = "missing"
            reason = None
        else:
            try:
                geom = shapely.from_wkt(wkt)
            except Exception:
                geom = None
                state = "parse_error"
                reason = "WKT parse failed"
            else:
                if geom is None:
                    state = "missing"
                    reason = None
                elif geom.is_empty:
                    state = "empty"
                    reason = shapely.is_valid_reason(geom)
                elif not geom.is_valid:
                    state = "invalid"
                    reason = shapely.is_valid_reason(geom)
                else:
                    state = "valid"
                    reason = shapely.is_valid_reason(geom)
        counts[state] += 1
        features.append({"feature_id": feature_id, "status": state, "reason": reason})
    return {"counts": {key: counts.get(key, 0) for key in
                        ("valid", "invalid", "empty", "missing", "parse_error")},
            "features": features}

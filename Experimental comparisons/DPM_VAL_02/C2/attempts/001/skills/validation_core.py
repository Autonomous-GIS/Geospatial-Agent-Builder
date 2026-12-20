"""Small non-spatial validation primitive; not a GIS or schema engine."""
from __future__ import annotations
import math
from collections.abc import Mapping, Sequence


def _missing(value):
    # Intentionally dependency-free; callers using pandas.NA/NaT should use
    # pandas.isna and pass/normalize missingness according to their contract.
    return value is None or (isinstance(value, float) and math.isnan(value))


def validate_field(records: Sequence[Mapping], field: str, *, allowed=None,
                   required: bool = False, feature_id: str | None = None):
    """Return JSON-friendly findings for required/domain checks, without mutation.

    ``allowed`` is an exact membership rule (not normalization). Missing field
    yields one not_evaluated result. Duplicate/missing feature IDs are not
    checked by this helper; it is deliberately limited to one field.
    """
    if not records:
        return []
    if any(field not in row for row in records):
        return [{"rule_id": f"{field}:field_present", "status": "not_evaluated",
                 "feature_id": None, "field": field,
                 "observed": None, "expected": "field present",
                 "reason": "field missing from one or more records"}]
    findings = []
    allowed_set = None if allowed is None else set(allowed)
    for i, row in enumerate(records):
        value = row[field]
        fid = row.get(feature_id) if feature_id else i
        if _missing(value):
            if required:
                findings.append({"rule_id": f"{field}:required", "status": "fail",
                                 "feature_id": fid, "field": field,
                                 "observed": None, "expected": "non-missing"})
            continue
        if allowed_set is not None and value not in allowed_set:
            findings.append({"rule_id": f"{field}:domain", "status": "fail",
                             "feature_id": fid, "field": field,
                             "observed": value, "expected": sorted(allowed_set, key=repr)})
    return findings

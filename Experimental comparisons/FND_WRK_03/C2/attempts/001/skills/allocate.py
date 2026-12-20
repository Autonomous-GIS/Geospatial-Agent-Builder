"""Transparent area/ancillary-weight allocation audit helper.

This is not a geometry engine: callers supply already measured source and
intersection quantities in compatible units, and choose the allocation model.
"""
from math import isfinite


def allocate_by_overlap(source_totals, source_measures, overlaps):
    """Allocate extensive totals by supplied overlap measure, preserving residuals.

    Args:
        source_totals: mapping source_id -> extensive value (may be signed).
        source_measures: mapping source_id -> full source area/ancillary measure.
        overlaps: iterable of mappings with source_id, target_id, measure.
            `measure` is the source-target intersection area or ancillary amount.

    Returns plain dictionaries: target totals and per-source coverage/accounting.
    Does not renormalize partial coverage. Coverage > 1 is retained as a diagnostic
    and may signal overlapping targets or inconsistent geometry/measure inputs.
    """
    totals = dict(source_totals)
    measures = dict(source_measures)
    if set(totals) - set(measures):
        raise ValueError(f"missing source measures: {sorted(set(totals) - set(measures), key=repr)!r}")
    for sid, total in totals.items():
        if not isinstance(total, (int, float)) or not isfinite(total):
            raise ValueError(f"non-finite or non-numeric total for {sid!r}")
    for sid, denom in measures.items():
        if not isinstance(denom, (int, float)) or not isfinite(denom) or denom < 0:
            raise ValueError(f"invalid source measure for {sid!r}")

    overlap_by_source = {sid: {} for sid in totals}
    for row in overlaps:
        sid, tid, measure = row["source_id"], row["target_id"], row["measure"]
        if sid not in totals or sid not in measures:
            raise ValueError(f"unknown source id {sid!r}")
        if not isinstance(measure, (int, float)) or not isfinite(measure) or measure < 0:
            raise ValueError(f"invalid overlap measure for {sid!r}->{tid!r}")
        overlap_by_source[sid][tid] = overlap_by_source[sid].get(tid, 0.0) + measure

    target_totals = {}
    source_audit = {}
    for sid, total in totals.items():
        denom = measures[sid]
        by_target = overlap_by_source[sid]
        if by_target and denom <= 0:
            raise ValueError(f"positive overlap has non-positive source measure for {sid!r}")
        overlap_sum = sum(by_target.values())
        coverage = overlap_sum / denom if denom > 0 else 0.0
        allocated = 0.0
        for tid, measure in by_target.items():
            value = total * measure / denom
            target_totals[tid] = target_totals.get(tid, 0.0) + value
            allocated += value
        source_audit[sid] = {
            "coverage": coverage,
            "allocated": allocated,
            "residual": total - allocated,
        }
    return {"target_totals": target_totals, "source_audit": source_audit}

"""Auditable tabular join helper used before attaching results to geometry.

Input format: column-oriented dictionaries (column -> list of values). Keys
must be canonical documented text; this helper does not pad or infer IDs.
"""

def checked_attribute_join(spatial, attributes, key, require_complete=False):
    """Left join column-oriented table dictionaries; return JSON-safe result/report.

    This is intentionally a tabular helper; for a GeoDataFrame use its
    attribute merge directly (as shown in SKILL.md), retaining geometry.
    """
    import pandas as pd

    if not isinstance(spatial, dict) or not isinstance(attributes, dict):
        raise TypeError("inputs must be column-oriented dictionaries")
    left, right = pd.DataFrame(spatial), pd.DataFrame(attributes)
    for frame, label in ((left, "spatial"), (right, "attributes")):
        if key not in frame.columns:
            raise KeyError(f"{label} frame lacks key column {key!r}")
        values = frame[key]
        if values.isna().any():
            raise ValueError(f"{label} frame has null keys")
        if not values.map(lambda value: isinstance(value, str)).all():
            raise TypeError(f"{label} keys must be canonical strings; normalize from source documentation")
        if values.str.strip().eq("").any():
            raise ValueError(f"{label} frame has blank keys")
        if values.duplicated().any():
            duplicate_values = values[values.duplicated(keep=False)].unique().tolist()
            raise ValueError(f"{label} frame has duplicate keys: {duplicate_values[:10]}")

    if "_join_status" in left.columns or "_join_status" in right.columns:
        raise ValueError("reserved audit column '_join_status' already exists")
    result = left.merge(right, on=key, how="left", validate="one_to_one", indicator="_join_status")
    target_unmatched = result.loc[result["_join_status"] == "left_only", key].tolist()
    spatial_keys = set(left[key].tolist())
    attribute_unmatched = [value for value in right[key].tolist() if value not in spatial_keys]
    report = {
        "spatial_rows": int(len(left)), "attribute_rows": int(len(right)),
        "output_rows": int(len(result)), "target_unmatched_ids": target_unmatched,
        "attribute_unmatched_ids": attribute_unmatched,
    }
    if len(result) != len(left):
        raise AssertionError("left join changed target row count")
    if require_complete and (target_unmatched or attribute_unmatched):
        raise ValueError(f"incomplete geography coverage: {report}")
    safe = result.astype(object).where(pd.notna(result), None)
    records = safe.to_dict(orient="records")
    return {"rows": records, "report": report}

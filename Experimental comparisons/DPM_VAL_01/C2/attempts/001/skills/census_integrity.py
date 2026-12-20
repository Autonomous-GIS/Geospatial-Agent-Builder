"""Small dependency-free census key-join diagnostics. Does not modify inputs."""
from collections import Counter


def audit_key_join(attribute_keys, geometry_keys):
    """Summarize key integrity before an attribute join.

    Keys must already be strings (or None); no padding, coercion, or trimming is
    performed because key normalization requires source-specific evidence.
    Empty strings count as missing. Unmatched keys are distinct values.
    """
    def validate(keys, label):
        result = list(keys)
        bad = [v for v in result if v is not None and not isinstance(v, str)]
        if bad:
            raise TypeError(f"{label} keys must be strings or None; got {type(bad[0]).__name__}")
        return result

    attrs = validate(attribute_keys, "attribute")
    geoms = validate(geometry_keys, "geometry")

    def summarize(keys):
        missing = [k for k in keys if k is None or k == ""]
        present = [k for k in keys if k is not None and k != ""]
        counts = Counter(present)
        return missing, counts

    attr_missing, ac = summarize(attrs)
    geom_missing, gc = summarize(geoms)
    aset, gset = set(ac), set(gc)
    return {
        "attribute_rows": len(attrs),
        "geometry_rows": len(geoms),
        "attribute_missing_keys": len(attr_missing),
        "geometry_missing_keys": len(geom_missing),
        "attribute_duplicate_key_values": sorted(k for k, n in ac.items() if n > 1),
        "geometry_duplicate_key_values": sorted(k for k, n in gc.items() if n > 1),
        "attribute_keys_without_geometry": sorted(aset - gset),
        "geometry_keys_without_attribute": sorted(gset - aset),
        "matched_distinct_keys": len(aset & gset),
    }

import pandas as pd

def validate_attributes(frame, schema):
    """schema: {field: {required: bool, nullable: bool,
                         allowed: iterable|None, minimum: number|None,
                         maximum: number|None, unique: bool}}
    Checks value-level rules without mutating frame. Numeric fields are
    temporarily parsed; callers still need to validate stored dtype separately.
    Returns list of row-level finding dicts. Row positions are fallback locators.
    """
    findings = []
    n = len(frame)

    def emit(rule, field, pos, value, message):
        findings.append({"rule_id": rule, "field": field,
                         "row_position": pos,
                         "index_label": frame.index[pos],
                         "value": value, "message": message})

    for field, spec in schema.items():
        if field not in frame.columns:
            if spec.get("required", True):
                findings.append({"rule_id": "FIELD_MISSING", "field": field,
                                 "row_position": None, "index_label": None,
                                 "value": None, "message": "required field absent"})
            continue
        raw = frame[field]
        missing = raw.isna()
        if not spec.get("nullable", True):
            for pos in range(n):
                if bool(missing.iloc[pos]):
                    emit("NOT_NULL", field, pos, None, "null not allowed")

        allowed = spec.get("allowed")
        if allowed is not None:
            bad = raw.notna() & ~raw.isin(allowed)
            for pos in range(n):
                if bool(bad.iloc[pos]):
                    emit("DOMAIN", field, pos, raw.iloc[pos], "value not in allowed set")

        if "minimum" in spec or "maximum" in spec:
            parsed = pd.to_numeric(raw, errors="coerce")
            parse_bad = raw.notna() & parsed.isna()
            for pos in range(n):
                if bool(parse_bad.iloc[pos]):
                    emit("NOT_NUMERIC", field, pos, raw.iloc[pos], "cannot parse as numeric")
            numeric = parsed.notna()
            if "minimum" in spec:
                bad = numeric & (parsed < spec["minimum"])
                for pos in range(n):
                    if bool(bad.iloc[pos]):
                        emit("BELOW_MIN", field, pos, raw.iloc[pos],
                             f"below {spec['minimum']}")
            if "maximum" in spec:
                bad = numeric & (parsed > spec["maximum"])
                for pos in range(n):
                    if bool(bad.iloc[pos]):
                        emit("ABOVE_MAX", field, pos, raw.iloc[pos],
                             f"above {spec['maximum']}")

        if spec.get("unique", False):
            # Nulls are handled by nullability separately; do not flag null groups.
            dup = raw.notna() & raw.duplicated(keep=False)
            for pos in range(n):
                if bool(dup.iloc[pos]):
                    emit("NOT_UNIQUE", field, pos, raw.iloc[pos], "duplicate non-null value")
    return findings


def validate_records(records, schema):
    """JSON-friendly convenience wrapper for tests and small tables."""
    import pandas as pd
    frame = pd.DataFrame.from_records(records)
    findings = validate_attributes(frame, schema)
    result = []
    for finding in findings:
        row = dict(finding)
        for key, value in row.items():
            if hasattr(value, "item"):
                row[key] = value.item()
            elif value is pd.NA:
                row[key] = None
        result.append(row)
    return result

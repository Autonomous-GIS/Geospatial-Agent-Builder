"""Small, dependency-free preflight check for y/weights ID alignment.

This validates only identity/order/value shape, not GIS geometry or weights validity.
"""
import math

def validate_alignment(ids, weights_ids, values):
    errors = []
    ids = list(ids)
    weights_ids = list(weights_ids)
    values = list(values)
    if len(ids) != len(set(ids)):
        errors.append("duplicate_data_ids")
    if len(weights_ids) != len(set(weights_ids)):
        errors.append("duplicate_weights_ids")
    if len(ids) != len(weights_ids) or set(ids) != set(weights_ids):
        errors.append("id_membership_mismatch")
    elif ids != weights_ids:
        errors.append("id_order_mismatch")
    if len(values) != len(weights_ids):
        errors.append("value_length_mismatch")
    for i, value in enumerate(values):
        try:
            finite = math.isfinite(float(value))
        except (TypeError, ValueError, OverflowError):
            finite = False
        if not finite:
            errors.append(f"nonfinite_value_at_{i}")
    return {"valid": not errors, "errors": errors}

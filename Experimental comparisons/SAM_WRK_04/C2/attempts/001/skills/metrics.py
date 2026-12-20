"""Small, dependency-free land-use entropy helper."""
import math

def normalized_entropy(shares, *, atol=1e-9):
    """Return normalized Shannon entropy for a complete class-share vector.

    Shares must be finite, nonnegative, and sum to one (within atol). Include
    zero-share classes in the vector so the declared class count is explicit.
    Returns None when only one class is defined, because normalization by
    log(k) is undefined there.
    """
    values = [float(x) for x in shares]
    if not values:
        raise ValueError("at least one class share is required")
    if any(not math.isfinite(x) or x < 0 for x in values):
        raise ValueError("shares must be finite and nonnegative")
    if not math.isclose(sum(values), 1.0, rel_tol=0.0, abs_tol=atol):
        raise ValueError("shares must sum to one")
    k = len(values)
    if k == 1:
        return None
    h = -sum(p * math.log(p) for p in values if p > 0) / math.log(k)
    # Bound tiny floating-point roundoff without concealing real errors.
    return min(1.0, max(0.0, h))

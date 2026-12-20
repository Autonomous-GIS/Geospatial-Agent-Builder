"""Small, dependency-free paired comparison helper; not a regulatory metric engine."""
from math import sqrt, isfinite


def paired_metrics(reference, estimate):
    """Return paired n, bias (estimate-reference), MAE, RMSE, Pearson r.

    Pairing is positional: callers must align matching records first. None values
    are pairwise omitted. Inputs must have equal length; non-finite numeric
    values are omitted as missing. Correlation is None for fewer than two pairs
    or a constant vector. No unit conversion, weighting, QA filtering, or
    temporal-dependence correction is performed.
    """
    if len(reference) != len(estimate):
        raise ValueError("reference and estimate must have equal length")
    pairs = []
    for r, e in zip(reference, estimate):
        if r is None or e is None:
            continue
        try:
            r, e = float(r), float(e)
        except (TypeError, ValueError) as exc:
            raise ValueError("values must be numeric or None") from exc
        if not isfinite(r) or not isfinite(e):
            continue
        pairs.append((r, e))
    n = len(pairs)
    if n == 0:
        return {"n": 0, "bias": None, "mae": None, "rmse": None, "pearson_r": None}
    errors = [e - r for r, e in pairs]
    bias = sum(errors) / n
    mae = sum(abs(x) for x in errors) / n
    rmse = sqrt(sum(x*x for x in errors) / n)
    corr = None
    if n >= 2:
        rs = [r for r, _ in pairs]
        es = [e for _, e in pairs]
        mr, me = sum(rs)/n, sum(es)/n
        cov = sum((r-mr)*(e-me) for r, e in pairs)
        vr = sum((r-mr)**2 for r in rs)
        ve = sum((e-me)**2 for e in es)
        if vr > 0 and ve > 0:
            corr = cov / sqrt(vr*ve)
    return {"n": n, "bias": bias, "mae": mae, "rmse": rmse, "pearson_r": corr}

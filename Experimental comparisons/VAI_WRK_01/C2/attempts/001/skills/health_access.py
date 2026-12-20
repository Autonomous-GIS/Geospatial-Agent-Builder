"""Small, transparent standard threshold 2SFCA helper.

Costs are origin-to-provider impedance values in one consistent unit; None denotes
unreachable. This baseline uses a sharp cutoff and population-weighted demand.
"""
import math


def threshold_2sfca(costs, demand, supply, cutoff):
    """Return facility supply/demand ratios and origin access scores.

    Args:
        costs: rectangular origin x facility nested sequence; finite nonnegative
            numbers or None for unreachable OD pairs.
        demand: nonnegative demand per origin (e.g. population counts).
        supply: nonnegative supply per facility (explicitly defined capacity or
            a clearly disclosed proxy).
        cutoff: finite, nonnegative maximum impedance; equality is included.

    Empty-demand catchments receive a provider ratio of zero. This function does
    not impute missing values, model distance decay, or validate GIS inputs.
    """
    try:
        cutoff=float(cutoff)
        demand=[float(v) for v in demand]
        supply=[float(v) for v in supply]
        rows=[list(row) for row in costs]
    except (TypeError, ValueError) as exc:
        raise ValueError("inputs must be numeric sequences and cutoff") from exc
    if not math.isfinite(cutoff) or cutoff < 0:
        raise ValueError("cutoff must be finite and nonnegative")
    if any(not math.isfinite(x) or x < 0 for x in demand+supply):
        raise ValueError("demand and supply must be finite and nonnegative")
    if len(rows) != len(demand):
        raise ValueError("cost row count must equal demand length")
    if any(len(row) != len(supply) for row in rows):
        raise ValueError("each cost row must have one value per facility")
    clean=[]
    for row in rows:
        crow=[]
        for value in row:
            if value is None:
                crow.append(None)
                continue
            try:
                value=float(value)
            except (TypeError, ValueError) as exc:
                raise ValueError("costs must be finite nonnegative numbers or None") from exc
            if not math.isfinite(value) or value < 0:
                raise ValueError("costs must be finite nonnegative numbers or None")
            crow.append(value)
        clean.append(crow)
    ratios=[]
    for j, amount in enumerate(supply):
        denominator=sum(demand[i] for i,row in enumerate(clean)
                        if row[j] is not None and row[j] <= cutoff)
        ratios.append(amount/denominator if denominator > 0 else 0.0)
    scores=[]
    for row in clean:
        scores.append(sum(ratios[j] for j,cost in enumerate(row)
                          if cost is not None and cost <= cutoff))
    return {"facility_ratios": ratios, "access_scores": scores}


def safe_threshold_2sfca(costs, demand, supply, cutoff):
    """Testing/demo wrapper that returns validation error names as JSON."""
    try:
        return threshold_2sfca(costs, demand, supply, cutoff)
    except ValueError as exc:
        return {"error": "ValueError"}

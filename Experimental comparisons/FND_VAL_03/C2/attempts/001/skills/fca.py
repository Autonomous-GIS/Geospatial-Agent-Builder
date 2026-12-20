"""Small dense-matrix 2SFCA reference helper (not a routing engine).

Costs are origin-by-facility in common units; None means unreachable.
"""
import math

def two_sfca(costs, supplies, populations, cutoff, decay=None):
    """Return (facility supply/demand ratios, origin access scores).

    Uses a common cutoff and optional decay(cost)->[0,1] within cutoff.
    A zero-demand facility catchment gets ratio 0 by declared convention.
    """
    if not math.isfinite(cutoff) or cutoff < 0:
        raise ValueError("cutoff must be finite and nonnegative")
    if len(costs) != len(populations):
        raise ValueError("one population value required per origin")
    n_fac = len(supplies)
    if any(len(row) != n_fac for row in costs):
        raise ValueError("cost matrix columns must match facilities")
    for x in supplies + populations:
        if not math.isfinite(x) or x < 0:
            raise ValueError("supply and population must be finite and nonnegative")
    weights = []
    for row in costs:
        wr = []
        for cost in row:
            if cost is None:
                wr.append(0.0)
                continue
            if not math.isfinite(cost) or cost < 0:
                raise ValueError("costs must be finite, nonnegative, or None")
            if cost > cutoff:
                wr.append(0.0)
            else:
                w = 1.0 if decay is None else decay(cost)
                if not math.isfinite(w) or w < 0 or w > 1:
                    raise ValueError("decay weights must be finite and in [0, 1]")
                wr.append(w)
        weights.append(wr)
    ratios = []
    for j, supply in enumerate(supplies):
        demand = sum(populations[i] * weights[i][j] for i in range(len(populations)))
        ratios.append(supply / demand if demand > 0 else 0.0)
    access = [sum(weights[i][j] * ratios[j] for j in range(n_fac))
              for i in range(len(populations))]
    return ratios, access

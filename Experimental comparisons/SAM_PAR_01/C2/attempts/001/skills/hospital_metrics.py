"""Small, dependency-free indicator helper; distances must share one unit/method."""
import math


def population_coverage(distances, populations, threshold, *, missing_policy):
    """Summarize population within a threshold.

    Missing distances are explicit. `uncovered` retains them in the denominator;
    `exclude` excludes them and reports their weight separately. Neither policy
    diagnoses why a value is missing: callers must document that interpretation.
    """
    if len(distances) != len(populations):
        raise ValueError("distances and populations must have equal length")
    if missing_policy not in {"uncovered", "exclude"}:
        raise ValueError("missing_policy must be 'uncovered' or 'exclude'")
    try:
        threshold = float(threshold)
    except (TypeError, ValueError):
        raise ValueError("threshold must be finite and nonnegative")
    if not math.isfinite(threshold) or threshold < 0:
        raise ValueError("threshold must be finite and nonnegative")

    total_population = 0.0
    matched_population = 0.0
    covered_population = 0.0
    unmatched_population = 0.0
    for distance, population in zip(distances, populations):
        try:
            weight = float(population)
        except (TypeError, ValueError):
            raise ValueError("population weights must be finite and nonnegative")
        if not math.isfinite(weight) or weight < 0:
            raise ValueError("population weights must be finite and nonnegative")
        total_population += weight
        missing = distance is None
        if not missing:
            try:
                distance = float(distance)
            except (TypeError, ValueError):
                raise ValueError("distances must be nonnegative finite numbers or None")
            if not math.isfinite(distance) or distance < 0:
                raise ValueError("distances must be nonnegative finite numbers or None")
        if missing:
            unmatched_population += weight
        else:
            matched_population += weight
            if distance <= threshold:
                covered_population += weight

    denominator = total_population if missing_policy == "uncovered" else matched_population
    coverage = covered_population / denominator if denominator > 0 else None
    return {
        "coverage": coverage,
        "covered_population": covered_population,
        "denominator_population": denominator,
        "total_population": total_population,
        "matched_population": matched_population,
        "unmatched_population": unmatched_population,
        "missing_policy": missing_policy,
        "threshold": threshold,
    }

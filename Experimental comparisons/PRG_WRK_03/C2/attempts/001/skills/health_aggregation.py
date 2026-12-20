"""Minimal event-count/rate aggregation helper; not a spatial join or disclosure tool."""
import pandas as pd
import numpy as np


def aggregate_event_counts(events, population, geo_id="geo_id", event_id="event_id",
                           denominator="population", rate_scale=100_000):
    """Count unique assigned events by geography and compute crude rates.

    Preconditions: events contain one eligible, already-deduplicated event per row,
    with a unique event_id and a single assigned geo_id. population contains the
    complete target geography universe and a denominator for the same period,
    population at risk, and any required strata. Missing denominator yields NaN
    rate; zero events in an included zone yields a zero count.
    """
    if isinstance(rate_scale, bool) or not isinstance(rate_scale, (int, float)) or not np.isfinite(rate_scale) or rate_scale <= 0:
        raise ValueError("rate_scale must be finite and positive")
    for df, required, label in [
        (events, [geo_id, event_id], "events"),
        (population, [geo_id, denominator], "population"),
    ]:
        missing = [c for c in required if c not in df.columns]
        if missing:
            raise KeyError(f"{label} missing columns: {missing}")
    if population[geo_id].isna().any() or population[geo_id].duplicated().any():
        raise ValueError("population geography IDs must be non-null and unique")
    if events[event_id].isna().any() or events[event_id].duplicated().any():
        raise ValueError("event IDs must be non-null and unique; deduplicate upstream")
    if events[geo_id].isna().any():
        raise ValueError("unassigned events must be audited before aggregation")
    denom = pd.to_numeric(population[denominator], errors="raise")
    if (denom.dropna() < 0).any() or not np.isfinite(denom.dropna()).all():
        raise ValueError("denominators must be finite and nonnegative")
    unknown = ~events[geo_id].isin(population[geo_id])
    if unknown.any():
        raise ValueError("events reference geography IDs outside target universe")
    counts = events.groupby(geo_id, dropna=False)[event_id].nunique().rename("event_count")
    out = population[[geo_id, denominator]].copy()
    out[denominator] = denom.to_numpy()
    out = out.join(counts, on=geo_id)
    out["event_count"] = out["event_count"].fillna(0).astype("int64")
    out["rate"] = (out["event_count"] / denom * rate_scale).where(denom > 0)
    return out


def aggregate_event_count_records(events, population, rate_scale=100_000):
    """JSON-friendly wrapper for fixtures; returns records with missing rates as None."""
    out = aggregate_event_counts(
        pd.DataFrame(events, columns=["geo_id", "event_id"]),
        pd.DataFrame(population, columns=["geo_id", "population"]),
        rate_scale=rate_scale
    )
    out = out.astype(object).where(pd.notna(out), None)
    return out.to_dict(orient="records")

from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
old='''def nearest_distances(origins, facilities):
    """Minimum planar distance per origin; returns NaN if no usable facility."""
    facilities = [p for p in facilities if p is not None and not p.is_empty]
    out = []
    for origin in origins:
        if origin is None or origin.is_empty or not facilities:
            out.append(np.nan)
        else:
            ds = [origin.distance(f) for f in facilities]
            out.append(float(min(ds)) if ds else np.nan)
    return np.asarray(out, dtype=float)
'''
new='''def nearest_facility_matches(origins, facilities):
    """Return (source-index, planar distance) per origin; index -1/distance NaN if none."""
    facilities = list(facilities)
    usable = [(i, p) for i, p in enumerate(facilities) if p is not None and not p.is_empty]
    indices, distances = [], []
    for origin in origins:
        if origin is None or origin.is_empty or not usable:
            indices.append(-1); distances.append(np.nan)
        else:
            ds = [(i, float(origin.distance(p))) for i, p in usable]
            i, d = min(ds, key=lambda item: (item[1], item[0]))
            indices.append(i); distances.append(d)
    return np.asarray(indices, dtype=int), np.asarray(distances, dtype=float)


def nearest_distances(origins, facilities):
    """Minimum planar distance per origin; returns NaN if no usable facility."""
    return nearest_facility_matches(origins, facilities)[1]
'''
assert old in s;s=s.replace(old,new)
old2='''    distances = []
    nearest_indices = []
    facility_geoms = list(facilities.geometry)
    for origin in origins:
        ds = np.asarray([origin.distance(p) for p in facility_geoms], dtype=float)
        idx = int(np.argmin(ds))
        distances.append(float(ds[idx]))
        nearest_indices.append(idx)
'''
new2='''    facility_geoms = list(facilities.geometry)
    nearest_indices, distances = nearest_facility_matches(origins, facility_geoms)
    if (nearest_indices < 0).any():
        raise ValueError("Nearest facility unavailable for one or more tract origins")
'''
assert old2 in s;s=s.replace(old2,new2).replace('np.asarray(distances) / 1000.0','distances / 1000.0')
p.write_text(s)

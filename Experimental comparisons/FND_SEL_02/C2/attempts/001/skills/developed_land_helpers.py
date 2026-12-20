"""Small dependency-free helpers for auditing raster area and change calculations."""
from math import isclose


def affine_cell_area(transform, unit_to_m=1.0):
    """Return affine pixel area in m²; transform=(a,b,c,d,e,f).

    unit_to_m converts coordinate linear units to metres (e.g. feet -> 0.3048).
    Geographic degree coordinates are invalid inputs; use geodesic/equal-area method.
    """
    if len(transform) != 6:
        raise ValueError("affine transform must have six coefficients")
    a, b, _c, d, e, _f = map(float, transform)
    factor = float(unit_to_m)
    if factor <= 0:
        raise ValueError("unit_to_m must be positive")
    return abs(a * e - b * d) * factor * factor


def class_area(values, target, valid, transform, unit_to_m=1.0):
    """Sum valid target-class cell area in m² from same-shaped nested rows."""
    if len(values) != len(valid) or any(len(x) != len(y) for x, y in zip(values, valid)):
        raise ValueError("values and valid mask must have same shape")
    n = sum(1 for row, mask in zip(values, valid) for v, ok in zip(row, mask) if ok and v == target)
    return n * affine_cell_area(transform, unit_to_m)


def same_grid(grid_a, grid_b, tol=0.0):
    """Compare (crs, width, height, affine_transform); CRS exact, numeric transform within tol."""
    if len(grid_a) != 4 or len(grid_b) != 4:
        raise ValueError("grid must be (crs, width, height, transform)")
    if grid_a[:3] != grid_b[:3] or len(grid_a[3]) != 6 or len(grid_b[3]) != 6:
        return False
    return all(isclose(float(x), float(y), rel_tol=0.0, abs_tol=tol) for x, y in zip(grid_a[3], grid_b[3]))


def transition_counts(before, after, valid_before=None, valid_after=None):
    """Return sorted transition counts {(from_class,to_class): n}; exclude invalid pairs."""
    if len(before) != len(after):
        raise ValueError("rasters must have same shape")
    rows = len(before)
    if valid_before is None:
        valid_before = [[True] * len(row) for row in before]
    if valid_after is None:
        valid_after = [[True] * len(row) for row in after]
    if len(valid_before) != rows or len(valid_after) != rows:
        raise ValueError("mask shape mismatch")
    counts = {}
    for i, (r0, r1, m0, m1) in enumerate(zip(before, after, valid_before, valid_after)):
        if not (len(r0) == len(r1) == len(m0) == len(m1)):
            raise ValueError("rasters and masks must have same shape")
        for x, y, ok0, ok1 in zip(r0, r1, m0, m1):
            if ok0 and ok1:
                key = f"{x}->{y}"
                counts[key] = counts.get(key, 0) + 1
    return dict(sorted(counts.items()))

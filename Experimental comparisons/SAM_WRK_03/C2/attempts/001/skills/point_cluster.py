"""Conservative DBSCAN helpers for planar point coordinates."""

import numpy as np
from sklearn.cluster import DBSCAN


def cluster_xy(xy, eps, min_samples=5):
    """Cluster a finite n-by-2 coordinate array; caller ensures suitable linear units."""
    if not np.isfinite(eps) or eps <= 0:
        raise ValueError("eps must be finite and greater than zero")
    if isinstance(min_samples, bool) or not isinstance(min_samples, (int, np.integer)) or min_samples < 1:
        raise ValueError("min_samples must be a positive integer")
    coords = np.asarray(xy, dtype=float)
    if coords.ndim != 2 or coords.shape[1] != 2 or coords.shape[0] == 0:
        raise ValueError("xy must be a non-empty n-by-2 array")
    if not np.isfinite(coords).all():
        raise ValueError("Coordinates must be finite")
    return DBSCAN(eps=float(eps), min_samples=int(min_samples)).fit_predict(coords).tolist()


def dbscan_points(gdf, eps, min_samples=5, label_column="cluster"):
    """Return a GeoDataFrame copy with labels; eps uses projected CRS coordinate units.

    Assumes all geometries are point observations and planar distance is appropriate.
    """
    if gdf.crs is None:
        raise ValueError("GeoDataFrame must have a known CRS")
    if not gdf.crs.is_projected:
        raise ValueError("Use a suitable projected CRS for planar DBSCAN distances")
    geom = gdf.geometry
    if geom.isna().any() or geom.is_empty.any():
        raise ValueError("Missing or empty geometries must be handled before clustering")
    if not geom.geom_type.eq("Point").all():
        raise ValueError("All geometries must be Points")
    if not isinstance(label_column, str) or not label_column:
        raise ValueError("label_column must be a non-empty string")
    xy = np.column_stack((geom.x.to_numpy(), geom.y.to_numpy()))
    result = gdf.copy()
    result[label_column] = cluster_xy(xy, eps, min_samples)
    return result

"""Small CRS preflight helper for Python reference-map workflows."""
from pyproj import CRS

def crs_plan(source_crs, target_crs=None, require_projected=False):
    """Validate CRS choices and return a transformation plan without changing data.

    `source_crs` and `target_crs` accept pyproj/GeoPandas CRS inputs. A missing
    source CRS is an error: do not infer it from coordinate ranges. If no target
    is provided, retain source CRS. Set require_projected=True when a workflow
    specifically requires planar linear units (for example, a local scale bar).
    """
    if source_crs is None:
        raise ValueError("source CRS is missing; establish it from authoritative metadata")
    source = CRS.from_user_input(source_crs)
    target = source if target_crs is None else CRS.from_user_input(target_crs)
    if require_projected and not target.is_projected:
        raise ValueError("target CRS must be projected for this planar-distance workflow")
    axes = target.axis_info
    return {
        "source": source.to_string(),
        "target": target.to_string(),
        "transform_required": not source.equals(target),
        "source_is_geographic": source.is_geographic,
        "target_is_projected": target.is_projected,
        "target_axis_units": [axis.unit_name for axis in axes],
    }

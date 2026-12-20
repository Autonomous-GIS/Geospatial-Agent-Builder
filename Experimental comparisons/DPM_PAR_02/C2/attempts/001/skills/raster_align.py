"""Small array-based Rasterio warp helper for tests and compact workflows."""
import numpy as np
from rasterio.enums import Resampling
from rasterio.transform import Affine
from rasterio.warp import reproject


def warp_array_to_grid(source, src_transform, src_crs, dst_transform, dst_crs,
                       out_shape, dst_nodata, resampling="nearest",
                       src_nodata=None):
    """Warp a 2-D numeric array onto an explicit target grid.

    Transforms are six-element Affine constructor tuples. This does not read or
    write files or transfer dataset masks/alpha/band metadata.
    """
    src = np.asarray(source)
    if src.ndim != 2:
        raise ValueError("source must be a 2-D single-band array")
    if len(out_shape) != 2 or any(int(n) <= 0 for n in out_shape):
        raise ValueError("out_shape must contain positive (height, width)")
    if src_crs is None or dst_crs is None:
        raise ValueError("source and destination CRS are required")
    if resampling not in Resampling.__members__:
        raise ValueError(f"unsupported resampling method: {resampling}")
    method = Resampling[resampling]
    if src.dtype.kind not in "iuf":
        raise ValueError("source must have integer or floating numeric dtype")
    try:
        numeric_nodata = float(dst_nodata)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("dst_nodata must be numeric") from exc
    if src.dtype.kind in "iu":
        limits = np.iinfo(src.dtype)
        if (not np.isfinite(numeric_nodata) or not numeric_nodata.is_integer()
                or not limits.min <= numeric_nodata <= limits.max):
            raise ValueError("dst_nodata is not representable by source dtype")
    elif np.isfinite(numeric_nodata):
        if not np.isfinite(np.asarray(numeric_nodata, dtype=src.dtype).item()):
            raise ValueError("dst_nodata overflows source dtype")
    dst = np.full(tuple(map(int, out_shape)), dst_nodata, dtype=src.dtype)
    reproject(
        source=src,
        destination=dst,
        src_transform=Affine(*src_transform),
        src_crs=src_crs,
        src_nodata=src_nodata,
        dst_transform=Affine(*dst_transform),
        dst_crs=dst_crs,
        dst_nodata=dst_nodata,
        resampling=method,
        init_dest_nodata=True,
    )
    return dst.tolist()

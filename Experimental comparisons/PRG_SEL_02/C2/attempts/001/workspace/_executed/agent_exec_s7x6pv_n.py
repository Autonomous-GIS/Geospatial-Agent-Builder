import os,json
w=os.environ['AGENT_WORKSPACE']
state={"objective":"Compute developed-land share for Maricopa County, Arizona census tracts from supplied categorical raster and deliver reusable code, tract GeoPackage, and validation CSV.","definitions":{"population":"tracts_az.gpkg features STATEFP=04 and COUNTYFP=013 (Maricopa County)","developed_classes":[21,22,23,24],"share":"valid raster cell area in classes 21-24 / valid raster cell area within tract","pixel_membership":"pixel-center inclusion (all_touched=False); raster nodata/mask excluded","area":"pixel count multiplied by projected grid pixel area, converted to m²"},"method":"Rasterio blockwise processing of source native blocks; STRtree finds intersecting tract geometries, rasterize tract IDs per block, accumulate valid/developed pixel counts; no full raster load.","inputs":[{"path":"input/landcover_az.tif","observed":"22528x24576, 1-band uint8, 30m EPSG:5070, nodata=0, tiled 512x512; observed categories include 21-24; mask nodata"},{"path":"input/tracts_az.gpkg","observed":"layer tracts, 1765 Polygon features, EPSG:4326; county selection by STATEFP/COUNTYFP"}],"artifacts":[],"completed_operations":["Inspected raster metadata, block shape, class histogram and vector layer/fields."],"assumptions":["Raster values 21-24 are the developed categories (NLCD-style developed intensity classes); no external category legend was supplied.","Share denominator is all non-nodata raster-covered land-cover pixels in tract, not Census ALAND and not whole tract area.","Pixel-center boundary inclusion is the zonal rule; raster is equal-area projected so cell area is constant."],"validation_gates":["synthetic raster with non-square dimensions, valid zero and nodata holes compared to analytic values","output metadata/tract count/share range/area consistency","memory bounded by raster block plus per-window arrays"],"next_action":"Implement reusable function; run full tract analysis and validation; save deliverables."}
with open(os.path.join(w,'skill_task_state.json'),'w') as f: json.dump(state,f,indent=2)
code=r'''"""Blockwise developed-land share by census tract.

The default developed classes (21-24) follow the NLCD-style categorical
coding present in the supplied raster. A pixel belongs to a tract when its
center is inside its geometry. Raster-invalid pixels are excluded from both
numerator and denominator. Output area uses the raster's projected cell area.
"""
from __future__ import annotations

import math
import os
from collections import defaultdict
from pathlib import Path

import fiona
import numpy as np
import rasterio
from affine import Affine
from pyproj import CRS, Transformer
from rasterio.features import rasterize
from shapely.geometry import box, shape
from shapely.ops import transform as transform_geom
from shapely.strtree import STRtree


def developed_share_by_tract(
    raster_path,
    tracts_path,
    output_path,
    *,
    raster_band=1,
    tracts_layer="tracts",
    state_field="STATEFP",
    state_code="04",
    county_field="COUNTYFP",
    county_code="013",
    developed_codes=(21, 22, 23, 24),
    chunk_shape=None,
    output_layer="tracts",
):
    """Create a GeoPackage with developed area/share for selected tracts.

    Parameters are filesystem paths. Source layers are read-only; output is
    created/replaced at ``output_path``. The input raster must have a known,
    projected CRS and affine grid; the input vector CRS must be known. Raster
    values in ``developed_codes`` are developed. All raster-valid values,
    including zero when zero is valid, contribute to the denominator.

    ``chunk_shape`` optionally sets (height, width) windows. By default native
    raster blocks are used. Windows are clipped to raster bounds. Memory usage
    is O(window pixels + geometries), not O(raster pixels). The tract vector
    geometries and spatial index are retained in memory.

    Results add developed_pixels, valid_pixels, developed_area_m2,
    valid_area_m2 and developed_share. Share is NaN/NULL when no valid raster
    pixels fall in the tract. Pixel areas are calculated from the affine
    determinant and projected CRS linear-unit conversion to metres.

    Returns a dictionary of summary counts and configuration.
    """
    developed_codes = tuple(int(x) for x in developed_codes)
    if not developed_codes:
        raise ValueError("developed_codes must contain at least one class")
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()

    # Load only the selected tract features, preserving original geometry for output.
    with fiona.open(tracts_path, layer=tracts_layer) as vec:
        if not vec.crs_wkt and not vec.crs:
            raise ValueError("tract layer has no CRS")
        vector_crs = CRS.from_user_input(vec.crs_wkt or vec.crs)
        schema = dict(vec.schema)
        base_fields = dict(schema["properties"])
        for field in (state_field, county_field):
            if field not in base_fields:
                raise ValueError(f"missing tract selector field: {field}")
        features = []
        for ft in vec:
            props = dict(ft["properties"])
            if str(props[state_field]) == str(state_code) and str(props[county_field]) == str(county_code):
                if ft["geometry"] is None:
                    continue
                features.append({"geometry": dict(ft["geometry"]), "properties": props})
        vector_wkt = vec.crs_wkt
    if not features:
        raise ValueError("no tracts match the requested state/county codes")

    with rasterio.open(raster_path) as src:
        if src.crs is None:
            raise ValueError("raster has no CRS")
        raster_crs = CRS.from_user_input(src.crs)
        if not raster_crs.is_projected:
            raise ValueError("raster CRS must be projected for area reporting")
        if raster_band < 1 or raster_band > src.count:
            raise ValueError("raster_band is outside available bands")
        transformer = Transformer.from_crs(vector_crs, raster_crs, always_xy=True)
        geoms = [transform_geom(transformer.transform, shape(ft["geometry"])) for ft in features]
        tree = STRtree(geoms)
        counts_valid = np.zeros(len(geoms), dtype=np.int64)
        counts_developed = np.zeros(len(geoms), dtype=np.int64)
        classes = set(developed_codes)
        unit_to_m = raster_crs.axis_info[0].unit_conversion_factor
        if unit_to_m is None or not math.isfinite(unit_to_m) or unit_to_m <= 0:
            raise ValueError("cannot convert raster CRS units to metres")
        cell_area_m2 = abs(src.transform.a * src.transform.e - src.transform.b * src.transform.d) * unit_to_m**2
        if cell_area_m2 <= 0 or not math.isfinite(cell_area_m2):
            raise ValueError("invalid raster pixel area")
        bh, bw = chunk_shape or src.block_shapes[raster_band - 1]
        if bh <= 0 or bw <= 0:
            raise ValueError("chunk dimensions must be positive")

        # Use bounded windows, even if the caller requests a size different from
        # storage blocks. Block alignment is used by default for efficient IO.
        for row in range(0, src.height, bh):
            h = min(bh, src.height - row)
            for col in range(0, src.width, bw):
                w = min(bw, src.width - col)
                win = rasterio.windows.Window(col, row, w, h)
                wt = src.window_transform(win)
                corners = [wt * (0, 0), wt * (w, 0), wt * (w, h), wt * (0, h)]
                extent = box(min(x for x, y in corners), min(y for x, y in corners),
                             max(x for x, y in corners), max(y for x, y in corners))
                query = tree.query(extent)
                if len(query) == 0:
                    continue
                # Shapely 2 returns integer indices; support Shapely 1 as well.
                if isinstance(query[0], (int, np.integer)):
                    inds = np.asarray(query, dtype=np.intp)
                else:
                    by_id = {id(g): i for i, g in enumerate(geoms)}
                    inds = np.asarray([by_id[id(g)] for g in query], dtype=np.intp)
                # Exclude bbox-only matches that do not geometrically intersect.
                inds = np.asarray([i for i in inds if geoms[int(i)].intersects(extent)], dtype=np.intp)
                if not len(inds):
                    continue
                # Per-window labels are local IDs to reduce label dtype; 0 is outside.
                local_shapes = ((geoms[int(i)], j + 1) for j, i in enumerate(inds))
                labels = rasterize(local_shapes, out_shape=(h, w), transform=wt,
                                   fill=0, dtype="uint16", all_touched=False)
                vals = src.read(raster_band, window=win, masked=False)
                valid = src.read_masks(raster_band, window=win) != 0
                # Guard against drivers that don't reflect nodata in read_masks.
                if src.nodata is not None:
                    if isinstance(src.nodata, float) and math.isnan(src.nodata):
                        valid &= ~np.isnan(vals)
                    else:
                        valid &= vals != src.nodata
                hit = (labels > 0) & valid
                if not hit.any():
                    continue
                local_ids = labels[hit].astype(np.intp) - 1
                valid_hist = np.bincount(local_ids, minlength=len(inds))
                counts_valid[inds] += valid_hist
                dev = np.isin(vals[hit], tuple(classes))
                dev_hist = np.bincount(local_ids[dev], minlength=len(inds))
                counts_developed[inds] += dev_hist

    # Add calculated fields without altering source geometry or attributes.
    schema["properties"] = dict(base_fields)
    schema["properties"].update({
        "developed_pixels": "int", "valid_pixels": "int",
        "developed_area_m2": "float", "valid_area_m2": "float",
        "developed_share": "float",
    })
    share_values = []
    with fiona.open(output_path, "w", driver="GPKG", layer=output_layer,
                    schema=schema, crs_wkt=vector_wkt) as dst:
        for i, ft in enumerate(features):
            nv, nd = int(counts_valid[i]), int(counts_developed[i])
            share = nd / nv if nv else None
            share_values.append(share)
            props = dict(ft["properties"])
            props.update({
                "developed_pixels": nd,
                "valid_pixels": nv,
                "developed_area_m2": nd * cell_area_m2,
                "valid_area_m2": nv * cell_area_m2,
                "developed_share": share,
            })
            dst.write({"geometry": ft["geometry"], "properties": props})
    return {
        "tract_count": len(features),
        "tracts_with_valid_pixels": int(np.count_nonzero(counts_valid)),
        "developed_codes": developed_codes,
        "cell_area_m2": cell_area_m2,
        "total_valid_pixels": int(counts_valid.sum()),
        "total_developed_pixels": int(counts_developed.sum()),
        "output_path": str(out),
    }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raster")
    parser.add_argument("tracts")
    parser.add_argument("output")
    parser.add_argument("--layer", default="tracts")
    parser.add_argument("--state-code", default="04")
    parser.add_argument("--county-code", default="013")
    args = parser.parse_args()
    print(developed_share_by_tract(args.raster, args.tracts, args.output,
                                   tracts_layer=args.layer,
                                   state_code=args.state_code,
                                   county_code=args.county_code))
'''
path=os.path.join(w,'developed_area.py');open(path,'w').write(code)
print(path,len(code))
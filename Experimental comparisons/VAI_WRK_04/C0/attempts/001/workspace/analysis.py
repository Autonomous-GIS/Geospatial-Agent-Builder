#!/usr/bin/env python3
"""Centre County developed-land zonal statistics and tract reconciliation.
Uses pixel-center rasterization in EPSG:5070; codes 21-24 are developed;
class 0/nodata is excluded from denominators.
"""
import csv, os
from pathlib import Path
import fiona
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.windows import from_bounds, Window
from pyproj import Transformer
from shapely.geometry import shape, mapping
from shapely.ops import transform as geom_transform, unary_union

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
RASTER, TRACTS, COUNTIES = DATA/"landcover_pa.tif", DATA/"tracts_pa.gpkg", DATA/"counties.geojson"
COUNTY_GEOID = "42027"
DEVELOPED = {21, 22, 23, 24}
with rasterio.open(RASTER) as src:
    raster_crs = src.crs
    if not raster_crs or not raster_crs.is_projected:
        raise ValueError("Expected projected raster CRS")
    px_area = abs(src.transform.a*src.transform.e - src.transform.b*src.transform.d)
    if px_area <= 0: raise ValueError("Invalid pixel area")
    to_raster = Transformer.from_crs("EPSG:4326", raster_crs, always_xy=True).transform
    with fiona.open(COUNTIES) as coll:
        county_features = [f for f in coll if f["properties"].get("GEOID") == COUNTY_GEOID]
    if len(county_features) != 1: raise ValueError("Expected one Centre County footprint")
    county_geom = geom_transform(to_raster, shape(county_features[0]["geometry"]))
    with fiona.open(TRACTS, layer="tracts") as coll:
        tracts = [f for f in coll if f["properties"].get("STATEFP")=="42" and f["properties"].get("COUNTYFP")=="027"]
    if not tracts: raise ValueError("No Centre County tracts")
    tracts.sort(key=lambda f: f["properties"]["GEOID"])
    tract_geoms = [(dict(f["properties"]), geom_transform(to_raster, shape(f["geometry"]))) for f in tracts]
    tract_union = unary_union([geom for _, geom in tract_geoms])
    county_outside_tract_km2 = county_geom.difference(tract_union).area / 1e6
    tract_outside_county_km2 = tract_union.difference(county_geom).area / 1e6
    boundary_symdiff_km2 = county_geom.symmetric_difference(tract_union).area / 1e6
    raw = from_bounds(*county_geom.bounds, transform=src.transform)
    c0=max(0,int(np.floor(raw.col_off))); r0=max(0,int(np.floor(raw.row_off)))
    c1=min(src.width,int(np.ceil(raw.col_off+raw.width))); r1=min(src.height,int(np.ceil(raw.row_off+raw.height)))
    if c1<=c0 or r1<=r0: raise ValueError("County does not intersect raster")
    win=Window(c0,r0,c1-c0,r1-r0)
    arr=src.read(1,window=win); trans=src.window_transform(win)
    nodata=src.nodata
    valid=(arr != nodata) if nodata is not None else (arr != 0)
    developed=np.isin(arr,list(DEVELOPED)) & valid
    def stats(geom):
        mask=rasterize([(mapping(geom),1)],out_shape=arr.shape,transform=trans,fill=0,all_touched=False,dtype="uint8").astype(bool)
        return int(mask.sum()),int(np.count_nonzero(mask & valid)),int(np.count_nonzero(mask & developed))
    results=[]
    for props,geom in tract_geoms:
        inside,valid_n,dev_n=stats(geom)
        results.append({"scope":"tract","GEOID":props["GEOID"],"name":props["NAMELSAD"],"raster_cells":inside,"valid_cells":valid_n,"developed_cells":dev_n})
    county_inside,county_valid,county_dev=stats(county_geom)

tract_inside=sum(x["raster_cells"] for x in results)
tract_valid=sum(x["valid_cells"] for x in results)
tract_dev=sum(x["developed_cells"] for x in results)
for row in results:
    row.update(valid_area_km2=row["valid_cells"]*px_area/1e6,
      developed_area_km2=row["developed_cells"]*px_area/1e6,
      developed_area_acres=row["developed_cells"]*px_area/4046.8564224,
      developed_pct_valid_area=(100*row["developed_cells"]/row["valid_cells"] if row["valid_cells"] else 0.0),
      developed_diff_cells_vs_county="",developed_diff_area_km2_vs_county="")
def county_row(scope,name,inside,valid_n,dev_n,diff=False):
    delta=dev_n-county_dev if diff else ""
    return {"scope":scope,"GEOID":COUNTY_GEOID,"name":name,"raster_cells":inside,"valid_cells":valid_n,"developed_cells":dev_n,
      "valid_area_km2":valid_n*px_area/1e6,"developed_area_km2":dev_n*px_area/1e6,
      "developed_area_acres":dev_n*px_area/4046.8564224,"developed_pct_valid_area":100*dev_n/valid_n if valid_n else 0.0,
      "developed_diff_cells_vs_county":delta,"developed_diff_area_km2_vs_county":delta*px_area/1e6 if diff else ""}
county_direct=county_row("county_direct","Centre County (direct footprint)",county_inside,county_valid,county_dev)
tract_total=county_row("tract_sum","Sum of Centre County tracts",tract_inside,tract_valid,tract_dev,True)
fields=["scope","GEOID","name","raster_cells","valid_cells","developed_cells","valid_area_km2","developed_area_km2","developed_area_acres","developed_pct_valid_area","developed_diff_cells_vs_county","developed_diff_area_km2_vs_county"]
with (OUT/"tract_reconciliation.csv").open("w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(results); w.writerow(county_direct); w.writerow(tract_total)
cell_delta=tract_dev-county_dev
area_delta=cell_delta*px_area/1e6
pct_delta=100*area_delta/(county_dev*px_area/1e6) if county_dev else float("nan")
note=f"""# Centre County developed-land reconciliation

**Decision:** Use the direct county-footprint statistic as the county estimate and retain the tract results for tract-level reporting. The sum of tract developed area differs from the county result by **{cell_delta:+,} developed raster cells** ({area_delta:+.4f} km²; {pct_delta:+.3f}% of the direct county estimate). This is the measured reconciliation residual; it has not been allocated to tracts.

The direct county result is **{county_dev:,} developed cells = {county_dev*px_area/1e6:.4f} km² ({county_dev*px_area/4046.8564224:,.1f} acres)**. Developed land is {100*county_dev/county_valid:.2f}% of valid raster-cell area. Per-tract values, plus direct-county and summed-tract rows, are in `tract_reconciliation.csv`.

**Method and interpretation:** Centre County is selected by GEOID 42027 and Pennsylvania tracts by FIPS 42/027. Polygons are transformed from EPSG:4326 into the raster CRS ({raster_crs}); pixel centers determine inclusion (`all_touched=False`). Each pixel contributes {px_area:.0f} m². NLCD-style classes 21–24 (developed open space through high intensity) are treated as developed; class 0/nodata is excluded from valid-area denominators. Percent is developed area divided by valid raster-cell area, not a population or parcel metric.

The input county polygon and tract union are not coterminous: their symmetric difference is {boundary_symdiff_km2:.2f} km² (county outside tract union {county_outside_tract_km2:.2f} km²; tract union outside county {tract_outside_county_km2:.2f} km²). Thus the residual reflects material source-boundary disagreement as well as raster-cell allocation; it should not be interpreted as a summation error or corrected by reallocating area. The direct county mask is retained for county reporting, and tract results remain tied to their supplied polygons. `analysis.py` reproduces the calculation from the supplied read-only inputs.
"""
(OUT/"decision_note.md").write_text(note,encoding="utf-8")
print(f"tracts={len(results)} CRS={raster_crs} pixel_area={px_area:.0f} m2")
print(f"county direct inside/valid/developed={county_inside}/{county_valid}/{county_dev}")
print(f"tract sum inside/valid/developed={tract_inside}/{tract_valid}/{tract_dev}")
print(f"difference={cell_delta} cells, {area_delta:.6f} km2 ({pct_delta:.4f}%)")
print(f"boundary symmetric difference={boundary_symdiff_km2:.3f} km2; county outside tracts={county_outside_tract_km2:.3f}; tracts outside county={tract_outside_county_km2:.3f}")

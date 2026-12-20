import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
code=r'''#!/usr/bin/env python3
"""Audit NLCD-style land-cover coverage for King County, Washington.

Inputs (read-only): counties.geojson, landcover_wa.tif under AGENT_DATA_DIR.
Outputs: coverage_audit.csv, coverage_map.png, decision_note.md in AGENT_WORKSPACE.
Uses raster pixel-centers (all_touched=False); area is pixel count x pixel area.
Assumed legend: 0/declared NoData=missing; 11=open water; 21-24=developed;
all other nonzero values=other valid land cover. No thematic accuracy inference.
"""
import os
import csv
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.windows import from_bounds
from rasterio.features import geometry_mask
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

DATA = os.environ.get("AGENT_DATA_DIR", ".")
OUT = os.environ.get("AGENT_WORKSPACE", ".")
RASTER = os.path.join(DATA, "landcover_wa.tif")
COUNTIES = os.path.join(DATA, "counties.geojson")
os.makedirs(OUT, exist_ok=True)

counties = gpd.read_file(COUNTIES)
king = counties[(counties["STATEFP"].astype(str).str.zfill(2) == "53") &
                (counties["NAME"] == "King")]
if len(king) != 1:
    raise ValueError(f"Expected one King County, WA feature, found {len(king)}")

with rasterio.open(RASTER) as src:
    if src.crs is None or king.crs is None:
        raise ValueError("Both raster and county boundary must have a CRS")
    king_proj = king.to_crs(src.crs)
    geom = king_proj.geometry.iloc[0]
    # This workflow audits cells on the raster grid; flag incomplete map footprint.
    b = geom.bounds
    rb = src.bounds
    if b[0] < rb.left or b[1] < rb.bottom or b[2] > rb.right or b[3] > rb.top:
        raise ValueError("King County bounds extend beyond raster; outside-grid area needs explicit handling")
    win = from_bounds(*b, transform=src.transform).round_offsets().round_lengths()
    arr = src.read(1, window=win, masked=False)
    transform = src.window_transform(win)
    inside = geometry_mask([geom.__geo_interface__], out_shape=arr.shape,
                           transform=transform, invert=True, all_touched=False)
    nd = src.nodata
    missing = inside & ((arr == nd) if nd is not None else np.zeros(arr.shape, bool))
    valid = inside & ~missing
    developed = valid & np.isin(arr, [21, 22, 23, 24])
    water = valid & (arr == 11)
    other = valid & ~developed & ~water
    counts = {"developed": int(developed.sum()), "water": int(water.sum()),
              "other_land_cover": int(other.sum()), "missing_coverage": int(missing.sum())}
    ncounty = int(inside.sum())
    if sum(counts.values()) != ncounty:
        raise AssertionError("Coverage categories do not partition King County grid cells")
    pixel_km2 = abs(src.transform.a * src.transform.e - src.transform.b * src.transform.d) / 1e6
    all_valid = counts["developed"] + counts["water"] + counts["other_land_cover"]
    nonwater = counts["developed"] + counts["other_land_cover"]
    pct_allvalid = 100 * counts["developed"] / all_valid if all_valid else float("nan")
    pct_nonwater = 100 * counts["developed"] / nonwater if nonwater else float("nan")
    pct_point = {key: 100 * val / ncounty if ncounty else float("nan") for key,val in counts.items()}
    unique = np.unique(arr[valid]).tolist()
    crs = src.crs.to_string()
    resolution = src.res

# CSV records provide the exhaustive coverage partition plus the requested denominator comparison.
csv_path = os.path.join(OUT, "coverage_audit.csv")
with open(csv_path, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["record_type", "category", "pixel_count", "area_km2",
        "denominator_pixels", "percentage", "denominator_definition", "notes"])
    w.writeheader()
    for cat in ("developed", "water", "other_land_cover", "missing_coverage"):
        w.writerow({"record_type":"coverage", "category":cat, "pixel_count":counts[cat],
                    "area_km2":f"{counts[cat]*pixel_km2:.6f}", "denominator_pixels":ncounty,
                    "percentage":f"{pct_point[cat]:.6f}",
                    "denominator_definition":"all King County raster-grid cells whose centers fall inside county",
                    "notes":"Developed=NLCD-style codes 21-24; water=11; NoData=missing; all other nonzero valid values=other"})
    for name,denom,pct,definition in [
        ("developed_pct_all_valid",all_valid,pct_allvalid,"all valid land-cover cells (developed + water + other)"),
        ("developed_pct_nonwater",nonwater,pct_nonwater,"valid nonwater cells (developed + other; excludes code 11)")]:
        w.writerow({"record_type":"developed_percentage", "category":name,
                    "pixel_count":counts["developed"], "area_km2":f"{counts['developed']*pixel_km2:.6f}",
                    "denominator_pixels":denom, "percentage":f"{pct:.6f}",
                    "denominator_definition":definition,
                    "notes":"Numerator is developed pixels (codes 21-24); missing coverage excluded"})

# Four-category map, with outside-county pixels transparent.
classes = np.zeros(arr.shape, dtype=np.uint8)
classes[inside & missing] = 1
classes[developed] = 2
classes[water] = 3
classes[other] = 4
shown = np.ma.array(classes, mask=~inside)
cmap = ListedColormap(["#d9d9d9", "#c83e4d", "#2389bd", "#8ab17d"])
norm = BoundaryNorm([0.5,1.5,2.5,3.5,4.5], cmap.N)
fig, ax = plt.subplots(figsize=(9, 8), constrained_layout=True)
ax.imshow(shown, cmap=cmap, norm=norm, extent=(transform.c, transform.c+arr.shape[1]*transform.a,
        transform.f+arr.shape[0]*transform.e, transform.f), interpolation="nearest", origin="upper")
king_proj.boundary.plot(ax=ax, color="#222222", linewidth=0.65)
ax.set_title("King County, Washington — land-cover coverage\n30 m raster; county pixel-center inclusion")
ax.set_xlabel(f"Easting ({crs})"); ax.set_ylabel("Northing (m)")
handles=[Patch(facecolor="#c83e4d",label="Developed (21–24)"),Patch(facecolor="#2389bd",label="Water (11)"),
         Patch(facecolor="#8ab17d",label="Other valid land cover"),Patch(facecolor="#d9d9d9",label="Missing / NoData")]
ax.legend(handles=handles,loc="lower left",framealpha=0.95)
fig.savefig(os.path.join(OUT,"coverage_map.png"),dpi=180)
plt.close(fig)

change = pct_nonwater-pct_allvalid
note = f'''# King County land-cover coverage audit

## Decision
Developed land is **{pct_allvalid:.2f}% of all valid land-cover area** and **{pct_nonwater:.2f}% of valid nonwater land** ({change:+.2f} percentage points when water is excluded). Missing coverage is reported separately and excluded from both denominators. The CSV gives pixel counts, estimated area, county-grid shares, and both denominator-specific developed percentages.

## Method and assumptions
Inputs: `landcover_wa.tif` and `counties.geojson` from `AGENT_DATA_DIR`. The raster is a 30 m, one-band uint8 GeoTIFF in {crs}; pixel area is {pixel_km2*1e6:.0f} m². King County (Washington GEOID 53033) was projected to raster CRS. A pixel is in-county when its center falls within the county polygon (`all_touched=False`). Counts partition {ncounty:,} in-county raster cells. Legend assumption, inferred from familiar NLCD-style codes (no legend metadata supplied): 0/declared NoData = missing; 11 = open water; 21–24 = developed; all other nonzero values = other valid land cover. Observed valid codes: {', '.join(map(str,unique))}. Percentages are grid-cell area-weighted, with equal-area pixels.

## Limitations and use
This is a coverage/composition audit, not an independent thematic-accuracy assessment; code interpretation should be confirmed against authoritative product documentation. The raster footprint contains the county bounding box. County boundary alignment, raster classification errors, and reference-label accuracy were not independently evaluated. Missing is NoData inside the county grid, not any valid non-developed class. Suitable for county-level summary, not parcel-level decisions.
'''
if len(note.split()) > 400:
    raise AssertionError("Decision note exceeds 400 words")
with open(os.path.join(OUT,"decision_note.md"),"w",encoding="utf-8") as f: f.write(note)
print({"counts":counts,"county_cells":ncounty,"all_valid":all_valid,"nonwater":nonwater,
       "developed_pct_all_valid":pct_allvalid,"developed_pct_nonwater":pct_nonwater,
       "note_words":len(note.split()),"observed_codes":unique,"crs":crs})
'''
open(p,'w').write(code)
print('wrote',p)
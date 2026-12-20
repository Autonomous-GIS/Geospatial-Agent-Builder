from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Create a four-class Centre County land-cover map from supplied local data."""
from pathlib import Path
import os
import json
import csv

import numpy as np
import rasterio
from rasterio.mask import mask
from rasterio.transform import array_bounds
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform as transform_geom
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

DATA_DIR = Path(os.environ.get("AGENT_DATA_DIR", Path(__file__).resolve().parent.parent / "input"))
OUT_DIR = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
RASTER_PATH = DATA_DIR / "landcover_pa.tif"
COUNTIES_PATH = DATA_DIR / "counties.geojson"

# NLCD-style source codes grouped into the requested broad categories.
GROUPS = [
    ("Developed", [21, 22, 23, 24], "#d95f59"),
    ("Forest", [41, 42, 43], "#28734a"),
    ("Water", [11], "#3d8fc4"),
    ("Other land", [31, 52, 71, 81, 82, 90, 95], "#d6bd74"),
]
CODE_TO_CLASS = {code: i + 1 for i, (_, codes, _) in enumerate(GROUPS) for code in codes}
NODATA = 0


def find_county(path):
    doc = json.loads(path.read_text())
    feat = next(f for f in doc["features"]
                if f["properties"].get("NAME") == "Centre"
                and f["properties"].get("STATEFP") == "42")
    src_crs = doc.get("crs", {}).get("properties", {}).get("name", "EPSG:4326")
    geom = shape(feat["geometry"])
    return geom, src_crs


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    county_geo, county_crs = find_county(COUNTIES_PATH)
    with rasterio.open(RASTER_PATH) as src:
        if src.crs is None:
            raise ValueError("Land-cover raster has no CRS")
        # GeoJSON CRS is CRS84 (longitude/latitude); transform to raster grid CRS.
        tr = Transformer.from_crs(county_crs, src.crs, always_xy=True)
        county = transform_geom(tr.transform, county_geo)
        data, out_transform = mask(src, [county.__geo_interface__], crop=True,
                                   all_touched=False, filled=False)
        raw = data[0]
        valid = ~np.ma.getmaskarray(raw)
        vals = np.asarray(raw.data)
        observed = set(np.unique(vals[valid]).astype(int).tolist())
        unmapped = observed - set(CODE_TO_CLASS)
        if unmapped:
            raise ValueError(f"Unexpected valid land-cover codes: {sorted(unmapped)}")
        classified = np.zeros(vals.shape, dtype=np.uint8)
        for code, cls in CODE_TO_CLASS.items():
            classified[valid & (vals == code)] = cls
        valid_count = int(valid.sum())
        if valid_count == 0:
            raise ValueError("No valid raster cells within Centre County")
        # EPSG:5070 is equal-area; source pixel size is 30 m, so each cell is 900 m².
        cell_area_km2 = abs(src.transform.a * src.transform.e) / 1_000_000
        crs_text = src.crs.to_string()
        resolution = (abs(src.transform.a), abs(src.transform.e))

    rows = []
    for cls, (name, codes, color) in enumerate(GROUPS, start=1):
        n = int(np.count_nonzero(classified == cls))
        rows.append({
            "category": name,
            "source_class_codes": ";".join(map(str, codes)),
            "pixel_count": n,
            "area_km2": round(n * cell_area_km2, 4),
            "percent_of_valid_county_area": round(100 * n / valid_count, 4),
        })
    with (OUT_DIR / "map_data.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    # Plot discrete class IDs; source nodata/outside-county cells remain transparent.
    shown = np.ma.masked_where(classified == NODATA, classified)
    cmap = ListedColormap([g[2] for g in GROUPS])
    cmap.set_bad("white", alpha=0)
    norm = BoundaryNorm([0.5, 1.5, 2.5, 3.5, 4.5], cmap.N)
    height, width = classified.shape
    left, bottom, right, top = array_bounds(height, width, out_transform)

    fig = plt.figure(figsize=(10, 9), facecolor="#fbfaf7")
    ax = fig.add_axes([0.08, 0.14, 0.68, 0.75])
    ax.set_facecolor("#f2f3f1")
    ax.imshow(shown, cmap=cmap, norm=norm, interpolation="nearest",
              extent=(left, right, bottom, top), origin="upper", rasterized=True)
    # County outline over the raster.
    x, y = county.exterior.xy
    ax.plot(x, y, color="#263238", linewidth=1.2)
    for ring in county.interiors:
        x, y = ring.xy
        ax.plot(x, y, color="#263238", linewidth=0.7)
    ax.set_xlim(left, right); ax.set_ylim(bottom, top)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("CENTRE COUNTY  |  PENNSYLVANIA", loc="left", pad=16,
                 fontsize=14, fontweight="bold", color="#263238")
    fig.text(0.08, 0.91, "Simplified land cover", fontsize=23, fontweight="bold", color="#17252a")
    fig.text(0.08, 0.875, "Broad classes summarized from the supplied 30 m land-cover raster",
             fontsize=10.5, color="#526168")

    handles = [Patch(facecolor=g[2], edgecolor="none", label=g[0]) for g in GROUPS]
    leg = ax.legend(handles=handles, title="LAND-COVER CLASS", loc="lower left",
                    bbox_to_anchor=(1.02, 0.02), frameon=False, labelspacing=1.15,
                    title_fontsize=9, fontsize=10)
    leg.get_title().set_color("#526168")
    # 10 km scale bar (map CRS uses metres); placed at bottom-right inside county map panel.
    scaley = bottom + (top-bottom)*0.075
    scalex = left + (right-left)*0.60
    ax.plot([scalex, scalex+10000], [scaley, scaley], color="#263238", linewidth=3, solid_capstyle="butt")
    ax.plot([scalex, scalex], [scaley-(top-bottom)*.008, scaley+(top-bottom)*.008], color="#263238", lw=1)
    ax.plot([scalex+10000, scalex+10000], [scaley-(top-bottom)*.008, scaley+(top-bottom)*.008], color="#263238", lw=1)
    ax.text(scalex+5000, scaley+(top-bottom)*.015, "10 km", ha="center", va="bottom", fontsize=9, color="#263238")
    ax.annotate("N", xy=(0.94, 0.91), xytext=(0.94, 0.83), xycoords="axes fraction",
                ha="center", va="center", fontsize=10, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color="#263238", lw=1.2), color="#263238")
    fig.text(0.08, 0.075,
             f"Area shares use valid county cells only  •  {valid_count:,} cells  •  {crs_text}  •  {resolution[0]:g} m pixels",
             fontsize=8.5, color="#526168")
    fig.text(0.08, 0.045, "Source: supplied landcover_pa.tif and counties.geojson  |  County boundary shown in dark outline",
             fontsize=8, color="#758187")
    fig.savefig(OUT_DIR / "map.png", dpi=220, facecolor=fig.get_facecolor())
    plt.close(fig)

    print(f"Wrote outputs to {OUT_DIR}; {valid_count:,} valid cells; CRS {crs_text}; resolution {resolution}")
    print("Category proportions (%):", {r['category']: r['percent_of_valid_county_area'] for r in rows})

if __name__ == "__main__":
    main()
'''
(w/'analysis.py').write_text(script)
print('saved',len(script))
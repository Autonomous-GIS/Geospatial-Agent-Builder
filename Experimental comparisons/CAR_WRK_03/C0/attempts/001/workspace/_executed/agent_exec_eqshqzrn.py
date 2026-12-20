import os, textwrap
work=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Create a simplified Centre County, PA land-cover map and category summary.

Inputs: landcover_pa.tif (30 m categorical raster) and counties.geojson.
Outputs: map.png, map_data.csv, decision_note.md in AGENT_WORKSPACE (or --out).
"""
import argparse
import os
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
import numpy as np
import pandas as pd
import rasterio
from rasterio.mask import mask
from rasterio.transform import array_bounds
from rasterio.warp import transform_geom
from shapely.geometry import mapping

CRS = "EPSG:5070"
# Group standard NLCD-style class values to a small set of readable categories.
GROUPS = {
    "Developed": {21, 22, 23, 24},
    "Forest": {41, 42, 43},
    "Water": {11},
    "Other": {31, 52, 71, 81, 82, 90, 95},
}
COLORS = {"Developed": "#c65d48", "Forest": "#4d8060",
          "Water": "#3989ad", "Other": "#e4bd65"}


def main():
    root = Path(os.environ.get("AGENT_DATA_DIR", "input"))
    out = Path(os.environ.get("AGENT_WORKSPACE", "."))
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=root)
    parser.add_argument("--out", type=Path, default=out)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    counties = gpd.read_file(args.data / "counties.geojson")
    selected = counties[counties["NAME"].str.casefold() == "centre"].copy()
    if selected.empty:
        raise ValueError("Centre County not found in counties.geojson")
    selected = selected.to_crs(CRS)
    county_geom = selected.geometry.iloc[0]

    with rasterio.open(args.data / "landcover_pa.tif") as src:
        geom_in_raster_crs = transform_geom(counties.crs, src.crs, mapping(county_geom))
        masked, transform = mask(src, [geom_in_raster_crs], crop=True, filled=False)
        raw = masked[0]
        valid = ~np.ma.getmaskarray(raw)
        values = np.asarray(raw.data)
        grouped = np.zeros(values.shape, dtype=np.uint8)  # 0 = outside mask
        category_codes = {name: i for i, name in enumerate(GROUPS, start=1)}
        for name, codes in GROUPS.items():
            grouped[valid & np.isin(values, list(codes))] = category_codes[name]
        # Flag unexpected valid codes rather than silently losing them.
        unexpected = valid & (grouped == 0)
        if unexpected.any():
            grouped[unexpected] = category_codes["Other"]
        counts = {name: int(np.count_nonzero(valid & (grouped == code)))
                  for name, code in category_codes.items()}
        cell_area_km2 = abs(src.transform.a * src.transform.e - src.transform.b * src.transform.d) / 1e6
        resolution = tuple(abs(x) for x in src.res)
        bounds = array_bounds(grouped.shape[0], grouped.shape[1], transform)
        extent = (bounds[1], bounds[3], bounds[0], bounds[2])
        raster_crs = src.crs

    total = sum(counts.values())
    records = []
    for name in GROUPS:
        n = counts[name]
        records.append({
            "category": name,
            "source_class_codes": ";".join(map(str, sorted(GROUPS[name]))),
            "pixel_count": n,
            "area_km2": n * cell_area_km2,
            "share_percent": 100 * n / total if total else 0,
        })
    pd.DataFrame(records).to_csv(args.out / "map_data.csv", index=False, float_format="%.4f")

    # Main categorical map
    cmap = ListedColormap([COLORS[name] for name in GROUPS])
    norm = BoundaryNorm([0.5, 1.5, 2.5, 3.5, 4.5], cmap.N)
    display = np.ma.masked_where(grouped == 0, grouped)
    fig = plt.figure(figsize=(11, 8.2), facecolor="#fbfaf7")
    ax = fig.add_axes([0.07, 0.13, 0.68, 0.76])
    ax.set_facecolor("#f1efe8")
    ax.imshow(display, extent=extent, origin="upper", interpolation="nearest",
              cmap=cmap, norm=norm, rasterized=True)
    selected.boundary.plot(ax=ax, color="#26343a", linewidth=1.25, zorder=4)
    minx, miny, maxx, maxy = county_geom.bounds
    padx, pady = (maxx-minx)*0.035, (maxy-miny)*0.035
    ax.set_xlim(minx-padx, maxx+padx)
    ax.set_ylim(miny-pady, maxy+pady)
    ax.set_aspect("equal")
    ax.set_xlabel("Easting (km, NAD83 / Conus Albers)", labelpad=7, color="#37474f")
    ax.set_ylabel("Northing (km)", labelpad=7, color="#37474f")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, pos: f"{x/1000:.0f}"))
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, pos: f"{y/1000:.0f}"))
    ax.grid(color="white", linewidth=.65, alpha=.85)
    ax.tick_params(labelsize=8, colors="#455a64")
    for spine in ax.spines.values():
        spine.set_color("#aab4b4")

    fig.text(.07, .955, "CENTRE COUNTY  |  LAND COVER", fontsize=17,
             fontweight="bold", color="#24343a")
    fig.text(.07, .922,
             f"Simplified classes  •  {resolution[0]:g} m raster  •  area shares by mapped pixel",
             fontsize=9.5, color="#54666a")

    # Legend plus locator map in a clean side panel.
    legax = fig.add_axes([.785, .53, .19, .31])
    legax.axis("off")
    legax.text(0, 1.0, "LAND-COVER CLASSES", fontsize=9, weight="bold",
               color="#34464a", va="top")
    legend_handles = [Patch(facecolor=COLORS[k], edgecolor="none", label=k) for k in GROUPS]
    legax.legend(handles=legend_handles, loc="upper left", bbox_to_anchor=(0, .88),
                 frameon=False, fontsize=10, labelspacing=1.05, handlelength=1.5)
    legax.text(0, .13, f"Mapped area\n{total*cell_area_km2:,.1f} km²",
               fontsize=9, color="#54666a", va="bottom", linespacing=1.5)

    loc = fig.add_axes([.79, .19, .17, .25])
    pa = counties[counties["STATEFP"].astype(str).str.zfill(2) == "42"].to_crs(CRS)
    if len(pa):
        pa.boundary.plot(ax=loc, color="#aab4b4", linewidth=.35)
        selected.plot(ax=loc, color=COLORS["Developed"], edgecolor="#26343a", linewidth=.6)
        loc.set_xlim(*pa.total_bounds[[0, 2]])
        loc.set_ylim(*pa.total_bounds[[1, 3]])
        loc.set_aspect("equal")
        loc.set_title("PENNSYLVANIA", loc="left", fontsize=8, pad=4,
                      color="#34464a", fontweight="bold")
        loc.axis("off")

    # Scale bar (20 km) and north arrow in map coordinates.
    x0 = minx + .12*(maxx-minx)
    y0 = miny + .08*(maxy-miny)
    ax.plot([x0, x0+20000], [y0, y0], color="#233238", lw=3, solid_capstyle="butt", zorder=6)
    ax.plot([x0, x0], [y0-700, y0+700], color="#233238", lw=1, zorder=6)
    ax.plot([x0+20000, x0+20000], [y0-700, y0+700], color="#233238", lw=1, zorder=6)
    ax.text(x0+10000, y0+1800, "20 km", ha="center", va="bottom",
            fontsize=8, color="#233238", zorder=6)
    nx, ny = maxx-.07*(maxx-minx), miny+.10*(maxy-miny)
    ax.annotate("N", xy=(nx, ny+9000), xytext=(nx, ny+1600), ha="center",
                fontsize=9, fontweight="bold", color="#233238",
                arrowprops=dict(arrowstyle="-|>", color="#233238", lw=1.2), zorder=7)

    fig.text(.07, .045,
             "Grouped from raster class codes; see decision_note.md for grouping and limitations.",
             fontsize=8, color="#68787a")
    fig.savefig(args.out / "map.png", dpi=220, facecolor=fig.get_facecolor())
    plt.close(fig)

    note = f"""# Decision note: Centre County land-cover map

## Method
The Centre County polygon was selected from `counties.geojson`, reprojected to the land-cover raster CRS ({raster_crs}), and used to clip the categorical raster. The map and `map_data.csv` summarize the valid raster cells inside the county. Areas use the raster cell area ({cell_area_km2*1e6:,.0f} m² per cell); percentages use all mapped cells as the denominator.

## Simplification
Raster values were grouped as follows: **Developed** = 21, 22, 23, 24; **Forest** = 41, 42, 43; **Water** = 11; **Other** = 31, 52, 71, 81, 82, 90, 95. These are commonly used NLCD-style class codes. Other intentionally combines barren, shrub/scrub, grassland, pasture/crops, and wetland classes; water is open water only. Any unexpected valid codes are included in Other.

## Interpretation and limits
This is a categorical overview, not a parcel or habitat map. The input raster has 30 m cells and does not expose a year or product citation in its metadata, so the map should not be treated as a dated/current land-cover estimate or as independently validated NLCD data. Mixed pixels and classification error are unavoidable; area figures are pixel-count estimates. County edges follow the supplied boundary and may differ slightly from other boundary vintages.
"""
    (args.out / "decision_note.md").write_text(note, encoding="utf-8")
    print(f"Wrote map.png, map_data.csv, decision_note.md; mapped {total:,} cells ({total*cell_area_km2:,.1f} km²)")

if __name__ == "__main__":
    main()
'''
open(os.path.join(work,'analysis.py'),'w').write(script)
print(len(script))
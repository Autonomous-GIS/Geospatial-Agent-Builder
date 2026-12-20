from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Build Maricopa tract-clipped road inventory from the supplied AZ GeoPackages.

Usage:
  python prepare_maricopa_roads.py --data-dir INPUT_DIR --output-dir OUTPUT_DIR
Requires geopandas, pandas, numpy, shapely, pyogrio. Source files are never modified.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
from shapely.geometry import MultiLineString


def line_parts(geom):
    if geom is None or geom.is_empty:
        return []
    if geom.geom_type == "LineString":
        return [geom]
    if geom.geom_type == "MultiLineString":
        return list(geom.geoms)
    if geom.geom_type == "GeometryCollection":
        return [part for child in geom.geoms for part in line_parts(child)]
    return []  # point-only contact is not line inventory


def build(data_dir: Path, output_dir: Path):
    road_path = data_dir / "roads_az.gpkg"
    tract_path = data_dir / "tracts_az.gpkg"
    roads = gpd.read_file(road_path, layer="roads", engine="pyogrio")
    tracts_all = gpd.read_file(tract_path, layer="tracts", engine="pyogrio")
    if roads.crs is None or tracts_all.crs is None:
        raise ValueError("Input CRS missing; do not guess or relabel it")
    if not tracts_all.geometry.is_valid.all() or not roads.geometry.is_valid.all():
        raise ValueError("Invalid input geometry found; review before processing")
    roads["SRC_ROWID"] = np.arange(1, len(roads) + 1, dtype=np.int64)
    tracts = tracts_all[(tracts_all["STATEFP"] == "04") &
                        (tracts_all["COUNTYFP"] == "013")].copy().reset_index(drop=True)
    if tracts.empty or tracts["GEOID"].duplicated().any():
        raise ValueError("Tract filter returned no tracts or duplicate GEOIDs")
    crs_out = "EPSG:26912"  # NAD83 / UTM zone 12N; metres, suitable for Maricopa County
    tracts_m = tracts.to_crs(crs_out)
    # Bounds only reduce candidates. The exact intersection is polygon-by-line below.
    xmin, ymin, xmax, ymax = tracts.total_bounds
    candidates = roads.cx[xmin:xmax, ymin:ymax].copy().to_crs(crs_out).reset_index(drop=True)
    pairs = gpd.sjoin(candidates,
                      tracts_m[["GEOID", "NAMELSAD", "geometry"]],
                      how="inner", predicate="intersects")
    li = pairs.index.to_numpy(dtype=np.int64)
    ri = pairs["index_right"].to_numpy(dtype=np.int64)
    clipped = shapely.intersection(candidates.geometry.array.take(li),
                                   tracts_m.geometry.array.take(ri))
    lengths = shapely.length(clipped)
    keep = (~shapely.is_empty(clipped)) & (lengths > 0)
    pairs = pairs.loc[keep].copy().reset_index(drop=True)
    clipped = clipped[keep]
    lengths = lengths[keep]
    geoms = []
    for geom in clipped:
        pieces = line_parts(geom)
        if not pieces:
            raise ValueError("Positive-length intersection did not contain linework")
        geoms.append(MultiLineString(pieces))
    inventory = gpd.GeoDataFrame({
        "GEOID": pairs["GEOID"].astype(str).to_numpy(),
        "NAMELSAD": pairs["NAMELSAD"].astype(str).to_numpy(),
        "SRC_ROWID": pairs["SRC_ROWID"].astype("int64").to_numpy(),
        "LINEARID": pairs["LINEARID"].to_numpy(),
        "FULLNAME": pairs["FULLNAME"].to_numpy(),
        "RTTYP": pairs["RTTYP"].to_numpy(),
        "ROAD_MTFCC": pairs["MTFCC"].to_numpy(),
        "state_code": pairs["state_code"].to_numpy(),
        "county_geoid": pairs["county_geoid"].to_numpy(),
        "length_m": np.asarray(lengths, dtype=float),
    }, geometry=geoms, crs=crs_out)
    summary = tracts_m.drop(columns="geometry")[["GEOID", "NAMELSAD", "ALAND", "AWATER"]].copy()
    summary["mapped_road_feature_tract_count"] = 0
    summary["unique_linearid_count"] = 0
    summary["mapped_road_length_km"] = 0.0
    for geoid, grp in inventory.groupby("GEOID", sort=False):
        idx = summary.index[summary.GEOID == geoid]
        summary.loc[idx, "mapped_road_feature_tract_count"] = len(grp)
        summary.loc[idx, "unique_linearid_count"] = grp.LINEARID.nunique(dropna=True)
        summary.loc[idx, "mapped_road_length_km"] = grp.length_m.sum() / 1000.0
    by_class = inventory.pivot_table(index="GEOID", columns="ROAD_MTFCC",
                                     values="length_m", aggfunc="sum", fill_value=0) / 1000.0
    by_class.columns = [f"length_km_{code}" for code in by_class.columns]
    summary = summary.set_index("GEOID").join(by_class, how="left").fillna(0).reset_index()
    summary["mapped_road_feature_tract_count"] = summary["mapped_road_feature_tract_count"].astype("int64")
    summary["unique_linearid_count"] = summary["unique_linearid_count"].astype("int64")

    output_dir.mkdir(parents=True, exist_ok=True)
    gpkg = output_dir / "maricopa_roads_by_tract.gpkg"
    csv = output_dir / "tract_road_inventory.csv"
    if gpkg.exists():
        gpkg.unlink()
    inventory.to_file(gpkg, layer="roads_by_tract", driver="GPKG", engine="pyogrio", index=False)
    tracts_m.to_file(gpkg, layer="tracts", driver="GPKG", engine="pyogrio", index=False, mode="a")
    summary.to_csv(csv, index=False)
    # Round-trip contract: exact layers, feature counts, CRS, geometry families, and CSV tract count.
    check_lines = gpd.read_file(gpkg, layer="roads_by_tract", engine="pyogrio")
    check_tracts = gpd.read_file(gpkg, layer="tracts", engine="pyogrio")
    check_csv = pd.read_csv(csv, dtype={"GEOID": str})
    assert len(check_lines) == len(inventory) and len(check_csv) == len(tracts)
    assert len(check_tracts) == len(tracts) and check_lines.crs.to_epsg() == 26912
    assert check_lines.geometry.notna().all() and (~check_lines.geometry.is_empty).all()
    assert check_lines.geom_type.eq("MultiLineString").all()
    assert np.isclose(check_lines.geometry.length.sum(), check_lines.length_m.sum(), rtol=1e-12)
    assert check_csv.GEOID.str.len().eq(11).all()
    print(f"Wrote {gpkg} ({len(check_lines):,} line/tract records; {len(check_tracts):,} tracts)")
    print(f"Wrote {csv}; total mapped line length {check_lines.length_m.sum()/1000:,.3f} km")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data-dir", type=Path, required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    a = p.parse_args()
    build(a.data_dir, a.output_dir)
'''
(ws/'prepare_maricopa_roads.py').write_text(script)
print('script', (ws/'prepare_maricopa_roads.py').stat().st_size)

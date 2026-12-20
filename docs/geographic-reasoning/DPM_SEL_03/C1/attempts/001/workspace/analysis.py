#!/usr/bin/env python3
"""Compare Centre County road selection by county code and mapped intersection.

Reads read-only inputs from AGENT_DATA_DIR and writes results.csv and
 decision_note.md to AGENT_WORKSPACE. Mapped selection returns whole source
features that intersect the county polygon; clipping is used only for the
within-county length diagnostic.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
TARGET_GEOID = "42027"  # Centre County, Pennsylvania
LENGTH_CRS = "EPSG:26918"  # NAD83 / UTM zone 18N; metres


def main():
    roads = gpd.read_file(DATA / "roads_pa.gpkg")
    counties = gpd.read_file(DATA / "counties.geojson")
    if roads.crs is None or counties.crs is None:
        raise ValueError("Both source layers must have a defined CRS")
    matches = counties.loc[counties["GEOID"].astype(str).eq(TARGET_GEOID)]
    if len(matches) != 1:
        raise ValueError(f"Expected one county with GEOID {TARGET_GEOID}; got {len(matches)}")
    county = matches.to_crs(roads.crs).geometry.iloc[0]

    # Attribute selection is exact equality on recorded county GEOID.
    code = roads["county_geoid"].astype("string").eq(TARGET_GEOID).to_numpy()
    # Mapped selection is whole source features touching/overlapping county,
    # including boundary-only contact. Keep positional rows unique.
    mapped_rows = np.asarray(roads.sindex.query(county, predicate="intersects"), dtype=int)
    mapped = np.zeros(len(roads), dtype=bool)
    mapped[mapped_rows] = True
    union_rows = np.flatnonzero(code | mapped)

    # Length diagnostics use a local projected CRS. Clip mapped/union features
    # to county for in-county length; no clipped geometries are exported.
    work = roads.iloc[union_rows].copy()
    projected = work.to_crs(LENGTH_CRS)
    # Intersect in the common source CRS so boundary topology is consistent
    # with the mapped-selection predicate, then project the clipped result
    # solely for length measurement.
    clipped_source = work.geometry.intersection(county)
    clipped_projected = gpd.GeoSeries(clipped_source, crs=roads.crs).to_crs(LENGTH_CRS)
    full_km = projected.geometry.length.to_numpy() / 1000.0
    inside_km = clipped_projected.length.to_numpy() / 1000.0

    # Exact WKB duplicates are flagged as a review diagnostic, not removed.
    wkb = work.geometry.to_wkb()
    group_sizes = wkb.map(wkb.value_counts()).astype(int).to_numpy()
    duplicate = group_sizes > 1
    repeated_copy = wkb.duplicated(keep="first").to_numpy()
    code_union = code[union_rows]
    mapped_union = mapped[union_rows]
    status = np.where(code_union & mapped_union, "both",
             np.where(code_union, "code_only", "mapped_only"))
    out = pd.DataFrame({
        "source_row": union_rows,  # zero-based position in source GeoPackage
        "LINEARID": work["LINEARID"].to_numpy(),
        "FULLNAME": work["FULLNAME"].to_numpy(),
        "RTTYP": work["RTTYP"].to_numpy(),
        "MTFCC": work["MTFCC"].to_numpy(),
        "county_geoid": work["county_geoid"].to_numpy(),
        "code_selected": code_union,
        "mapped_intersects": mapped_union,
        "comparison": status,
        "whole_feature_length_km": full_km,
        "in_county_clipped_length_km": inside_km,
        "exact_geometry_group_size": group_sizes,
        "exact_geometry_duplicate": duplicate,
        "exact_geometry_repeated_copy": repeated_copy,
    })
    OUT.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT / "results.csv", index=False, float_format="%.6f")

    n_code, n_map = int(code.sum()), int(mapped.sum())
    both = int((code & mapped).sum())
    code_only = int((code & ~mapped).sum())
    map_only = int((mapped & ~code).sum())
    disagreements = code_only + map_only
    # Summarize source rows, including potential duplicate geometries.
    mapped_mask = mapped_union
    positive_count = int((inside_km[mapped_mask] > 1e-9).sum())
    zero_inside = int((inside_km[mapped_mask] <= 1e-9).sum())
    code_full = float(full_km[code_union].sum())
    mapped_full = float(full_km[mapped_mask].sum())
    clipped_total = float(inside_km[mapped_mask].sum())
    code_clipped = float(inside_km[code_union].sum())
    repeated_rows = repeated_copy
    repeated_inside_km = float(inside_km[repeated_rows].sum())

    note = f"""# Centre County road-selection comparison

**Inputs and rules.** `roads_pa.gpkg` (EPSG:{roads.crs.to_epsg()}) compared with county GEOID {TARGET_GEOID} in `counties.geojson`. Code selection is exact `county_geoid == {TARGET_GEOID}`. Mapped selection is whole road features satisfying `intersects` (boundary touches included); it does not clip geometries. Counts are source feature rows.

| Result | Features |
|---|---:|
| Recorded county code | {n_code:,} |
| Mapped intersection | {n_map:,} |
| Selected by both | {both:,} |
| Code only | {code_only:,} |
| Mapped only | {map_only:,} |
| Total disagreement (symmetric difference) | {disagreements:,} |

The two rules disagree on {disagreements:,} of the union ({code_only:,} code-only and {map_only:,} mapped-only). In projected {LENGTH_CRS} (metres), whole-feature length totals are {code_full:,.2f} km for code-selected records and {mapped_full:,.2f} km for mapped-intersecting records. Clipping mapped-selected lines to the county gives {clipped_total:,.2f} km; {positive_count:,} intersecting records have positive in-county length and {zero_inside:,} only touch at zero length. Code-selected clipped length is {code_clipped:,.2f} km.

**Recommendation.** For county length reporting, select linework by mapped county intersection, clip it to the county polygon, then measure in a suitable projected CRS; do not sum whole feature lengths, since intersecting roads can extend outside the county. Treat the clipped {clipped_total:,.2f} km as a raw feature-length total, not necessarily unique centerline mileage: {int(duplicate.sum()):,} records belong to exact-WKB duplicate groups; {int(repeated_rows.sum()):,} are repeated copies ({int((repeated_rows & mapped_mask).sum()):,} mapped-selected), contributing {repeated_inside_km:,.2f} km from repeated copies in the mapped clipping total. Review/deduplicate coincident linework according to the source's road-network semantics before publishing a unique-road mileage. `results.csv` contains one row per feature in either selection, flags, disagreement class, and length/duplicate diagnostics. `analysis.py` reproduces these outputs.
"""
    (OUT / "decision_note.md").write_text(note, encoding="utf-8")
    print(f"wrote {OUT / 'results.csv'} ({len(out)} rows), {OUT / 'decision_note.md'}")
    print(f"counts code={n_code} mapped={n_map} both={both} code_only={code_only} mapped_only={map_only}; words={len(note.split())}")


if __name__ == "__main__":
    main()

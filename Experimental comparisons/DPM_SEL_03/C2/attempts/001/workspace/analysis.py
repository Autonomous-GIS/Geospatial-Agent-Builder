#!/usr/bin/env python3
"""Compare recorded county-code and mapped-intersection road selections."""
from __future__ import annotations
import os
from pathlib import Path
import numpy as np
import geopandas as gpd
import pandas as pd

DATA_DIR = Path(os.environ["AGENT_DATA_DIR"])
WORKSPACE = Path(os.environ["AGENT_WORKSPACE"])
ROADS_PATH = DATA_DIR / "roads_pa.gpkg"
COUNTIES_PATH = DATA_DIR / "counties.geojson"
TARGET_GEOID = "42027"  # Centre County, Pennsylvania
LENGTH_CRS = "EPSG:26918"  # UTM zone 18N; meters, suitable for this locality


def main() -> None:
    roads = gpd.read_file(ROADS_PATH, layer="roads")
    counties = gpd.read_file(COUNTIES_PATH)
    if roads.crs is None or counties.crs is None:
        raise ValueError("Both input layers must have established CRS metadata")
    target_rows = counties.loc[counties["GEOID"].astype(str).eq(TARGET_GEOID)]
    if len(target_rows) != 1:
        raise ValueError(f"Expected one county GEOID {TARGET_GEOID}; found {len(target_rows)}")
    if target_rows.geometry.isna().any() or target_rows.geometry.is_empty.any() or (~target_rows.geometry.is_valid).any():
        raise ValueError("Target county geometry is missing, empty, or invalid")
    if roads.geometry.isna().any() or roads.geometry.is_empty.any() or (~roads.geometry.is_valid).any():
        raise ValueError("Road layer contains missing, empty, or invalid geometries; resolve before selection")
    if roads["LINEARID"].isna().any():
        raise ValueError("LINEARID contains nulls; cannot report source features reliably")

    # Spatial intersection is evaluated in the source CRS. It means any 2-D
    # contact (interior crossing or boundary touch), not positive in-county length.
    target_source = target_rows.to_crs(roads.crs).geometry.iloc[0]
    hit_positions = roads.sindex.query(target_source, predicate="intersects")
    mapped = np.zeros(len(roads), dtype=bool)
    mapped[np.asarray(hit_positions, dtype=int)] = True
    coded = roads["county_geoid"].astype("string").eq(TARGET_GEOID).fillna(False).to_numpy()
    selected = coded | mapped
    pos = np.flatnonzero(selected)

    # Clip in the common source CRS so selection and clipping use the same
    # mapped boundary representation. Then project the clipped line portions
    # (and full features, for comparison) to a local metric CRS for length.
    local_roads = roads.iloc[pos].to_crs(LENGTH_CRS)
    mapped_sel = mapped[pos]
    clipped_length_m = np.zeros(len(pos), dtype=float)
    if mapped_sel.any():
        mapped_out_pos = np.flatnonzero(mapped_sel)
        clipped_source = roads.geometry.iloc[pos[mapped_out_pos]].intersection(target_source)
        clipped_local = gpd.GeoSeries(clipped_source.array, crs=roads.crs).to_crs(LENGTH_CRS)
        clipped_length_m[mapped_out_pos] = clipped_local.length.to_numpy()
    full_length_m = local_roads.geometry.length.to_numpy()
    coded_sel = coded[pos]
    statuses = np.select(
        [coded_sel & mapped_sel, coded_sel & ~mapped_sel, ~coded_sel & mapped_sel],
        ["both", "recorded_code_only", "mapped_intersection_only"],
        default="ERROR",
    )
    if (statuses == "ERROR").any():
        raise AssertionError("Union selection has an unclassified record")

    # Source-row number is a reproducible key for this input ordering; LINEARID
    # is also included but is not assumed globally unique in the full source.
    out = pd.DataFrame({
        "source_row": pos,
        "LINEARID": roads.iloc[pos]["LINEARID"].to_numpy(),
        "FULLNAME": roads.iloc[pos]["FULLNAME"].to_numpy(),
        "MTFCC": roads.iloc[pos]["MTFCC"].to_numpy(),
        "RTTYP": roads.iloc[pos]["RTTYP"].to_numpy(),
        "state_code": roads.iloc[pos]["state_code"].to_numpy(),
        "county_geoid": roads.iloc[pos]["county_geoid"].to_numpy(),
        "recorded_county_match": coded_sel,
        "mapped_intersects_county": mapped_sel,
        "comparison": statuses,
        "full_feature_length_m": full_length_m,
        "county_clipped_length_m": clipped_length_m,
        "positive_county_length": clipped_length_m > 0,
    })
    if out["source_row"].duplicated().any() or out["LINEARID"].duplicated().any():
        raise AssertionError("Selected source rows or LINEARIDs are unexpectedly duplicated")
    if not np.array_equal(out["recorded_county_match"].to_numpy(dtype=bool), out["county_geoid"].astype("string").eq(TARGET_GEOID).to_numpy(dtype=bool)):
        raise AssertionError("Recorded-code selection flag does not match source county_geoid")
    if not np.allclose(out["county_clipped_length_m"].to_numpy(), clipped_length_m):
        raise AssertionError("Clipped lengths changed unexpectedly")

    result_path = WORKSPACE / "results.csv"
    out.to_csv(result_path, index=False, float_format="%.6f")
    # Reopen the delivered table and validate output counts, keys, and flags.
    saved = pd.read_csv(result_path, dtype={"county_geoid": "string"})
    if len(saved) != len(out) or saved["source_row"].duplicated().any() or saved["LINEARID"].duplicated().any():
        raise AssertionError("Saved CSV row count or keys failed validation")
    if not (saved["recorded_county_match"] == saved["county_geoid"].eq(TARGET_GEOID)).all():
        raise AssertionError("Saved CSV recorded-code flags failed validation")
    summary = out["comparison"].value_counts().to_dict()
    print(f"source rows={len(roads)}; coded={int(coded.sum())}; mapped_intersects={int(mapped.sum())}; "
          f"both={summary.get('both', 0)}; code_only={summary.get('recorded_code_only', 0)}; "
          f"mapped_only={summary.get('mapped_intersection_only', 0)}; union={len(out)}")
    print(f"positive-length mapped features={int((mapped_sel & (clipped_length_m > 0)).sum())}; "
          f"clipped_km={clipped_length_m.sum()/1000:.6f}; "
          f"full-feature-km(mapped)={full_length_m[mapped_sel].sum()/1000:.6f}")


if __name__ == "__main__":
    main()

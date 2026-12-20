#!/usr/bin/env python3
"""Matched tract vs external-ring mapped-road concentration analysis for King County, WA."""
from pathlib import Path
import os, json
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
from scipy.stats import pearsonr, spearmanr

DATA = Path(os.environ.get("AGENT_DATA_DIR", "input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
TRACT_FILE = DATA / "tracts_wa.gpkg"
ROAD_FILE = DATA / "roads_wa.gpkg"
ACS_FILE = DATA / "acs_wa.csv"
TARGET_CRS = "EPSG:32610"  # UTM zone 10N; metric units and suitable for King County
RADII_M = (500, 1000, 2000)

def clean_geoid(v):
    if pd.isna(v): return None
    try: return str(int(float(v))).zfill(11)
    except (ValueError, TypeError, OverflowError): return str(v).strip().zfill(11)

def corr(x, y, fn):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if len(x) < 3 or np.std(x) == 0 or np.std(y) == 0: return np.nan, np.nan
    r = fn(x, y)
    return float(r.statistic), float(r.pvalue)

def road_length_in(region, road_geoms, road_sindex):
    """Sum exact line length inside one polygonal support, with spatial-index candidates."""
    idx = road_sindex.query(region)
    total = 0.0
    for i in idx:
        g = road_geoms[int(i)]
        if g is not None and not g.is_empty:
            total += g.intersection(region).length
    return total

def main():
    # Restrict to King County tracts first; road bbox includes neighboring jurisdictions
    # so external rings are not artificially cut off at the county boundary.
    all_t = gpd.read_file(TRACT_FILE, layer="tracts")
    king = all_t.loc[(all_t["STATEFP"].astype(str).str.zfill(2) == "53") &
                     (all_t["COUNTYFP"].astype(str).str.zfill(3) == "033")].copy()
    if king.empty: raise RuntimeError("No King County tracts found (state 53, county 033).")
    king["GEOID"] = king["GEOID"].map(clean_geoid)
    king = king.to_crs(TARGET_CRS).reset_index(drop=True)
    # Read nearby Washington roads including roads across county boundaries. A 0.06-degree
    # source-CRS margin exceeds 2 km at this latitude; the exact supports are metric below.
    b = all_t.loc[(all_t["STATEFP"].astype(str).str.zfill(2)=="53") &
                  (all_t["COUNTYFP"].astype(str).str.zfill(3)=="033")].total_bounds
    bbox = (b[0]-0.06, b[1]-0.06, b[2]+0.06, b[3]+0.06)
    roads = gpd.read_file(ROAD_FILE, layer="roads", bbox=bbox, columns=["LINEARID", "geometry"])
    if roads.empty: raise RuntimeError("No road lines read in King County neighborhood extent.")
    roads = roads.to_crs(TARGET_CRS)
    n_road_features_bbox = len(roads)
    invalid_roads = int((~roads.geometry.is_valid).sum())
    roads = roads.loc[roads.geometry.notna() & ~roads.geometry.is_empty &
                      roads.geom_type.isin(["LineString", "MultiLineString"])].reset_index(drop=True)
    # Exact coincident centerline geometries are redundant for a length-density measure.
    # Canonicalization also identifies reversed-coordinate copies; do not dissolve partial overlaps.
    geom_keys = roads.geometry.map(lambda g: shapely.to_wkb(shapely.normalize(g)))
    exact_duplicates_removed = int(geom_keys.duplicated().sum())
    roads = roads.loc[~geom_keys.duplicated()].reset_index(drop=True)
    road_geoms = roads.geometry.to_list()
    sidx = roads.sindex

    # ACS poverty estimate: population below poverty / poverty universe.
    acs = pd.read_csv(ACS_FILE, dtype={"GEOID": "string"})
    acs["GEOID"] = acs["GEOID"].map(clean_geoid)
    for c in ("poverty_universe_est", "below_poverty_est"):
        acs[c] = pd.to_numeric(acs[c], errors="coerce")
    # A duplicate GEOID would make one-to-many matching ambiguous; retain only unique ACS rows.
    dup = acs["GEOID"].duplicated(keep=False)
    if dup.any():
        raise RuntimeError(f"ACS has {int(dup.sum())} records with duplicate GEOIDs.")
    king = king.merge(acs[["GEOID", "poverty_universe_est", "below_poverty_est"]],
                      on="GEOID", how="left", validate="one_to_one")
    valid = (king["poverty_universe_est"].notna() &
             (king["poverty_universe_est"] > 0) & king["below_poverty_est"].notna() &
             (king["below_poverty_est"] >= 0) &
             (king["below_poverty_est"] <= king["poverty_universe_est"]))
    king["poverty_rate"] = np.where(valid, king["below_poverty_est"] /
                                    king["poverty_universe_est"], np.nan)
    # Compute all road exposure measures then use the same complete poverty-matched tracts.
    within, rings = [], {r: [] for r in RADII_M}
    tract_area = king.geometry.area.to_numpy()
    for j, tract in enumerate(king.geometry):
        within.append(road_length_in(tract, road_geoms, sidx) / tract_area[j])
        for r in RADII_M:
            ring = tract.buffer(r).difference(tract)
            rings[r].append(road_length_in(ring, road_geoms, sidx) / ring.area)
    # Convert m/m² to km/km² (same numeric scale); make output units explicit.
    king["within_roads_km_per_km2"] = np.asarray(within) * 1000
    for r in RADII_M:
        king[f"ring_{r}m_roads_km_per_km2"] = np.asarray(rings[r]) * 1000

    king["tract_area_km2"] = king.geometry.area / 1e6
    matched = king.loc[valid].copy()
    small_area_cutoff = float(matched["tract_area_km2"].quantile(0.05))
    samples = [("all_valid_tracts", matched),
               ("exclude_smallest_5pct_area", matched.loc[matched["tract_area_km2"] > small_area_cutoff])]
    metric_names = [("within_tract", "within_roads_km_per_km2", 0)] + [
        (f"external_ring_{r}m", f"ring_{r}m_roads_km_per_km2", r) for r in RADII_M]
    rows = []
    for sample_name, sample in samples:
      for name, col, radius in metric_names:
        poverty = sample["poverty_rate"].to_numpy()
        x = sample[col].to_numpy()
        pr, pp = corr(poverty, x, pearsonr)
        sr, sp = corr(poverty, x, spearmanr)
        rows.append({
            "sample_filter": sample_name,
            "area_cutoff_km2_if_filtered": small_area_cutoff if sample_name != "all_valid_tracts" else np.nan,
            "support": name,
            "neighborhood_radius_m": radius if radius else np.nan,
            "n_matched_tracts": len(sample),
            "king_county_tracts": len(king),
            "tracts_excluded_invalid_or_missing_poverty": int((~valid).sum()),
            "poverty_rate_mean": float(poverty.mean()) if len(poverty) else np.nan,
            "road_concentration_mean_km_per_km2": float(x.mean()) if len(x) else np.nan,
            "road_concentration_median_km_per_km2": float(np.median(x)) if len(x) else np.nan,
            "pearson_r": pr, "pearson_p_descriptive_only": pp,
            "spearman_rho": sr, "spearman_p_descriptive_only": sp,
            "correlation_scope":"descriptive; tract-level spatial dependence not modeled",
            "road_measure":"unique mapped centerline geometry length per polygon area; exact coincident geometries removed; external rings exclude focal tract"
        })
    results = pd.DataFrame(rows)
    results.to_csv(OUT / "results.csv", index=False, float_format="%.8g")
    # Save matched tract-level inputs and derived measures to support audit/reuse.
    audit_cols = ["GEOID", "tract_area_km2", "poverty_universe_est", "below_poverty_est", "poverty_rate",
                  "within_roads_km_per_km2"] + [f"ring_{r}m_roads_km_per_km2" for r in RADII_M]
    matched[audit_cols].to_csv(OUT / "tract_measures.csv", index=False, float_format="%.8g")
    audit = {
        "king_county_tracts": int(len(king)), "matched_valid_poverty_tracts": int(len(matched)),
        "unmatched_or_invalid_poverty_tracts": int((~valid).sum()),
        "poverty_nonpositive_universe_tracts": int((king["poverty_universe_est"].notna() & (king["poverty_universe_est"] <= 0)).sum()),
        "smallest_5pct_area_cutoff_km2": small_area_cutoff,
        "matched_tracts_excluded_in_small_area_robustness": int((matched["tract_area_km2"] <= small_area_cutoff).sum()),
        "tract_area_km2_quantiles": {str(q): float(matched["tract_area_km2"].quantile(q)) for q in [0, .01, .05, .5, .95, 1]},
        "nearby_road_features_in_bbox_before_deduplication": int(n_road_features_bbox),
        "nearby_unique_road_geometries_used": int(len(roads)),
        "exact_coincident_road_geometries_removed": int(exact_duplicates_removed),
        "invalid_road_geometries_in_bbox": int(invalid_roads),
        "crs_for_measurement": TARGET_CRS, "tracts_invalid_geometry": int((~king.geometry.is_valid).sum()),
        "duplicate_LINEARID_remaining_after_geometry_deduplication": int(roads["LINEARID"].duplicated().sum()) if "LINEARID" in roads else None,
        "road_data_bbox_source_crs": [float(v) for v in bbox],
        "source_vintages": "not provided in assigned files"
    }
    with open(OUT / "analysis_validation.json", "w") as f: json.dump(audit, f, indent=2)
    print(json.dumps(audit, indent=2))
    print(results.to_string(index=False))

if __name__ == "__main__": main()

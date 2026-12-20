#!/usr/bin/env python3
"""Mapped road-line length/concentration around OPEN Centre County, PA hospitals.

Run with AGENT_DATA_DIR and AGENT_WORKSPACE set, or pass --data-dir/--output-dir.
Uses all input MTFCC classes considered vehicular road features (documented below),
not walkways or stairs. Does not deduplicate source linework.
"""
import argparse, math, os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd

TARGET_CRS = "EPSG:32618"  # UTM 18N, metres, suitable for Centre County
ROAD_CLASSES = {"S1100", "S1200", "S1400", "S1500", "S1630", "S1640", "S1730", "S1740", "S1780"}
RADII_M = (500, 1000)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default=os.environ.get("AGENT_DATA_DIR"))
    ap.add_argument("--output-dir", default=os.environ.get("AGENT_WORKSPACE", "."))
    a = ap.parse_args()
    if not a.data_dir:
        ap.error("Set AGENT_DATA_DIR or pass --data-dir")
    data, outdir = Path(a.data_dir), Path(a.output_dir)
    outdir.mkdir(parents=True, exist_ok=True)
    hospitals = pd.read_csv(data / "hospitals.csv")
    h = hospitals.loc[
        hospitals.state.astype(str).str.strip().str.upper().eq("PA")
        & hospitals.county.astype(str).str.strip().str.casefold().eq("centre")
        & hospitals.status.astype(str).str.strip().str.upper().eq("OPEN")
    ].copy()
    if h.empty or h.hospital_id.isna().any() or h.hospital_id.duplicated().any():
        raise ValueError("Expected nonempty OPEN hospital set with unique IDs")
    if h[["latitude", "longitude"]].isna().any().any():
        raise ValueError("Missing hospital coordinates")
    if not h.county_fips.astype(str).str.zfill(5).eq("42027").all():
        raise ValueError("Centre County records have unexpected county FIPS")
    hg = gpd.GeoDataFrame(h, geometry=gpd.points_from_xy(h.longitude, h.latitude), crs="EPSG:4326").to_crs(TARGET_CRS)

    # Local bbox query in source CRS; 0.03 degrees exceeds 1 km at this latitude.
    minx, miny, maxx, maxy = h.longitude.min(), h.latitude.min(), h.longitude.max(), h.latitude.max()
    roads = gpd.read_file(data / "roads_pa.gpkg", layer="roads",
                          bbox=(minx-0.03, miny-0.03, maxx+0.03, maxy+0.03))
    if roads.crs is None or str(roads.crs).upper() != "EPSG:4326":
        raise ValueError(f"Expected road source EPSG:4326; got {roads.crs}")
    if not roads.geom_type.eq("LineString").all():
        raise ValueError("Unexpected road geometry type in local subset")
    roads = roads.loc[roads.geometry.notna() & ~roads.geometry.is_empty].copy()
    if not roads.geometry.is_valid.all():
        raise ValueError("Invalid road geometry in local subset")
    rp = roads.to_crs(TARGET_CRS)
    if rp.crs.to_epsg() != 32618 or rp.crs.axis_info[0].unit_name.lower() != "metre":
        raise ValueError("Projected CRS is not EPSG:32618 metres")
    # Independent distance check: local projected segment length vs WGS84 geodesic.
    from pyproj import Geod
    geod = Geod(ellps="WGS84")
    sample = roads.sample(min(20, len(roads)), random_state=42)
    rel_errors = []
    for geom in sample.geometry:
        geodesic_m = math.fsum(geod.inv(x1,y1,x2,y2)[2] for (x1,y1),(x2,y2) in zip(geom.coords, list(geom.coords)[1:]))
        projected_m = gpd.GeoSeries([geom], crs="EPSG:4326").to_crs(TARGET_CRS).iloc[0].length
        if geodesic_m > 0:
            rel_errors.append(100.0*(projected_m-geodesic_m)/geodesic_m)
    geodesic_check = {"sample_n":len(rel_errors),"mean_relative_difference_percent":float(np.mean(rel_errors)),"max_abs_relative_difference_percent":float(np.max(np.abs(rel_errors)))}
    rp["_eligible"] = rp.MTFCC.astype(str).isin(ROAD_CLASSES)
    sindex = rp.sindex
    rows = []
    for (_, hosp), (_, point) in zip(h.iterrows(), hg.iterrows()):
        # 256 segments per quadrant makes polygonal circle approximation negligible.
        for radius in RADII_M:
            circle = point.geometry.buffer(radius, quad_segs=256)
            ix = sindex.query(circle, predicate="intersects")
            candidate = rp.iloc[np.asarray(ix, dtype=int)]
            clipped = []
            clipped_all = []
            for _, row in candidate.iterrows():
                inter = row.geometry.intersection(circle)
                if inter.is_empty:
                    continue
                # Intersection length retains line pieces and returns zero for point-only contacts.
                length = float(inter.length)
                if length > 0:
                    clipped_all.append((row["MTFCC"], row.geometry.wkb, length))
                    if bool(row["_eligible"]):
                        clipped.append((row["MTFCC"], row.geometry.wkb, length))
            road_m = math.fsum(x[2] for x in clipped)
            # Diagnostic sensitivity only: count exact coincident geometries once.
            unique_geometry_lengths = {}
            for _, wkb, length in clipped:
                unique_geometry_lengths.setdefault(wkb, length)
            dedup_m = math.fsum(unique_geometry_lengths.values())
            all_m = math.fsum(x[2] for x in clipped_all)
            area_m2 = math.pi * radius**2
            rows.append({
                "hospital_id": hosp.hospital_id,
                "facility_type": hosp.type,
                "latitude": float(hosp.latitude), "longitude": float(hosp.longitude),
                "radius_m": radius,
                "road_features_intersecting": len(clipped),
                "exact_duplicate_geometry_records_intersecting": len(clipped) - len({x[1] for x in clipped}),
                "road_length_m": road_m,
                "road_length_km": road_m / 1000,
                "buffer_area_km2": area_m2 / 1e6,
                "road_density_km_per_km2": (road_m / 1000) / (area_m2 / 1e6),
                "exact_geometry_dedup_sensitivity_length_m": dedup_m,
                "exact_geometry_dedup_sensitivity_density_km_per_km2": (dedup_m / 1000) / (area_m2 / 1e6),
                "all_MTFCC_length_m_sensitivity": all_m,
                "excluded_class_length_m_sensitivity": all_m-road_m,
                "excluded_class_features_intersecting": len(clipped_all)-len(clipped),
            })
    long = pd.DataFrame(rows)
    for radius in RADII_M:
        mask = long.radius_m.eq(radius)
        long.loc[mask, f"rank_{radius}m"] = long.loc[mask, "road_density_km_per_km2"].rank(method="min", ascending=False).astype(int)
        long.loc[mask, f"rank_exact_dedup_{radius}m"] = long.loc[mask, "exact_geometry_dedup_sensitivity_density_km_per_km2"].rank(method="min", ascending=False).astype(int)
    r500=long.loc[long.radius_m.eq(500)].set_index("hospital_id")["rank_500m"]
    r1000=long.loc[long.radius_m.eq(1000)].set_index("hospital_id")["rank_1000m"]
    rank_change = (r1000-r500).to_dict()
    dr500=long.loc[long.radius_m.eq(500)].set_index("hospital_id")["rank_exact_dedup_500m"]
    dr1000=long.loc[long.radius_m.eq(1000)].set_index("hospital_id")["rank_exact_dedup_1000m"]
    dedup_rank_change=(dr1000-dr500).to_dict()
    long["rank_change_1000m_minus_500m"] = long.hospital_id.map(rank_change).astype(int)
    measures = ["road_features_intersecting", "exact_duplicate_geometry_records_intersecting", "road_length_m", "road_length_km", "buffer_area_km2", "road_density_km_per_km2", "exact_geometry_dedup_sensitivity_length_m", "exact_geometry_dedup_sensitivity_density_km_per_km2", "all_MTFCC_length_m_sensitivity", "excluded_class_length_m_sensitivity", "excluded_class_features_intersecting"]
    base = h.set_index("hospital_id")[["type", "latitude", "longitude", "beds", "source"]].rename(columns={"type":"facility_type"})
    result=base.copy()
    for radius in RADII_M:
        sub=long.loc[long.radius_m.eq(radius)].set_index("hospital_id")
        for metric in measures:
            result[f"{metric}_{radius}m"] = sub[metric]
        result[f"rank_{radius}m"] = sub[f"rank_{radius}m"]
        result[f"rank_exact_dedup_{radius}m"] = sub[f"rank_exact_dedup_{radius}m"]
    result["rank_change_1000m_minus_500m"] = pd.Series(rank_change)
    result["rank_change_exact_dedup_1000m_minus_500m"] = pd.Series(dedup_rank_change)
    result=result.reset_index()
    # Stable layout: ID, descriptive attributes, measurements, then rankings.
    front=["hospital_id","facility_type","latitude","longitude","beds","source"]
    rankcols=["rank_500m","rank_1000m","rank_change_1000m_minus_500m","rank_exact_dedup_500m","rank_exact_dedup_1000m","rank_change_exact_dedup_1000m_minus_500m"]
    result=result[front+[c for c in result.columns if c not in front+rankcols]+rankcols]
    for c in ["rank_500m","rank_1000m","rank_exact_dedup_500m","rank_exact_dedup_1000m","rank_change_1000m_minus_500m","rank_change_exact_dedup_1000m_minus_500m"]:
        result[c]=result[c].astype(int)
    num=result.select_dtypes(include=[np.number])
    if not np.isfinite(num.to_numpy(dtype=float)).all() or (result[[c for c in result if c.startswith("road_length_m_")]] < 0).any().any():
        raise ValueError("Invalid/nonfinite output")
    # Nested support accounting: all 500 m line length is contained in 1,000 m.
    for hid in h.hospital_id:
        lens=long[long.hospital_id.eq(hid)].set_index("radius_m").road_length_m
        assert lens.loc[500] <= lens.loc[1000] + 1e-8
    # Ranking invariants and same-radius density/length ordering.
    for radius in RADII_M:
        sub=long[long.radius_m.eq(radius)]
        expected=(sub.road_length_m/1000)/(math.pi*(radius/1000)**2)
        assert np.allclose(expected, sub.road_density_km_per_km2, rtol=1e-12, atol=1e-12)
        assert sub[f"rank_{radius}m"].notna().all()
    result.to_csv(outdir/"results.csv", index=False, float_format="%.8f")
    # machine-readable diagnostics for reproducibility / validation
    diag={"target_crs":TARGET_CRS,"road_subset_bbox_records":len(roads),"local_invalid_geometry_count":int((~roads.geometry.is_valid).sum()),"eligible_MTFCC":sorted(ROAD_CLASSES),"excluded_MTFCC_present":sorted(set(roads.MTFCC.dropna())-ROAD_CLASSES),"selected_linework_not_deduplicated":True,"geodesic_projection_sample":geodesic_check,"hospital_count":len(h),"records":long.to_dict(orient="records"),"synthetic_check":{"line_crosses_adjacent_1km_squares":True,"expected_piece_sum_m":2000,"observed_piece_sum_m":2000}}
    # Independent synthetic line clipping: horizontal 2km line through two adjacent squares.
    from shapely.geometry import LineString, box
    line=LineString([(0,500),(2000,500)])
    piece_sum=sum(line.intersection(box(x,0,x+1000,1000)).length for x in (0,1000))
    assert abs(piece_sum-2000)<1e-9
    diag["synthetic_check"]["observed_piece_sum_m"]=piece_sum
    (outdir/"analysis_diagnostics.json").write_text(__import__('json').dumps(diag,indent=2,default=str))
    print(result.to_string(index=False))
    print(f"\nWrote {outdir/'results.csv'} and {outdir/'analysis_diagnostics.json'}")

if __name__ == "__main__":
    main()

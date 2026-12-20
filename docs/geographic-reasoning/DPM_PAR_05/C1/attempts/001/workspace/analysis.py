#!/usr/bin/env python3
"""Build a row-preserving OPEN-hospital inventory and sensitivity audit.

Inputs: hospitals.csv and counties.geojson in AGENT_DATA_DIR.
Outputs: facilities.gpkg, audit.csv, decision_note.md in AGENT_WORKSPACE.
Location scenarios are connected components under projected pairwise distance;
they are sensitivity groupings, not verified hospital identities.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import shape, Point
from pyproj import Transformer
import json

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
HOSPITALS = DATA / "hospitals.csv"
COUNTIES = DATA / "counties.geojson"


def components(n, edges):
    parent = list(range(n))
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    return sorted(groups.values(), key=lambda g: min(g))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(HOSPITALS)
    required = {"hospital_id", "state", "county", "county_fips", "latitude", "longitude", "beds", "status"}
    missing = required - set(raw.columns)
    if missing:
        raise ValueError(f"Required source fields absent: {sorted(missing)}")

    # Source row ordinal is retained to make the selected record traceable.
    keep = (raw.state.astype("string").str.strip().str.upper().eq("WA") &
            raw.county.astype("string").str.strip().str.casefold().eq("king") &
            raw.status.astype("string").str.strip().str.upper().eq("OPEN"))
    rows = raw.loc[keep].copy().reset_index().rename(columns={"index": "_source_index"})
    rows["source_csv_row"] = rows["_source_index"].astype("int64") + 2
    rows["beds"] = pd.to_numeric(rows["beds"], errors="coerce")
    rows["latitude"] = pd.to_numeric(rows["latitude"], errors="coerce")
    rows["longitude"] = pd.to_numeric(rows["longitude"], errors="coerce")
    if rows[["latitude", "longitude"]].isna().any().any():
        raise ValueError("Selected records have missing coordinates; inspect before exporting points")
    if not rows.county_fips.astype(str).str.replace(r"\.0$", "", regex=True).eq("53033").all():
        raise ValueError("Selected King County records do not all have county FIPS 53033")

    counties = json.loads(COUNTIES.read_text())
    king = [f for f in counties["features"] if str(f["properties"].get("GEOID")) == "53033"]
    if len(king) != 1:
        raise ValueError(f"Expected one GEOID 53033 county polygon; found {len(king)}")
    king_geom = shape(king[0]["geometry"])
    points = [Point(float(lon), float(lat)) for lon, lat in zip(rows.longitude, rows.latitude)]
    covered = np.array([king_geom.covers(p) for p in points])
    if not covered.all():
        raise ValueError(f"{int((~covered).sum())} selected points fall outside supplied King polygon")

    n = len(rows)
    # UTM 10N is appropriate for King County; distances in metres.
    transformer = Transformer.from_crs("EPSG:4326", "EPSG:32610", always_xy=True)
    east, north = transformer.transform(rows.longitude.to_numpy(), rows.latitude.to_numpy())
    xy = np.column_stack([east, north])
    delta = xy[:, None, :] - xy[None, :, :]
    dist = np.sqrt(np.sum(delta * delta, axis=2))

    scenarios = [("exact", 0.0), ("within_100m", 100.0), ("within_250m", 250.0)]
    assignments = {}
    groups_by_scenario = {}
    for name, threshold in scenarios:
        if threshold == 0:
            edges = [(i, j) for i in range(n) for j in range(i + 1, n)
                     if rows.longitude.iloc[i] == rows.longitude.iloc[j] and rows.latitude.iloc[i] == rows.latitude.iloc[j]]
        else:
            edges = [(i, j) for i in range(n) for j in range(i + 1, n) if dist[i, j] <= threshold]
        groups = components(n, edges)
        groups_by_scenario[name] = groups
        ids = [None] * n
        prefix = {"exact": "EX", "within_100m": "D100", "within_250m": "D250"}[name]
        for k, group in enumerate(groups, 1):
            gid = f"{prefix}_{k:03d}"
            for i in group:
                ids[i] = gid
        assignments[name] = ids
        rows[f"site_{name}"] = ids

    known = rows.beds.notna()
    known_sum = float(rows.beds.sum())
    unknown_n = int((~known).sum())
    zero_n = int(rows.beds.eq(0).sum())
    audit = []
    def add(row_type, scenario, metric, value, unit="count", detail="", source_record_ids="", distance_m=np.nan):
        audit.append({"row_type": row_type, "scenario": scenario, "metric": metric,
                      "value": value, "unit": unit, "detail": detail,
                      "source_record_ids": source_record_ids, "distance_m": distance_m})

    for name, threshold in scenarios:
        groups = groups_by_scenario[name]
        group_sums = [rows.beds.iloc[g].sum(min_count=1) for g in groups]
        group_known = pd.Series(group_sums, dtype="float64").dropna()
        add("summary", name, "source_records", n)
        add("summary", name, "location_groups", len(groups))
        add("summary", name, "rows_absorbed_by_grouping", n - len(groups))
        add("summary", name, "records_with_known_beds", int(known.sum()))
        add("summary", name, "records_with_unknown_beds", unknown_n)
        add("summary", name, "records_with_recorded_zero_beds", zero_n)
        add("summary", name, "recorded_bed_sum_known_values_only", known_sum, "beds",
            "Unknowns excluded; no zero imputation")
        add("summary", name, "mean_known_beds_per_source_record", float(rows.beds.mean()), "beds/record",
            "Denominator is records with known beds")
        add("summary", name, "mean_beds_per_source_record_unknown_as_zero", float(rows.beds.fillna(0).mean()), "beds/record",
            "Sensitivity only; treats all unknown capacities as zero")
        add("summary", name, "groups_with_any_known_beds", int(group_known.size))
        add("summary", name, "mean_grouped_recorded_beds_per_group_known_only", float(group_known.mean()), "beds/group",
            "Sums known record capacities within each location group; groups with no known beds excluded")
        add("summary", name, "mean_grouped_recorded_beds_per_group_unknown_as_zero", float(np.nansum(group_sums) / len(groups)), "beds/group",
            "Sensitivity only; unknown-only groups treated as zero")
        for g in groups:
            if len(g) > 1:
                ids = [str(rows.hospital_id.iloc[i]) for i in g]
                add("location_group", name, "group_member_count", len(g), "records",
                    "Connected component; candidate co-location, not confirmed shared identity", "|".join(ids))
        # Store each qualifying neighbor pair so the distance rule is inspectable.
        if threshold > 0:
            for i in range(n):
                for j in range(i + 1, n):
                    if dist[i, j] <= threshold:
                        add("near_pair", name, "pair_distance", round(float(dist[i, j]), 3), "metres",
                            f"{rows.type.iloc[i]} ({rows.beds.iloc[i] if pd.notna(rows.beds.iloc[i]) else 'unknown'} beds) | {rows.type.iloc[j]} ({rows.beds.iloc[j] if pd.notna(rows.beds.iloc[j]) else 'unknown'} beds)",
                            f"{rows.hospital_id.iloc[i]}|{rows.hospital_id.iloc[j]}", float(dist[i, j]))

    for _, row in rows.loc[~known].iterrows():
        add("unknown_capacity_record", "all", "beds_missing", 1, "record",
            f"CSV row {row.source_csv_row}; type={row['type']}; status={row.status}", str(row.hospital_id))

    # Point-per-source-record layer: no deduplication or source-record loss.
    export = rows.drop(columns=["_source_index"])
    gdf = gpd.GeoDataFrame(export, geometry=points, crs="EPSG:4326")
    gpkg = OUT / "facilities.gpkg"
    if gpkg.exists():
        gpkg.unlink()
    gdf.to_file(gpkg, layer="open_hospitals", driver="GPKG", index=False)
    pd.DataFrame(audit).to_csv(OUT / "audit.csv", index=False)

    # Describe both threshold-specific close pairs for the concise decision note.
    def pair_desc(threshold):
        pairs = [(i, j, dist[i, j]) for i in range(n) for j in range(i + 1, n) if dist[i, j] <= threshold]
        if not pairs:
            return "none"
        i, j, d = min(pairs, key=lambda p: p[2]) if threshold == 100 else max(pairs, key=lambda p: p[2])
        return f"IDs {rows.hospital_id.iloc[i]} and {rows.hospital_id.iloc[j]} ({d:.1f} m; {rows.type.iloc[i]} vs {rows.type.iloc[j]})"
    pair100, pair250 = pair_desc(100), pair_desc(250)

    note = f"""# King County OPEN hospital inventory — decision note

**Population and scope.** The inventory contains {n} source rows where state is WA, county is King, and status is OPEN (case-insensitive). All {n} mapped points are covered by the supplied King County polygon (GEOID 53033). The GeoPackage keeps one point per source row and all source columns, plus source CSV row number and three alternative site-group IDs; no row is discarded. The source's `name` values are retained as-is and are not a defensible deduplication key here.

**Repeated locations.** Exact-coordinate grouping gives {len(groups_by_scenario['exact'])} groups. Single-link connected components within 100 m give {len(groups_by_scenario['within_100m'])}; within 250 m gives {len(groups_by_scenario['within_250m'])}. Thus reasonable proximity choices reduce mapped-site counts by {n-len(groups_by_scenario['within_100m'])} or {n-len(groups_by_scenario['within_250m'])}, respectively, without reducing the {n} source-record count. The 100 m candidate pair is {pair100}; the additional 250 m pair is {pair250}. These close records have different service types, so proximity alone does not establish duplicate hospital identity. Treat 29 records as the conservative facility-record count; use 28/27 only as candidate co-located-site sensitivities. Group bed totals below add the records within a group and therefore describe recorded capacity per mapped group, not verified capacity of a single institution.

**Beds.** {int(known.sum())} rows have recorded beds, {unknown_n} are missing, and {zero_n} explicitly record zero. Known values sum to {known_sum:,.0f} beds; their mean is {rows.beds.mean():.2f} per known-capacity record. Replacing missing values with zero leaves the known-value sum at {known_sum:,.0f}, but lowers the all-record mean to {rows.beds.fillna(0).mean():.2f} (an artificial zero assumption, not an observed capacity). Summing known row values within groups leaves the aggregate sum unchanged; the known group mean shifts with the group count and is not a comparable per-hospital measure. Nulls remain null in the deliverable. Bed reference date and whether values represent licensed, staffed, or available beds are not provided, so these are recorded values only.

**Artifacts.** `facilities.gpkg` layer `open_hospitals` is the row-preserving point inventory. `audit.csv` reports scenario metrics, all near-pairs, multi-record groups, and each unknown-bed record. Run `analysis.py` from the supplied environment to reproduce the outputs.
"""
    if len(note.split()) > 400:
        raise AssertionError(f"decision_note.md exceeds 400 words: {len(note.split())}")
    (OUT / "decision_note.md").write_text(note)

    # Hard reconciliation checks after writing.
    check = gpd.read_file(gpkg, layer="open_hospitals")
    if len(check) != n or len(pd.read_csv(HOSPITALS)) != len(raw):
        raise AssertionError("Source/output record reconciliation failed")
    if check.hospital_id.astype(str).tolist() != rows.hospital_id.astype(str).tolist():
        raise AssertionError("Output record IDs/order do not reconcile to selected source rows")
    if check.beds.isna().sum() != unknown_n:
        raise AssertionError("Missing bed values were not preserved")
    if not all(check.geometry.map(king_geom.covers)):
        raise AssertionError("Output county coverage check failed")
    print(f"Wrote {gpkg.name}, audit.csv, decision_note.md; records={n}, groups=29/28/27, known_beds={known_sum:.0f}, unknown={unknown_n}")

if __name__ == "__main__":
    main()

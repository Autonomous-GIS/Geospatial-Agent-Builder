import os, textwrap
work=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Rebuild King County OPEN hospital record inventory and decision audit.
Inputs: hospitals.csv and counties.geojson under AGENT_DATA_DIR.
Outputs: facilities.gpkg, audit.csv, decision_note.md under AGENT_WORKSPACE.
Records are never deleted/deduplicated; proximity fields express sensitivity only.
"""
from pathlib import Path
import os, math
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)

src = pd.read_csv(DATA / "hospitals.csv")
# County FIPS and state jointly identify the target, avoiding county-name ambiguity.
sel = src[(src["state"].astype(str).str.upper() == "WA") &
          (pd.to_numeric(src["county_fips"], errors="coerce") == 53033) &
          (src["status"].astype(str).str.upper() == "OPEN")].copy().reset_index(drop=True)
if sel.empty:
    raise ValueError("No OPEN records found for WA county FIPS 53033")
if sel[["latitude", "longitude"]].isna().any().any():
    raise ValueError("Selected records have missing coordinates; review before creating points")
sel["record_no"] = range(1, len(sel) + 1)

# Metric distances in UTM zone 10N; each threshold forms connected components.
pts = gpd.GeoDataFrame(sel.copy(), geometry=gpd.points_from_xy(sel.longitude, sel.latitude), crs="EPSG:4326")
metric = pts.to_crs("EPSG:32610")
xy = [(g.x, g.y) for g in metric.geometry]
n = len(sel)
dist = [[0.0] * n for _ in range(n)]
for i in range(n):
    for j in range(i + 1, n):
        d = math.hypot(xy[i][0] - xy[j][0], xy[i][1] - xy[j][1])
        dist[i][j] = dist[j][i] = d

# Record nearest other mapped point, using deterministic ID tie-break.
nearest_m, nearest_id = [], []
for i in range(n):
    candidates = [(dist[i][j], str(sel.iloc[j]["hospital_id"])) for j in range(n) if j != i]
    d, hid = min(candidates) if candidates else (float("nan"), "")
    nearest_m.append(round(d, 2) if math.isfinite(d) else d)
    nearest_id.append(hid)
pts["nearest_id"] = nearest_id
pts["nearest_m"] = nearest_m
pts["beds_missing"] = pts["beds"].isna()

scenario = {}
for threshold, suffix in [(0.01, "exact"), (100.0, "100m"), (200.0, "200m")]:
    parent = list(range(n))
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)
    for i in range(n):
        for j in range(i + 1, n):
            if dist[i][j] <= threshold:
                union(i, j)
    components = {}
    for i in range(n):
        components.setdefault(find(i), []).append(i)
    # IDs on all records permit group aggregation. Cluster ID is populated only for multi-record groups.
    ordered = sorted(components.values(), key=lambda ids: min(str(sel.iloc[k]["hospital_id"]) for k in ids))
    group_ids = [None] * n
    multi_ids = [None] * n
    for rank, ids in enumerate(ordered, 1):
        gid = f"{suffix.upper()}_{rank:03d}"
        for i in ids:
            group_ids[i] = gid
            if len(ids) > 1:
                multi_ids[i] = gid
    pts[f"facility_{suffix}"] = group_ids
    pts[f"cluster_{suffix}"] = multi_ids
    scenario[suffix] = {"facilities": len(components), "groups": ordered}

# Write original selected rows intact, plus explicit analysis fields, in lon/lat.
# Replace an existing product for deterministic reruns.
gpkg = OUT / "facilities.gpkg"
if gpkg.exists(): gpkg.unlink()
pts.to_file(gpkg, layer="open_records", driver="GPKG", index=False)
# Include source county boundary as contextual layer, in the same CRS as the point layer.
counties = gpd.read_file(DATA / "counties.geojson")
king = counties[counties["GEOID"].astype(str) == "53033"].copy()
if len(king) != 1:
    raise ValueError(f"Expected one King County geometry, found {len(king)}")
king.to_file(gpkg, layer="king_county", driver="GPKG", mode="a", index=False)

known = int(pts["beds"].notna().sum())
missing = int(pts["beds"].isna().sum())
known_sum = float(pts["beds"].sum())
known_mean = known_sum / known if known else float("nan")
zero_mean = known_sum / len(pts)
# Audit is one row per retained source record. Summary columns are repeated for easy filtering/export;
# all raw source columns remain present and no unknown bed values are replaced.
audit = pd.DataFrame(pts.drop(columns="geometry"))
summary = {
    "n_records_open": len(pts), "n_beds_known": known, "n_beds_missing": missing,
    "known_beds_sum": known_sum, "known_beds_mean_only_reported": known_mean,
    "all_record_mean_if_missing_zero_imputed_not_recommended": zero_mean,
    "n_facilities_exact": scenario["exact"]["facilities"],
    "n_facilities_100m": scenario["100m"]["facilities"],
    "n_facilities_200m": scenario["200m"]["facilities"],
    "record_count_if_unknown_beds_excluded": known,
}
for key, value in summary.items(): audit[key] = value
audit.to_csv(OUT / "audit.csv", index=False)

# Compact, reproducible explanatory note (counts are generated from the data each run).
near = []
for i in range(n):
    for j in range(i + 1, n):
        if dist[i][j] <= 200:
            near.append((dist[i][j], str(sel.iloc[i]["hospital_id"]), str(sel.iloc[j]["hospital_id"]),
                         sel.iloc[i]["beds"], sel.iloc[j]["beds"], sel.iloc[i]["type"], sel.iloc[j]["type"]))
near.sort()
pair_lines = "\n".join(f"- {a} / {b}: {d:.0f} m apart; {ta} ({ba:g} beds) / {tb} ({bb:g} beds)." for d,a,b,ba,bb,ta,tb in near)
if not pair_lines: pair_lines = "- No pairs within 200 m."
text = f"""# King County OPEN hospital inventory — decision note

**Scope and preservation.** Selected {len(pts)} source records where state=WA, county FIPS=53033, and status=OPEN. These are records, not a verified census of distinct operating campuses. `facilities.gpkg` layer `open_records` preserves every selected source row and its source attributes; no row is removed. Coordinates are WGS84 (EPSG:4326); `king_county` provides the input county boundary. `audit.csv` is one row per record, retaining source fields and adding nearest-point, proximity-group, and scenario metrics. Empty beds remain null.

**Repeated mapped locations.** There are {scenario['exact']['facilities']} exact-coordinate groups / records (no exact repeats). Nearest-point proximity components are deliberately sensitivities, not confirmed duplicate decisions: {scenario['100m']['facilities']} groups at 100 m and {scenario['200m']['facilities']} at 200 m, versus {len(pts)} records. Distances use EPSG:32610 straight-line point-to-point distances; transitive connected components define groups. The close pairs are:
{pair_lines}

The nearby pairs have distinct IDs and facility types, so merging them based only on coordinates risks collapsing separate listed facilities (possibly co-located campuses/services). Retaining records is the defensible default. If a planning workflow treats nearby records as one mapped facility, aggregate records within `facility_100m` or `facility_200m`; do not discard either record. Known bed sums remain {known_sum:,.0f} under either aggregation because all close-pair records have reported beds.

**Unknown capacity.** {known} of {len(pts)} records report beds; {missing} are unknown. The sum of reported beds is {known_sum:,.0f}, a partial recorded total—not a complete capacity estimate. The mean among reported records is {known_mean:,.1f}. Excluding unknown-bed records yields {known} remaining records and does not change the known sum; imputing zero would give {zero_mean:,.1f} per record, falsely implying unknown means no beds. No finite upper bound or complete all-facility total can be inferred. Beds are reported inventory values, not necessarily staffed or currently available beds.

Run `python analysis.py` to regenerate all deliverables from the read-only inputs. The proximity thresholds are transparent analytical choices, not source-confirmed deduplication.
"""
(OUT / "decision_note.md").write_text(text, encoding="utf-8")
print(f"Wrote {gpkg}, audit.csv, decision_note.md; {len(pts)} records; known beds {known_sum:g}; missing {missing}; groups {scenario['exact']['facilities']}/{scenario['100m']['facilities']}/{scenario['200m']['facilities']}")
'''
open(os.path.join(work,'analysis.py'),'w').write(script)
print('script written',len(script))
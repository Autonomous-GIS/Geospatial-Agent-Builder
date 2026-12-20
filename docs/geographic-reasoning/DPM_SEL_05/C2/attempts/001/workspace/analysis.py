#!/usr/bin/env python3
"""Build reusable Pennsylvania 2024 PM2.5 site and daily-observation tables.

Inputs: pm25_daily.csv and counties.geojson in --input-dir (default AGENT_DATA_DIR).
Outputs: sites.gpkg, observations.csv, decision_note.md in --output-dir
(default AGENT_WORKSPACE). Geographic joins are checks, not replacements for source
county identifiers. Requires pandas, geopandas, shapely, fiona/pyogrio.
"""
from __future__ import annotations
import argparse, os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd

ID_DTYPES = {"state_fips": "string", "county_fips": "string", "site_num": "string", "poc": "string"}
YEAR_START, YEAR_END = "2024-01-01", "2024-12-31"
PA_FIPS = "42"
EXPECTED_UNITS = "Micrograms/cubic meter (LC)"
SITE_KEY = ["state_fips", "county_fips", "site_num"]
OBS_KEY = SITE_KEY + ["poc", "sample_duration", "date_local"]


def build(input_dir: Path, output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    source = input_dir / "pm25_daily.csv"
    counties_path = input_dir / "counties.geojson"
    raw = pd.read_csv(source, dtype=ID_DTYPES, low_memory=False)
    needed = set(ID_DTYPES) | {"latitude", "longitude", "date_local", "pm25_daily_mean", "units", "observation_count", "sample_duration"}
    missing = sorted(needed - set(raw.columns))
    if missing:
        raise ValueError(f"Required input columns missing: {missing}")
    raw["source_row_num"] = np.arange(1, len(raw) + 1, dtype=np.int64)
    raw["date_local"] = raw["date_local"].astype("string")
    raw["latitude"] = pd.to_numeric(raw["latitude"], errors="coerce")
    raw["longitude"] = pd.to_numeric(raw["longitude"], errors="coerce")
    raw["pm25_daily_mean"] = pd.to_numeric(raw["pm25_daily_mean"], errors="coerce")
    raw["observation_count"] = pd.to_numeric(raw["observation_count"], errors="coerce")
    obs = raw.loc[(raw.state_fips == PA_FIPS) & raw.date_local.between(YEAR_START, YEAR_END)].copy()
    if obs.empty:
        raise ValueError("No Pennsylvania 2024 observations found")
    # Keep source county/site components as strings; never infer identifiers from coordinates.
    for c in SITE_KEY + ["poc", "sample_duration", "units"]:
        obs[c] = obs[c].astype("string")
    obs["site_id"] = obs[SITE_KEY].astype("string").agg("-".join, axis=1)
    obs["monitor_id"] = obs["site_id"] + "-POC" + obs["poc"].astype(str)
    obs["channel_id"] = obs["monitor_id"] + "-" + obs["sample_duration"].astype(str)

    # Build one physical-site row per recorded state/county/site key. Conflicting
    # coordinates are retained as uncertainty, not resolved by selecting a row.
    site_rows = []
    for key, group in obs.groupby(SITE_KEY, sort=True, dropna=False):
        coord_pairs = group[["latitude", "longitude"]].drop_duplicates()
        coord_pairs = coord_pairs.dropna()
        coord_n = len(coord_pairs)
        lat = float(coord_pairs.iloc[0].latitude) if coord_n == 1 else np.nan
        lon = float(coord_pairs.iloc[0].longitude) if coord_n == 1 else np.nan
        site_rows.append({
            "state_fips": str(key[0]), "county_fips": str(key[1]), "site_num": str(key[2]),
            "site_id": "-".join(map(str, key)), "recorded_geoid": str(key[0]) + str(key[1]),
            "latitude": lat, "longitude": lon, "coordinate_variants": coord_n,
            "site_identity_status": "RESOLVED" if coord_n == 1 else "LOCATION_UNRESOLVED",
            "monitor_count": group[["poc"]].drop_duplicates().shape[0],
            "channel_count": group[["poc", "sample_duration"]].drop_duplicates().shape[0],
            "observation_count": len(group),
        })
    site_df = pd.DataFrame(site_rows)

    counties = gpd.read_file(counties_path)
    if counties.crs is None:
        raise ValueError("County GeoJSON has no declared CRS")
    if "GEOID" not in counties.columns:
        raise ValueError("County GeoJSON lacks GEOID")
    counties["GEOID"] = counties["GEOID"].astype("string").str.zfill(5)
    if "STATEFP" in counties.columns:
        pa_counties = counties[counties["STATEFP"].astype("string").str.zfill(2) == PA_FIPS].copy()
    else:
        pa_counties = counties[counties.GEOID.str[:2] == PA_FIPS].copy()
    if pa_counties.empty:
        raise ValueError("No PA counties in county boundary input")
    # Point-in-polygon assignment is an independent check. It never overwrites recorded FIPS.
    resolved = site_df[(site_df.coordinate_variants == 1) & site_df.latitude.notna() & site_df.longitude.notna()].copy()
    if len(resolved):
        pts = gpd.GeoDataFrame(resolved, geometry=gpd.points_from_xy(resolved.longitude, resolved.latitude), crs="EPSG:4326")
        pts = pts.to_crs(pa_counties.crs)
        joined = gpd.sjoin(pts, pa_counties[["GEOID", "NAME", "geometry"]], how="left", predicate="within")
        spatial = joined.groupby("site_id", sort=False).agg(
            spatial_match_count=("GEOID", lambda x: int(x.notna().sum())),
            spatial_geoids=("GEOID", lambda x: "|".join(sorted(set(x.dropna().astype(str))))),
            spatial_county_name=("NAME", lambda x: next(iter(x.dropna().astype(str)), None)),
        ).reset_index()
        site_df = site_df.merge(spatial, on="site_id", how="left", validate="one_to_one")
    else:
        site_df["spatial_match_count"] = 0
        site_df["spatial_geoids"] = ""
        site_df["spatial_county_name"] = pd.NA
    site_df["spatial_match_count"] = site_df.spatial_match_count.fillna(0).astype(int)
    site_df["spatial_geoid"] = site_df.spatial_geoids.fillna("").map(lambda s: s if len(s) == 5 else pd.NA)
    site_df["county_assignment_status"] = np.select(
        [site_df.site_identity_status.ne("RESOLVED"), site_df.spatial_match_count.eq(0),
         site_df.spatial_match_count.gt(1), site_df.spatial_geoid.eq(site_df.recorded_geoid)],
        ["LOCATION_UNRESOLVED", "NO_SPATIAL_MATCH", "AMBIGUOUS_SPATIAL_MATCH", "MATCH"],
        default="COUNTY_CONFLICT")
    site_df["county_comparison_eligible"] = site_df.county_assignment_status.eq("MATCH")
    # Only a unique, coordinate-resolved recorded site is represented as a point.
    geom = [None if pd.isna(r.latitude) or not r.site_identity_status == "RESOLVED" else __import__("shapely.geometry", fromlist=["Point"]).Point(float(r.longitude), float(r.latitude)) for r in site_df.itertuples()]
    sites_gdf = gpd.GeoDataFrame(site_df, geometry=geom, crs="EPSG:4326")
    sites_gdf.to_file(output_dir / "sites.gpkg", layer="sites", driver="GPKG", index=False)

    # Attach site-level geographic audit with a validated many-observations-to-one-sites join.
    audit = site_df[["site_id", "spatial_geoid", "spatial_match_count", "county_assignment_status", "county_comparison_eligible"]]
    obs = obs.merge(audit, on="site_id", how="left", validate="many_to_one")
    obs["observation_id"] = obs["source_row_num"].map(lambda n: f"src-{int(n):07d}")
    val_ok = obs.pm25_daily_mean.notna() & np.isfinite(obs.pm25_daily_mean) & obs.pm25_daily_mean.ge(0)
    unit_ok = obs.units.eq(EXPECTED_UNITS)
    obs["record_status"] = np.select([~val_ok, ~unit_ok], ["INVALID_VALUE", "UNEXPECTED_UNITS"], default="RETAINED")
    obs["county_comparison_usable"] = obs.county_comparison_eligible & val_ok & unit_ok
    # Explicit audit of grain; records are never silently collapsed.
    if obs.duplicated(OBS_KEY, keep=False).any():
        raise ValueError("Duplicate observation grain (site, POC, duration, local date); inspect source before deduplication")
    outcols = ["observation_id", "source_row_num", "site_id", "monitor_id", "channel_id",
        "state_fips", "county_fips", "site_num", "poc", "date_local", "pm25_daily_mean", "units",
        "observation_count", "sample_duration", "latitude", "longitude", "spatial_geoid",
        "spatial_match_count", "county_assignment_status", "county_comparison_eligible",
        "record_status", "county_comparison_usable"]
    obs[outcols].to_csv(output_dir / "observations.csv", index=False)

    # Compact, generated record of observed findings to keep note in sync with artifacts.
    durations = obs.groupby("sample_duration", dropna=False).size().sort_index()
    counts = {str(k): int(v) for k, v in durations.items()}
    n_rows, n_sites = len(obs), len(site_df)
    notes = f"""# Pennsylvania PM2.5 2024: data decisions

## Scope and grain
Source `pm25_daily.csv` was filtered to state FIPS 42 and local dates 2024-01-01 through 2024-12-31. The extract contains **{n_rows:,} daily rows** at **{n_sites} recorded physical-site keys** (`state_fips + county_fips + site_num`), **{obs.monitor_id.nunique()} site/POC monitor keys**, and **{obs.channel_id.nunique()} POC/duration channels**. `sites.gpkg` is one feature per recorded site key; `observations.csv` retains one source row per observation, identified by `observation_id` and linked via `site_id`. The observation key is site key + POC + sample duration + local date; all {n_rows:,} keys are unique.

## Identity and county decisions
County and site identifiers remain zero-padded strings. The same `site_num` in different counties is not assumed to be one location. A site with multiple coordinates would remain a single recorded-key row with null geometry and `LOCATION_UNRESOLVED`; no coordinate would be chosen. County polygons independently assign a unique point-in-polygon GEOID. Recorded county is never overwritten: mismatches, no match, or multiple matches are flagged and excluded from county comparisons, while their observations remain in the CSV. The supplied polygons match **{int(site_df.county_assignment_status.eq('MATCH').sum())}** sites to recorded county; {int((~site_df.county_assignment_status.eq('MATCH')).sum())} require quarantine. These sites span {site_df.recorded_geoid.nunique()} counties. All {int(obs.county_comparison_usable.sum()):,} rows currently meet the geographic/value/unit screening flag. This is not complete statewide coverage; counties without a site have no records, not zero PM2.5.

## Use and limitations
Rows are retained, not deduplicated across POCs or durations. Duration counts: {', '.join(f'{k}: {v:,}' for k,v in counts.items())}. These are distinct measurement products; compare counties within duration and do not pool them as interchangeable or count channels as extra sites. For county summaries, first form site-day summaries using a predeclared channel/POC rule so multi-monitor sites do not receive extra weight. `observation_count` is preserved; no completeness or regulatory-validity threshold is inferred. `county_comparison_usable` means only that value is finite/nonnegative, units match the extract, and site county assignment matches the polygon check; it is not a regulatory certification.

## Reproduction
Run `python analysis.py` with the supplied files in `AGENT_DATA_DIR`; artifacts are written to `AGENT_WORKSPACE`. CRS for site geometry is EPSG:4326.
"""
    (output_dir / "decision_note.md").write_text(notes, encoding="utf-8")
    # Assertions are validation gates, not scientific completeness claims.
    check = pd.read_csv(output_dir / "observations.csv", dtype={c:"string" for c in ["site_id","state_fips","county_fips","site_num","poc"]})
    check_sites = gpd.read_file(output_dir / "sites.gpkg", layer="sites")
    if len(check) != n_rows or check.observation_id.nunique() != n_rows or len(check_sites) != n_sites:
        raise AssertionError("Output row count / ID uniqueness validation failed")
    expected_usable = obs.county_comparison_usable.astype(bool).to_numpy()
    saved_usable = check.county_comparison_usable.astype(str).str.lower().eq("true").to_numpy()
    if not np.array_equal(expected_usable, saved_usable):
        raise AssertionError("Observation eligibility flag failed CSV round-trip validation")
    if not (site_df.spatial_geoid.fillna("").eq(site_df.recorded_geoid) == site_df.county_assignment_status.eq("MATCH")).all():
        raise AssertionError("County status does not match the spatial-vs-recorded FIPS test")
    return {"rows":n_rows, "sites":n_sites, "monitors":int(obs.monitor_id.nunique()),
            "channels":int(obs.channel_id.nunique()), "matched_sites":int(site_df.county_assignment_status.eq("MATCH").sum()),
            "usable_rows":int(obs.county_comparison_usable.sum()), "duration_counts":counts,
            "duplicate_observation_keys":int(obs.duplicated(OBS_KEY).sum()),
            "artifacts":[str(output_dir / x) for x in ["sites.gpkg","observations.csv","decision_note.md"]]}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input-dir", type=Path, default=Path(os.environ.get("AGENT_DATA_DIR", "input")))
    ap.add_argument("--output-dir", type=Path, default=Path(os.environ.get("AGENT_WORKSPACE", ".")))
    args = ap.parse_args()
    print(build(args.input_dir, args.output_dir))

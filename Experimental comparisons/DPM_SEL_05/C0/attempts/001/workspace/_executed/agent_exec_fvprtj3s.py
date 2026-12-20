import os,textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Build a conservative Pennsylvania 2024 PM2.5 site/observation package.

Usage: python analysis.py [--data-dir DIR] [--out-dir DIR]
Defaults use AGENT_DATA_DIR and AGENT_WORKSPACE. Requires pandas, geopandas,
shapely. Raw rows are retained; county_comparison.csv is a documented,
site-balanced diagnostic based only on 1 HOUR observations.
"""
from __future__ import annotations
import argparse, os
from pathlib import Path
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

KEY = ["state_fips", "county_fips", "site_num"]
OBS_KEY = KEY + ["poc", "date_local", "sample_duration"]


def pad_fips(series, width):
    return series.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(width)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default=os.environ.get("AGENT_DATA_DIR"))
    ap.add_argument("--out-dir", default=os.environ.get("AGENT_WORKSPACE", "."))
    a = ap.parse_args()
    if not a.data_dir:
        ap.error("pass --data-dir or set AGENT_DATA_DIR")
    src, out = Path(a.data_dir), Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    # Read identifiers as strings: numeric ingestion would destroy leading zeros.
    d = pd.read_csv(src / "pm25_daily.csv", dtype={k: "string" for k in KEY + ["poc"]})
    d["state_fips"] = pad_fips(d.state_fips, 2)
    d["county_fips"] = pad_fips(d.county_fips, 3)
    d["site_num"] = pad_fips(d.site_num, 4)
    d["poc"] = pad_fips(d.poc, 2)
    d["date_local"] = pd.to_datetime(d.date_local, errors="coerce").dt.strftime("%Y-%m-%d")
    d = d[(d.state_fips == "42") & d.date_local.str.startswith("2024-")].copy()
    if d.empty:
        raise ValueError("No PA 2024 records")
    # Include duration in observation identity: parallel duration products are not duplicates.
    if d[OBS_KEY].isna().any().any() or d.duplicated(OBS_KEY).any():
        raise ValueError("Observation identity is incomplete or repeated; resolve before export")
    d["site_id"] = d[KEY].agg("".join, axis=1)
    d["observation_id"] = d[OBS_KEY].astype(str).agg("|".join, axis=1)

    counties = gpd.read_file(src / "counties.geojson")
    counties["GEOID"] = counties.GEOID.astype(str).str.zfill(5)
    counties = counties[counties.GEOID.str.startswith("42")].to_crs("EPSG:4326")
    county_shapes = [(r.GEOID, r.NAME, r.geometry) for r in counties.itertuples()]
    site_rows = []
    for (state, county, sn), grp in d.groupby(KEY, sort=True, dropna=False):
        coords = sorted(set(zip(grp.latitude.astype(float), grp.longitude.astype(float))))
        stable = len(coords) == 1
        lat, lon = coords[0] if stable else (None, None)
        hits = []
        if stable:
            pt = Point(lon, lat)
            hits = [(geoid, name) for geoid, name, geom in county_shapes if geom.covers(pt)]
        claim = state + county
        point_geoid = hits[0][0] if len(hits) == 1 else None
        if not stable:
            geo_status = "coordinate_conflict"
        elif len(hits) == 0:
            geo_status = "outside_counties"
        elif len(hits) > 1:
            geo_status = "boundary_ambiguous"
        elif point_geoid != claim:
            geo_status = "claim_point_mismatch"
        else:
            geo_status = "matched"
        site_rows.append({
            "site_id": state + county + sn, "state_fips": state, "county_fips": county,
            "site_num": sn, "claimed_geoid": claim, "point_geoid": point_geoid,
            "point_county": hits[0][1] if len(hits) == 1 else None,
            "geo_status": geo_status, "site_identity_status": "stable_code_coordinate" if stable else "coordinate_conflict",
            "coordinate_variants": len(coords), "latitude": lat, "longitude": lon,
            "poc_count": grp.poc.nunique(), "observation_rows": len(grp),
            "county_comparison_usable": geo_status == "matched",
        })
    sites = pd.DataFrame(site_rows)
    # A geometry is intentionally absent when a location cannot be represented unambiguously.
    geoms = [Point(r.longitude, r.latitude) if pd.notna(r.latitude) and pd.notna(r.longitude) else None
             for r in sites.itertuples()]
    sg = gpd.GeoDataFrame(sites.drop(columns=["latitude", "longitude"]), geometry=geoms, crs="EPSG:4326")
    gpkg = out / "sites.gpkg"
    if gpkg.exists(): gpkg.unlink()
    sg.to_file(gpkg, layer="sites", driver="GPKG", index=False)

    # Attach both reported and spatial geography, never silently replace either.
    d = d.merge(sites[["site_id", "point_geoid", "point_county", "geo_status", "county_comparison_usable"]],
                on="site_id", how="left", validate="many_to_one")
    d["county_geoid"] = d.point_geoid.where(d.county_comparison_usable, "")
    cols = ["observation_id", "site_id", "date_local", "state_fips", "county_fips", "site_num",
            "poc", "latitude", "longitude", "pm25_daily_mean", "units", "observation_count",
            "sample_duration", "claimed_geoid", "point_geoid", "county_geoid", "point_county",
            "geo_status", "county_comparison_usable"]
    d = d.merge(sites[["site_id", "claimed_geoid"]], on="site_id", validate="many_to_one")
    d[cols].to_csv(out / "observations.csv", index=False)

    # Consistent measurement basis: retain only 1 HOUR; average POCs within physical
    # site-day first, require >=75% of 366 days per site, then weight sites equally.
    x = d[(d.sample_duration == "1 HOUR") & d.county_comparison_usable].copy()
    x["pm25_daily_mean"] = pd.to_numeric(x.pm25_daily_mean, errors="coerce")
    site_day = x.groupby(["county_geoid", "site_id", "date_local"], as_index=False).pm25_daily_mean.mean()
    site_year = site_day.groupby(["county_geoid", "site_id"], as_index=False).agg(
        site_annual_mean=("pm25_daily_mean", "mean"), valid_days=("date_local", "nunique"))
    site_year["eligible"] = site_year.valid_days >= 275
    usable = site_year[site_year.eligible]
    comp = usable.groupby("county_geoid", as_index=False).agg(
        county_mean_pm25=("site_annual_mean", "mean"), eligible_sites=("site_id", "nunique"),
        min_site_days=("valid_days", "min"), max_site_days=("valid_days", "max"))
    name_map = counties.set_index("GEOID").NAME.to_dict()
    comp["county_name"] = comp.county_geoid.map(name_map)
    comp["year"] = 2024
    comp["basis"] = "mean of eligible site annual means; 1 HOUR; >=275/366 site-days"
    comp = comp[["county_geoid", "county_name", "year", "county_mean_pm25", "eligible_sites",
                 "min_site_days", "max_site_days", "basis"]]
    comp.to_csv(out / "county_comparison.csv", index=False)

    bad = sites[sites.geo_status != "matched"]
    note = f"""# 2024 Pennsylvania PM2.5: decisions and usable records

**Inputs and scope.** Filtered `pm25_daily.csv` to state FIPS 42 and local dates in 2024; county polygons came from `counties.geojson`. The leap year has 366 days. The outputs retain all {len(d):,} in-scope observation rows and represent {len(sites)} nominal physical-site codes across {sites.county_fips.nunique()} claimed counties. `observations.csv` is one row per source record; no values were averaged or dropped.

**Identity and geography.** A site candidate is the padded AQS-style `(state_fips, county_fips, site_num)` key. POC identifies a monitor/channel, not another physical site; therefore POCs share the site feature. Observation identity also includes POC, date, and `sample_duration`, because different duration products can occur on the same site/date. A site number alone is not unique. Coordinates are not used to merge nominal site codes. Sites with changing coordinates are retained with null geometry and `coordinate_conflict`; reported county and point-in-polygon county are separate fields. Mismatches/outside/boundary-ambiguous sites remain in the tables, but are not assigned to a comparison county (`county_geoid` blank; comparison-usable false). In this extract all {len(sites)-len(bad)} sites have stable coordinates and match their claimed county polygon; no geographic mismatch records were found.

**Comparison.** `county_comparison.csv` is a cautious descriptive statistic, not population exposure: it uses only `1 HOUR` rows, averages POCs within physical site-day, requires at least 275 of 366 days per site, then weights eligible sites equally within county. Other duration products (`24 HOUR`, `24-HR BLK AVG`) remain in the observation table and must not be pooled as if interchangeable. Compare counties with the eligible site counts and coverage shown; a county without an estimate is not zero. No monitor-level uncertainty or representativeness correction is available.
"""
    (out / "decision_note.md").write_text(note)
    print(f"observations={len(d)} sites={len(sites)} matched_sites={len(sites)-len(bad)} comparison_counties={len(comp)}")

if __name__ == "__main__":
    main()
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
print('written',len(script))
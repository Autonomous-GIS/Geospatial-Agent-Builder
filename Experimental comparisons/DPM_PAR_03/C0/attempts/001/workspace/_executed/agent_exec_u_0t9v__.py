import os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); w.mkdir(parents=True,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""Build an audited Pinal County, AZ tract-to-supplied-ACS CSV.

Inputs: tracts_az.gpkg (layer tracts), acs_az.csv in AGENT_DATA_DIR.
Outputs: results.csv in AGENT_WORKSPACE (or --output-dir).
No network access or external lookup is used.
"""
from __future__ import annotations
import argparse, os, re
from pathlib import Path
import pandas as pd
import geopandas as gpd

ACS_FIELDS = ["total_population_est", "median_household_income_usd_est",
              "poverty_universe_est", "below_poverty_est"]

def geoid_from_parts(state, county, tract):
    """Construct 11-digit Census GEOID without numeric conversion/zero loss."""
    vals = [state, county, tract]
    if any(pd.isna(x) for x in vals):
        return pd.NA
    s, c, t = (str(x).strip() for x in vals)
    if not (s.isdigit() and len(s) == 2 and c.isdigit() and len(c) == 3
            and t.isdigit() and len(t) == 6):
        return pd.NA
    return s + c + t

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default=os.environ.get("AGENT_DATA_DIR", "../input"))
    ap.add_argument("--output-dir", default=os.environ.get("AGENT_WORKSPACE", "."))
    args = ap.parse_args()
    data, out = Path(args.data_dir), Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    acs_path, gpkg_path = data / "acs_az.csv", data / "tracts_az.gpkg"
    acs = pd.read_csv(acs_path, dtype="string", keep_default_na=True)
    geo = gpd.read_file(gpkg_path, layer="tracts")
    # Inputs are Arizona-wide. Retain any ACS record that claims Pinal in at
    # least one supplied identifier, so contradictory claims remain auditable.
    pinal_claim = (acs["county"].eq("021") |
                   acs["GEOID"].astype("string").str.startswith("04021", na=False) |
                   acs["NAME"].astype("string").str.contains("Pinal County", case=False, na=False))
    a = acs.loc[pinal_claim].copy()
    a["acs_component_geoid"] = [geoid_from_parts(s,c,t) for s,c,t in zip(a.state,a.county,a.tract)]
    a["acs_geoid_components_agree"] = a["GEOID"].eq(a["acs_component_geoid"]).fillna(False)
    # Name is a display label, not a join key; numeric equivalence tolerates
    # integer tracts written as "4" rather than "4.00".
    a["acs_name_tract"] = a["NAME"].str.extract(r"Census Tract\\s+([^;]+)", expand=False)
    a["acs_name_tract_num"] = pd.to_numeric(a["acs_name_tract"], errors="coerce")
    a["acs_tract_num"] = pd.to_numeric(a["tract"].str.slice(0,4) + "." + a["tract"].str.slice(4,6), errors="coerce")
    a["acs_name_agrees"] = (a["acs_name_tract_num"].sub(a["acs_tract_num"]).abs().lt(1e-8)).fillna(False)
    # Use component-built keys to avoid joining a malformed supplied GEOID.
    geo_claim = (geo["COUNTYFP"].eq("021") |
                 geo["GEOID"].astype("string").str.startswith("04021", na=False))
    g = geo.loc[geo_claim].copy()
    g["geo_component_geoid"] = [geoid_from_parts(s,c,t) for s,c,t in zip(g.STATEFP,g.COUNTYFP,g.TRACTCE)]
    g["geo_geoid_components_agree"] = g["GEOID"].eq(g["geo_component_geoid"]).fillna(False)
    # Join on component-derived full GEOID, not tract number alone.
    m = g.merge(a, left_on="geo_component_geoid", right_on="acs_component_geoid",
                how="outer", suffixes=("_geo", "_acs"), indicator=True)
    m["record_match_status"] = m["_merge"].map({"both":"matched", "left_only":"geometry_only", "right_only":"acs_only"})
    m["acs_geo_component_match"] = m["_merge"].eq("both")
    m["identifier_conflict"] = (
        m["geo_geoid_components_agree"].eq(False) |
        m["acs_geoid_components_agree"].eq(False) |
        (m["_merge"].eq("both") & ~m["GEOID"].eq(m["GEOID_acs"]))
    ).fillna(False)
    m["audit_status"] = m["record_match_status"]
    m.loc[m["identifier_conflict"], "audit_status"] = "identifier_conflict"
    # Convert numeric estimates explicitly; source blanks remain missing.
    for c in ACS_FIELDS:
        m[c] = pd.to_numeric(m[c], errors="coerce")
    result = pd.DataFrame({
        "canonical_geoid": m["geo_component_geoid"].combine_first(m["acs_component_geoid"]),
        "record_match_status": m["record_match_status"],
        "audit_status": m["audit_status"],
        "identifier_conflict": m["identifier_conflict"],
        "geo_statefp": m["STATEFP"], "geo_countyfp": m["COUNTYFP"],
        "geo_tractce": m["TRACTCE"], "geo_reported_geoid": m["GEOID"],
        "geo_geoid_components_agree": m["geo_geoid_components_agree"],
        "acs_state": m["state"], "acs_county": m["county"],
        "acs_tract": m["tract"], "acs_reported_geoid": m["GEOID_acs"],
        "acs_component_geoid": m["acs_component_geoid"],
        "acs_geoid_components_agree": m["acs_geoid_components_agree"],
        "acs_name": m["NAME"], "acs_name_tract_agrees": m["acs_name_agrees"],
        "geo_name": m["NAME_geo"], "geo_namelsad": m["NAMELSAD"],
        "total_population_est": m["total_population_est"],
        "median_household_income_usd_est": m["median_household_income_usd_est"],
        "poverty_universe_est": m["poverty_universe_est"],
        "below_poverty_est": m["below_poverty_est"],
        "land_area_m2": m["ALAND"], "water_area_m2": m["AWATER"],
        "intpt_lat": m["INTPTLAT"], "intpt_lon": m["INTPTLON"],
    })
    result = result.sort_values("canonical_geoid", kind="stable", na_position="last")
    path = out / "results.csv"
    result.to_csv(path, index=False, na_rep="")
    # Assertions guard against accidental loss, duplication, or wrong-county output.
    assert result["canonical_geoid"].is_unique
    assert len(result) == 95, f"Expected supplied Pinal footprint to have 95 records; got {len(result)}"
    assert result["record_match_status"].eq("matched").all()
    assert result["identifier_conflict"].eq(False).all()
    assert result["canonical_geoid"].str.startswith("04021").all()
    print(f"Wrote {path}: {len(result)} unique Pinal tract records; "
          f"{result.median_household_income_usd_est.isna().sum()} missing income estimates; "
          f"{result.identifier_conflict.sum()} identifier conflicts.")

if __name__ == "__main__":
    main()
'''
# fix regex raw escaped string: script has \\s due raw source intended regex literal \s, correct to \s
script=script.replace(r'\\s+',r'\s+')
(w/'analysis.py').write_text(script)
print(w/'analysis.py')
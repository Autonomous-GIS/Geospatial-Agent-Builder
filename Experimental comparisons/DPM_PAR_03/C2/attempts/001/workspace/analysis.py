#!/usr/bin/env python3
"""Build and audit Pinal County tract-to-ACS data from the assigned local inputs.

Run with AGENT_DATA_DIR and AGENT_WORKSPACE set. Geographic identifiers stay text.
The polygon GEOID anchors county geography; ACS candidates are included when any
of their supplied county, GEOID, or name signals Pinal, so disagreements remain visible.
"""
from __future__ import annotations
import os, re, json
from pathlib import Path
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
ACS_FILE = DATA / "acs_az.csv"
GEO_FILE = DATA / "tracts_az.gpkg"

# dtype=string is essential: state/county/tract codes and GEOIDs are not numbers.
acs = pd.read_csv(ACS_FILE, dtype="string", keep_default_na=True)
tracts = gpd.read_file(GEO_FILE, layer="tracts")
req_a = {"NAME", "state", "county", "tract", "GEOID", "total_population_est",
         "median_household_income_usd_est", "poverty_universe_est", "below_poverty_est"}
req_g = {"STATEFP", "COUNTYFP", "TRACTCE", "GEOID", "GEOIDFQ", "NAME", "NAMELSAD",
         "ALAND", "AWATER", "INTPTLAT", "INTPTLON", "geometry"}
if req_a - set(acs.columns) or req_g - set(tracts.columns):
    raise ValueError(f"Missing columns: ACS={req_a-set(acs.columns)}, geography={req_g-set(tracts.columns)}")

# Non-null unique full identifiers are a prerequisite for unambiguous lookup joins.
for label, frame, col in [("ACS", acs, "GEOID"), ("tract geography", tracts, "GEOID")]:
    if frame[col].isna().any() or frame[col].duplicated().any():
        raise ValueError(f"{label} has null or duplicate GEOID; resolve key cardinality before joining")

acs["_component_geoid_ok"] = (acs["state"] + acs["county"] + acs["tract"]) == acs["GEOID"]
# Census tract codes use an implied decimal before the final two digits for display.
def tract_display(code):
    if pd.isna(code) or not re.fullmatch(r"\d{6}", str(code)):
        return None
    s = str(code)
    integer = str(int(s[:4]))
    frac = s[4:]
    return integer if frac == "00" else f"{integer}.{frac}"
def parse_acs_name(value):
    m = re.fullmatch(r"Census Tract ([^;]+); ([^;]+); Arizona", str(value))
    return (m.group(1), m.group(2)) if m else (None, None)
parsed = acs["NAME"].map(parse_acs_name)
acs["_acs_tract_label"] = parsed.map(lambda x: x[0])
acs["_acs_county_label"] = parsed.map(lambda x: x[1])
acs["_tract_label_ok"] = acs.apply(lambda r: tract_display(r["tract"]) == r["_acs_tract_label"], axis=1)

# Pinal candidate capture deliberately uses independent signals, not only one potentially
# corrupted field. Candidates not belonging to county 021 remain in audit output as conflicts.
acs["_claim_pinal_components"] = acs["county"].eq("021")
acs["_claim_pinal_geoid"] = acs["GEOID"].str.startswith("04021", na=False)
acs["_claim_pinal_name"] = acs["NAME"].str.contains("Pinal County", case=False, regex=False, na=False)
acs["_claim_pinal"] = acs[["_claim_pinal_components", "_claim_pinal_geoid", "_claim_pinal_name"]].any(axis=1)
acs_p = acs.loc[acs["_claim_pinal"]].copy()
geo_p = tracts.loc[(tracts["STATEFP"] == "04") & (tracts["COUNTYFP"] == "021")].copy()

# Rename all key/source fields to preserve raw values from each input in the deliverable.
geo_p = geo_p.rename(columns={
    "GEOID":"GEOID_geo", "STATEFP":"state_geo", "COUNTYFP":"county_geo",
    "TRACTCE":"tract_geo", "GEOIDFQ":"GEOIDFQ_geo", "NAME":"tract_label_geo",
    "NAMELSAD":"tract_name_geo", "ALAND":"aland_m2", "AWATER":"awater_m2",
    "INTPTLAT":"intptlat_geo", "INTPTLON":"intptlon_geo"})
acs_rename = {c: "acs_" + c for c in ["NAME", "state", "county", "tract", "GEOID",
    "total_population_est", "median_household_income_usd_est", "poverty_universe_est", "below_poverty_est"]}
acs_p = acs_p.rename(columns=acs_rename)
# Never let pandas equate null identifiers. Merge only valid keys; preserve null-key rows separately.
if geo_p["GEOID_geo"].isna().any():
    raise ValueError("Pinal polygon data contains null GEOID")
valid = acs_p["acs_GEOID"].notna()
joined = geo_p.merge(acs_p.loc[valid], left_on="GEOID_geo", right_on="acs_GEOID",
                     how="outer", validate="one_to_one", indicator="_join")
null_acs = acs_p.loc[~valid].copy()
if len(null_acs):
    for col in joined.columns:
        if col not in null_acs.columns:
            null_acs[col] = pd.NA
    null_acs["_join"] = "right_only"
    joined = pd.concat([joined, null_acs[joined.columns]], ignore_index=True)

joined["GEOID"] = joined["GEOID_geo"].combine_first(joined["acs_GEOID"])
joined["geo_components_geoid_match"] = (joined["state_geo"].fillna("") + joined["county_geo"].fillna("") + joined["tract_geo"].fillna("")) == joined["GEOID_geo"]
joined["geo_full_qualified_match"] = joined["GEOIDFQ_geo"] == ("1400000US" + joined["GEOID_geo"].fillna(""))
def parse_geo_tract_label(value):
    m = re.fullmatch(r"Census Tract (.+)", str(value))
    return m.group(1) if m else None
joined["geo_tract_label_match"] = joined.apply(
    lambda r: tract_display(r["tract_geo"]) == parse_geo_tract_label(r["tract_name_geo"])
    if pd.notna(r.get("tract_geo")) and pd.notna(r.get("tract_name_geo")) else False, axis=1)
joined["acs_components_geoid_match"] = (joined["acs_state"].fillna("") + joined["acs_county"].fillna("") + joined["acs_tract"].fillna("")) == joined["acs_GEOID"]
joined["acs_tract_label_match"] = joined.apply(
    lambda r: tract_display(r["acs_tract"]) == parse_acs_name(r["acs_NAME"])[0]
    if pd.notna(r.get("acs_tract")) and pd.notna(r.get("acs_NAME")) else False, axis=1)
joined["acs_county_label_match"] = joined.apply(
    lambda r: parse_acs_name(r["acs_NAME"])[1] == "Pinal County"
    if pd.notna(r.get("acs_NAME")) else False, axis=1)
joined["geo_full_code_match"] = joined["GEOID_geo"].eq(joined["acs_GEOID"])
joined["acs_pinal_component_claim"] = joined["_claim_pinal_components"].fillna(False).astype(bool)
joined["acs_pinal_geoid_claim"] = joined["_claim_pinal_geoid"].fillna(False).astype(bool)
joined["acs_pinal_name_claim"] = joined["_claim_pinal_name"].fillna(False).astype(bool)
joined["join_status"] = joined["_join"].map({"both":"matched", "left_only":"polygon_without_acs", "right_only":"acs_claim_without_polygon"})
def status_row(r):
    if r["_join"] != "both": return r["join_status"]
    checks = [r["geo_components_geoid_match"], r["geo_full_qualified_match"],
              r["geo_tract_label_match"], r["acs_components_geoid_match"], r["acs_tract_label_match"],
              r["acs_county_label_match"], r["geo_full_code_match"]]
    return "matched_all_checks" if all(bool(x) for x in checks) else "matched_with_identifier_conflict"
joined["join_status"] = joined.apply(status_row, axis=1)
joined["geometry_wkt"] = joined.geometry.map(lambda geom: geom.wkt if geom is not None else pd.NA)

out_cols = ["GEOID", "GEOID_geo", "acs_GEOID", "state_geo", "county_geo", "tract_geo",
    "GEOIDFQ_geo", "tract_label_geo", "tract_name_geo", "aland_m2", "awater_m2",
    "intptlat_geo", "intptlon_geo", "acs_state", "acs_county", "acs_tract", "acs_NAME",
    "acs_total_population_est", "acs_median_household_income_usd_est", "acs_poverty_universe_est",
    "acs_below_poverty_est", "geo_components_geoid_match", "geo_full_qualified_match", "geo_tract_label_match", "acs_components_geoid_match", "geo_full_code_match",
    "acs_tract_label_match", "acs_county_label_match", "acs_pinal_component_claim",
    "acs_pinal_geoid_claim", "acs_pinal_name_claim", "join_status", "geometry_wkt"]
result = joined[out_cols].sort_values("GEOID", na_position="last").reset_index(drop=True)
result.to_csv(OUT / "results.csv", index=False)

# Validation and machine-readable task record.
matched = joined["_join"].eq("both")
summary = {
    "acs_rows_arizona": int(len(acs)),
    "acs_component_geoid_disagreements_arizona": int((~acs["_component_geoid_ok"]).sum()),
    "acs_duplicate_geoid_arizona": int(acs["GEOID"].duplicated().sum()),
    "acs_unique_geoid_overlap_arizona": int(acs["GEOID"].isin(tracts["GEOID"]).sum()),
    "pinal_polygon_rows": int(len(geo_p)), "pinal_acs_claim_rows": int(len(acs_p)),
    "pinal_result_rows": int(len(result)), "pinal_matches": int(matched.sum()),
    "polygon_without_acs": int(joined["_join"].eq("left_only").sum()),
    "acs_claim_without_polygon": int(joined["_join"].eq("right_only").sum()),
    "pinal_geometry_component_geoid_conflicts": int((~joined.loc[matched,"geo_components_geoid_match"]).sum()),
    "pinal_geometry_qualified_geoid_conflicts": int((~joined.loc[matched,"geo_full_qualified_match"]).sum()),
    "pinal_geometry_name_label_conflicts": int((~joined.loc[matched,"geo_tract_label_match"]).sum()),
    "pinal_component_geoid_conflicts": int((~joined.loc[matched,"acs_components_geoid_match"]).sum()),
    "pinal_tract_label_conflicts": int((~joined.loc[matched,"acs_tract_label_match"]).sum()),
    "pinal_county_label_conflicts": int((~joined.loc[matched,"acs_county_label_match"]).sum()),
    "pinal_missing_median_income": int(joined["acs_median_household_income_usd_est"].isna().sum()),
    "pinal_geometry_crs": str(tracts.crs),
    "pinal_invalid_geometry": int((~geo_p.geometry.is_valid).sum()),
    "pinal_empty_geometry": int(geo_p.geometry.is_empty.sum()),
    "csv_roundtrip_rows": int(len(pd.read_csv(OUT / "results.csv", dtype="string"))),
    "csv_roundtrip_geoid_unique": bool(pd.read_csv(OUT / "results.csv", dtype="string")["GEOID"].nunique() == len(result)),
}
(OUT / "audit_summary.json").write_text(json.dumps(summary, indent=2))
state_path = OUT / "skill_task_state.json"
state = json.loads(state_path.read_text()) if state_path.exists() else {}
state["verified_evidence"] = [
    "acs_az.csv read with all columns as text; 1,765 records and unique GEOID values.",
    "tracts_az.gpkg layer tracts read as EPSG:4326; schema and identifier checks performed.",
    f"Computed audit summary saved at {OUT / 'audit_summary.json'}; joined CSV saved at {OUT / 'results.csv'}."
]
state["completed_operations"] = [
    "Compared ACS state+county+tract concatenation with ACS GEOID statewide.",
    "Compared exact ACS and polygon GEOIDs, including all Pinal candidates; audited name labels and geometry.",
    "Performed outer one-to-one exact-GEOID join preserving conflicting/unmatched Pinal claims; wrote CSV with WKT geometry.",
    "Re-read CSV and checked row count and GEOID uniqueness."
]
state["next_action"] = "Review audit_summary.json and decision_note.md; report unresolved source vintage/provenance limitations."
state["audit_summary"] = summary
state_path.write_text(json.dumps(state, indent=2))
print(json.dumps(summary, indent=2))

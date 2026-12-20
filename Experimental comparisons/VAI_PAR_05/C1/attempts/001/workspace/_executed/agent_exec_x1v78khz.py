from pathlib import Path
import os, json, textwrap
w=Path(os.environ['AGENT_WORKSPACE'])
code=r'''#!/usr/bin/env python3
"""County-level sensitivity analysis of Florida recorded hospital beds.

Inputs are the read-only hospitals.csv and county_population.csv in
AGENT_DATA_DIR. Outputs are written beside this script / to AGENT_WORKSPACE.
Rates are recorded beds per 1,000 residents, not staffed/available beds.
"""
from pathlib import Path
import os
import pandas as pd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
OUT.mkdir(parents=True, exist_ok=True)

h = pd.read_csv(DATA / "hospitals.csv")
p = pd.read_csv(DATA / "county_population.csv")
fl = h.loc[h["state"].eq("FL")].copy()
fl["county_fips"] = pd.to_numeric(fl["county_fips"], errors="raise").astype("int64")
fl["beds"] = pd.to_numeric(fl["beds"], errors="coerce")
p = p.loc[p["state_fips"].eq(12)].copy()
p["GEOID"] = pd.to_numeric(p["GEOID"], errors="raise").astype("int64")

# Explicit, auditable eligibility choices. The broad inventory includes every
# listed facility class; acute-care-only is a narrower comparability check.
scenarios = [
    ("open_all_types_unknown_excluded", "all listed types", "OPEN only", "unknown omitted from recorded sum"),
    ("open_all_types_unknown_as_zero", "all listed types", "OPEN only", "unknown hypothetically set to 0"),
    ("all_status_all_types_unknown_excluded", "all listed types", "OPEN and CLOSED", "unknown omitted from recorded sum"),
    ("open_general_acute_unknown_excluded", "GENERAL ACUTE CARE", "OPEN only", "unknown omitted from recorded sum"),
    ("all_status_general_acute_unknown_excluded", "GENERAL ACUTE CARE", "OPEN and CLOSED", "unknown omitted from recorded sum"),
]
base = p[["GEOID", "county_name", "population_2024"]].rename(columns={"GEOID":"county_fips"}).copy()
if base["county_fips"].duplicated().any() or base["population_2024"].le(0).any():
    raise ValueError("County population keys must be unique and positive")
if set(fl.county_fips) - set(base.county_fips):
    raise ValueError("Florida hospital county FIPS not found in Florida population file")
if fl.hospital_id.duplicated().any():
    raise ValueError("Duplicate Florida hospital IDs")

rows = []
for sid, type_rule, status_rule, missing_rule in scenarios:
    x = fl.copy()
    if type_rule == "GENERAL ACUTE CARE":
        x = x.loc[x["type"].eq("GENERAL ACUTE CARE")]
    if status_rule == "OPEN only":
        x = x.loc[x["status"].eq("OPEN")]
    elif not x["status"].isin(["OPEN", "CLOSED"]).all():
        raise ValueError("Unexpected hospital status")
    g = x.groupby("county_fips").agg(
        eligible_facilities=("hospital_id", "size"),
        facilities_with_recorded_beds=("beds", "count"),
        unknown_bed_facilities=("beds", lambda s: int(s.isna().sum())),
        recorded_beds=("beds", "sum"),
    )
    # Pandas sum of all-missing groups is 0; preserve recorded sum semantics.
    z = base.merge(g, how="left", left_on="county_fips", right_index=True)
    for col in ["eligible_facilities", "facilities_with_recorded_beds", "unknown_bed_facilities"]:
        z[col] = z[col].fillna(0).astype("int64")
    z["recorded_beds"] = z["recorded_beds"].fillna(0.0)
    if sid == "open_all_types_unknown_as_zero":
        # Explicit zero-imputation scenario; arithmetic matches a sum of observed
        # bed values, while unknown facilities remain counted and flagged.
        z["recorded_beds"] = z["recorded_beds"].astype(float)
    z["scenario"] = sid
    z["facility_type_rule"] = type_rule
    z["operating_status_rule"] = status_rule
    z["unknown_bed_rule"] = missing_rule
    z["rate_per_1000"] = z["recorded_beds"] / z["population_2024"] * 1000
    z["rank_high_to_low"] = z["rate_per_1000"].rank(method="min", ascending=False).astype(int)
    rows.append(z)

out = pd.concat(rows, ignore_index=True)
base_rate = out.loc[out.scenario.eq("open_all_types_unknown_excluded"),
                    ["county_fips", "rate_per_1000", "rank_high_to_low"]].rename(
                        columns={"rate_per_1000":"baseline_rate_per_1000", "rank_high_to_low":"baseline_rank"})
out = out.merge(base_rate, on="county_fips", how="left", validate="many_to_one")
out["rate_change_vs_open_all_types"] = out["rate_per_1000"] - out["baseline_rate_per_1000"]
out["rank_change_vs_open_all_types"] = out["rank_high_to_low"] - out["baseline_rank"]
out = out.rename(columns={"county_fips":"GEOID", "county_name":"county"})
cols = ["GEOID", "county", "population_2024", "scenario", "facility_type_rule",
        "operating_status_rule", "unknown_bed_rule", "eligible_facilities",
        "facilities_with_recorded_beds", "unknown_bed_facilities", "recorded_beds",
        "rate_per_1000", "rank_high_to_low", "baseline_rate_per_1000", "baseline_rank",
        "rate_change_vs_open_all_types", "rank_change_vs_open_all_types"]
out = out[cols].sort_values(["scenario", "rank_high_to_low", "county"], kind="stable")

# Validation gates: expected geography, census population, reconciliation.
assert len(p) == 67 and out.groupby("scenario").GEOID.nunique().eq(67).all()
assert int(fl.shape[0]) == 349 and int(fl.status.eq("OPEN").sum()) == 342
assert int(fl.beds.isna().sum()) == 7
assert int(fl.loc[fl.status.eq("OPEN"), "beds"].isna().sum()) == 7
assert out.loc[out.scenario.eq("open_all_types_unknown_excluded"), "recorded_beds"].sum() == fl.loc[fl.status.eq("OPEN"), "beds"].sum()
# Missing-as-zero changes no county rate, because no bed-count replacements are known.
a = out[out.scenario.eq("open_all_types_unknown_excluded")].sort_values("GEOID")
b = out[out.scenario.eq("open_all_types_unknown_as_zero")].sort_values("GEOID")
assert (a.rate_per_1000.to_numpy() == b.rate_per_1000.to_numpy()).all()
out.to_csv(OUT / "results.csv", index=False, float_format="%.6f")

# A compact inspectable record of data, method, completion and known limitations.
state = {
  "objective": "Compare Florida county recorded hospital-bed rates under bed-missingness and operating-status scenarios.",
  "definitions": {"rate": "recorded bed count / county 2024 population * 1000", "primary": "all listed facility types, OPEN records, sum known beds only", "missing": "unknown is not observed zero; zero-imputation shown as an explicitly hypothetical scenario", "status": "OPEN-only primary; OPEN+CLOSED sensitivity"},
  "inputs": [
    {"path": str(DATA/"hospitals.csv"), "observed": "1,703 facilities, includes 349 Florida records; source field includes state agency and other URLs; inventory reference date not supplied"},
    {"path": str(DATA/"county_population.csv"), "observed": "2024 population; 67 Florida counties; total 23,372,215"},
    {"path": str(DATA/"counties.geojson"), "observed": "county boundaries present; county-level attribution uses hospital county_fips and population GEOID; geometry not needed for tabulation"}
  ],
  "method": "FIPS county aggregation; scenario rates and descending ranks; compare broad all-listed-type inventory to GENERAL ACUTE CARE-only and OPEN-only to OPEN+CLOSED.",
  "verified_evidence": {"Florida hospital records": 349, "open": 342, "closed": 7, "open_unknown_beds": 7, "all_status_known_beds": 72088, "open_known_beds": 71334, "county_scenarios": 5},
  "artifacts": [str(OUT/"results.csv"), str(OUT/"analysis.py")],
  "unresolved_assumptions": ["No valid imputation or finite upper bound for unknown bed counts is available.", "Recorded bed counts and status date/definitions are not supplied; not equivalent to staffed, staffed-and-available beds.", "Facility type classes are not operationally interchangeable; broad inventory is paired with acute-only sensitivity."],
  "validation": ["67 counties per scenario", "facility FIPS all match Florida population GEOIDs", "349 FL records reconcile to 342 OPEN + 7 CLOSED", "OPEN unknown bed rows=7", "OPEN all-type known beds sum=71,334", "unknown-as-zero and unknown-excluded rates equal, as expected"],
  "next_action": "Interpret results as recorded-capacity comparison only; avoid availability claims."
}
(OUT / "skill_task_state.json").write_text(__import__("json").dumps(state, indent=2)+"\n")
print(f"wrote {OUT/'results.csv'} ({len(out)} rows), validated {out.scenario.nunique()} scenarios")
'''
(w/'analysis.py').write_text(code)
print(w/'analysis.py')
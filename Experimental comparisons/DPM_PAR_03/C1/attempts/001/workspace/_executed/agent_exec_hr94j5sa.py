p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'); s=open(p).read(); start=s.index('geo = tracts.loc['); end=s.index('# Global identifier and coverage audit')
block='''geo = tracts.loc[(tracts["STATEFP"].eq("04")) & (tracts["COUNTYFP"].eq("021"))].copy()
geo["geo_component_GEOID"] = geo["STATEFP"] + geo["COUNTYFP"] + geo["TRACTCE"]
geo["geo_geoid_agrees_with_components"] = geo["GEOID"].eq(geo["geo_component_GEOID"])
if not geo["geo_geoid_agrees_with_components"].all():
    raise ValueError("Pinal geography GEOID disagrees with its state/county/tract components")
if geo.duplicated(["STATEFP", "COUNTYFP", "TRACTCE"]).any():
    raise ValueError("Pinal geography compound keys are not unique")
if valid.duplicated(["state", "county", "tract"]).any():
    raise ValueError("Consistent Pinal ACS compound keys are not unique")

# Rename both sources up front so raw identifiers stay distinguishable.
geo = geo.rename(columns={"STATEFP": "geo_state", "COUNTYFP": "geo_county",
                          "TRACTCE": "geo_tract", "GEOID": "geo_GEOID"})
acs_rename = {"NAME": "acs_NAME", "state": "acs_state", "county": "acs_county",
              "tract": "acs_tract", "GEOID": "acs_GEOID"}
valid_out = valid.rename(columns=acs_rename)
acs_cols = ["acs_NAME", "total_population_est", "median_household_income_usd_est",
            "poverty_universe_est", "below_poverty_est", "acs_state", "acs_county", "acs_tract",
            "acs_GEOID", "acs_component_geoid", "acs_geoid_agrees_with_components"]
joined = geo.merge(
    valid_out[acs_cols], how="left",
    left_on=["geo_state", "geo_county", "geo_tract"],
    right_on=["acs_state", "acs_county", "acs_tract"],
    validate="one_to_one", indicator=True,
)
joined["match_status"] = joined["_merge"].map({"both": "matched", "left_only": "tract_without_acs"}).astype("string")
joined["identifier_agreement"] = joined["_merge"].map({"both": "all_supplied_ids_agree", "left_only": "no_acs_compound_key_match"}).astype("string")
matched_tuples = set(map(tuple, joined.loc[joined["_merge"].eq("both"), ["acs_state", "acs_county", "acs_tract"]].itertuples(index=False, name=None)))
unmatched = cand.loc[~cand.apply(
    lambda r: (r["state"], r["county"], r["tract"]) in matched_tuples and bool(r["acs_geoid_agrees_with_components"]), axis=1
)].copy()
# Keep unmatched/conflicting candidate rows in results rather than dropping them.
if len(unmatched):
    extra = pd.DataFrame(index=range(len(unmatched)))
    for col in ["geo_state", "geo_county", "geo_tract", "geo_GEOID", "geo_component_GEOID"]:
        extra[col] = pd.Series(pd.NA, index=extra.index, dtype="string")
    extra["geo_geoid_agrees_with_components"] = pd.Series(pd.NA, index=extra.index, dtype="boolean")
    for source, target in [("NAME", "acs_NAME"), ("state", "acs_state"), ("county", "acs_county"),
                           ("tract", "acs_tract"), ("GEOID", "acs_GEOID"),
                           ("acs_component_geoid", "acs_component_geoid"),
                           ("acs_geoid_agrees_with_components", "acs_geoid_agrees_with_components")]:
        extra[target] = unmatched[source].reset_index(drop=True)
    for col in ["total_population_est", "median_household_income_usd_est", "poverty_universe_est", "below_poverty_est"]:
        extra[col] = unmatched[col].reset_index(drop=True)
    conflict = (~unmatched["acs_geoid_agrees_with_components"] | ~unmatched["state"].eq("04") | ~unmatched["county"].eq("021")).reset_index(drop=True)
    extra["match_status"] = conflict.map({True: "identifier_conflict", False: "acs_without_tract_geometry"}).astype("string")
    extra["identifier_agreement"] = conflict.map({True: "conflicting_supplied_ids", False: "consistent_ids_but_no_geometry_match"}).astype("string")
    joined = pd.concat([joined, extra], ignore_index=True, sort=False)
joined = joined.drop(columns=[c for c in ["_merge", "geometry"] if c in joined.columns])
joined["_sort_key"] = joined["geo_GEOID"].fillna(joined["acs_GEOID"])
joined = joined.sort_values("_sort_key", kind="stable").drop(columns="_sort_key")
joined.to_csv(OUT / "results.csv", index=False)

'''
open(p,'w').write(s[:start]+block+s[end:])
print('rewritten',len(s),len(s[:start]+block+s[end:]))
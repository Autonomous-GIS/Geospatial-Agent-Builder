import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('joined["acs_components_geoid_match"] =', 'joined["geo_components_geoid_match"] = (joined["state_geo"].fillna("") + joined["county_geo"].fillna("") + joined["tract_geo"].fillna("")) == joined["GEOID_geo"]\njoined["geo_full_qualified_match"] = joined["GEOIDFQ_geo"] == ("1400000US" + joined["GEOID_geo"].fillna(""))\njoined["acs_components_geoid_match"] =')
s=s.replace('checks = [r["acs_components_geoid_match"], r["acs_tract_label_match"],', 'checks = [r["geo_components_geoid_match"], r["geo_full_qualified_match"],\n              r["acs_components_geoid_match"], r["acs_tract_label_match"],')
s=s.replace('"acs_components_geoid_match", "geo_full_code_match",', '"geo_components_geoid_match", "geo_full_qualified_match", "acs_components_geoid_match", "geo_full_code_match",')
s=s.replace('"pinal_component_geoid_conflicts": int((~joined.loc[matched,"acs_components_geoid_match"]).sum()),', '"pinal_geometry_component_geoid_conflicts": int((~joined.loc[matched,"geo_components_geoid_match"]).sum()),\n    "pinal_geometry_qualified_geoid_conflicts": int((~joined.loc[matched,"geo_full_qualified_match"]).sum()),\n    "pinal_component_geoid_conflicts": int((~joined.loc[matched,"acs_components_geoid_match"]).sum()),')
p.write_text(s)
print('updated', 'geo_components_geoid_match' in s)
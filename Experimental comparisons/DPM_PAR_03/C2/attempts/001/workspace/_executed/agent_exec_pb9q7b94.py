import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py';s=p.read_text()
s=s.replace('joined["geo_full_qualified_match"] = joined["GEOIDFQ_geo"] == ("1400000US" + joined["GEOID_geo"].fillna(""))\njoined["acs_components_geoid_match"] =', '''joined["geo_full_qualified_match"] = joined["GEOIDFQ_geo"] == ("1400000US" + joined["GEOID_geo"].fillna(""))
def parse_geo_tract_label(value):
    m = re.fullmatch(r"Census Tract (.+)", str(value))
    return m.group(1) if m else None
joined["geo_tract_label_match"] = joined.apply(
    lambda r: tract_display(r["tract_geo"]) == parse_geo_tract_label(r["tract_name_geo"])
    if pd.notna(r.get("tract_geo")) and pd.notna(r.get("tract_name_geo")) else False, axis=1)
joined["acs_components_geoid_match"] =''')
s=s.replace('checks = [r["geo_components_geoid_match"], r["geo_full_qualified_match"],\n              r["acs_components_geoid_match"]', 'checks = [r["geo_components_geoid_match"], r["geo_full_qualified_match"],\n              r["geo_tract_label_match"], r["acs_components_geoid_match"]')
s=s.replace('"geo_components_geoid_match", "geo_full_qualified_match", "acs_components_geoid_match",', '"geo_components_geoid_match", "geo_full_qualified_match", "geo_tract_label_match", "acs_components_geoid_match",')
s=s.replace('"pinal_geometry_qualified_geoid_conflicts": int((~joined.loc[matched,"geo_full_qualified_match"]).sum()),', '"pinal_geometry_qualified_geoid_conflicts": int((~joined.loc[matched,"geo_full_qualified_match"]).sum()),\n    "pinal_geometry_name_label_conflicts": int((~joined.loc[matched,"geo_tract_label_match"]).sum()),')
p.write_text(s)
print('patched')
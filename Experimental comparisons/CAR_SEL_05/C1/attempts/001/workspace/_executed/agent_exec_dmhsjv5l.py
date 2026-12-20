import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace('import matplotlib.pyplot as plt\n','import matplotlib.pyplot as plt\nimport shapely\n')
s=s.replace('county_proj = counties.to_crs(CRS)\ncounty_proj["county_area_sqmi"]', '''county_proj = counties.to_crs(CRS)
# Check supplied county attribution against the polygon containing each segment midpoint.
# Retain county_geoid for aggregation, but disclose modest boundary-key mismatch.
county_geometry = dict(zip(county_proj["GEOID"], county_proj.geometry))
midpoints = shapely.line_interpolate_point(road_proj.geometry.array, 0.5, normalized=True)
assigned_geometry = [county_geometry[key] for key in road_proj["county_geoid"]]
midpoint_in_assigned = shapely.covers(assigned_geometry, midpoints)
outside_count = int((~midpoint_in_assigned).sum())
outside_miles = float(road_proj.loc[~midpoint_in_assigned, "mapped_road_miles"].sum())
county_proj["county_area_sqmi"]''')
s=s.replace('Road and polygon vintages are not supplied; the population table is for 2024. Results depend on source completeness and county attribution.','Road and polygon vintages are not supplied; the population table is for 2024. A midpoint check found {outside_count:,} features ({outside_count/len(roads):.2%}) with {outside_miles:,.0f} mapped miles ({outside_miles/road_proj.mapped_road_miles.sum():.2%}) outside the polygon matching their source county key. We retain the supplied county assignments; these boundary mismatches may slightly affect county totals. Results also depend on source completeness.')
s=s.replace('print(f"density range {vmin:.2f} to {vmax:.2f}; projected county area total {out.county_area_sqmi.sum():.1f} sq mi")','print(f"density range {vmin:.2f} to {vmax:.2f}; projected county area total {out.county_area_sqmi.sum():.1f} sq mi")\nprint(f"midpoint QC: {outside_count:,} lines ({outside_miles:,.0f} mi) outside assigned county polygons")')
p.write_text(s)
print('updated script')

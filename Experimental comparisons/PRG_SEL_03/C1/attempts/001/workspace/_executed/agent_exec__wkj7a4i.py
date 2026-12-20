import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace('    county = match.to_crs(METRIC_CRS).geometry.iloc[0]\n', '    target_geoid = str(match["GEOID"].iloc[0])\n    county = match.to_crs(METRIC_CRS).geometry.iloc[0]\n')
s=s.replace('[*ROAD_COLUMNS, "county_name", "county_geoid", "within_county_length_m"]', '[*ROAD_COLUMNS, "county_name", "intersected_county_geoid", "within_county_length_m"]')
s=s.replace('    out["intersected_county_geoid"] = COUNTY_STATEFP + "027"', '    out["intersected_county_geoid"] = target_geoid')
open(p,'w').write(s)
print('updated')
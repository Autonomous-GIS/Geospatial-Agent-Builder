from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'terrain_cover_pipeline.py'
s=p.read_text().replace('-> tuple[dict, str]:','-> tuple[dict, str, str]:').replace('return feature["geometry"], crs','return feature["geometry"], crs, str(p.get("GEOID", state_fips + str(p.get("COUNTYFP", ""))))').replace('county_geom, county_crs = find_county(counties_path, county, state_fips)','county_geom, county_crs, county_geoid = find_county(counties_path, county, state_fips)')
start='"county_geoid": f"{state_fips}{next((str(p.get(\'COUNTYFP\')) for ft in json.load(open(counties_path, encoding=\'utf-8\')).get(\'features\', []) if ft.get(\'properties\', {}).get(\'NAME\',\'\').casefold()==county.casefold() and str(ft.get(\'properties\',{}).get(\'STATEFP\',\'\'))==state_fips), \'\')}",'
s=s.replace(start,'"county_geoid": county_geoid,')
p.write_text(s)
print('fixed geoid?', 'county_geoid": county_geoid' in s)
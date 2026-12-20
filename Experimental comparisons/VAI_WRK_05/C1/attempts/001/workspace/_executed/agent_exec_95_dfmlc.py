from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text(); s=s.replace('counties["area_km2"] = counties.to_crs(ROAD_CRS).geometry.area / 1e6','''# CENSUSAREA is the supplied Census land-area field in square miles;
    # avoid treating water area in polygon geometries as land area.
    counties["area_km2"] = pd.to_numeric(counties.CENSUSAREA) * 2.589988110336''')
s=s.replace('"county_land_area_km2": area,','"county_land_area_km2": area,')
p.write_text(s)
print('patched')
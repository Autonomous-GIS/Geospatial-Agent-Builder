import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'; s=open(p).read(); s=s.replace('"land_area_km2": float(geom.area / 1e6),','"land_area_km2": float(tract_m.loc[idx, "ALAND"] / 1e6),')
s=s.replace('"open_facilities_within_10km": n_open,\n        "nearest_open_facility_km"', '"open_facilities_within_10km": n_open,\n        "open_facilities_with_known_beds_within_10km": int(local["beds"].notna().sum()),\n        "nearest_open_facility_km"')
s=s.replace('cols = ["GEOID", "tract_name", "population_est", "land_area_km2", "open_facilities_within_10km",\n        "nearest_open_facility_km"', 'cols = ["GEOID", "tract_name", "population_est", "land_area_km2", "open_facilities_within_10km",\n        "open_facilities_with_known_beds_within_10km", "nearest_open_facility_km"')
open(p,'w').write(s)
import runpy
runpy.run_path(p,run_name='__main__')
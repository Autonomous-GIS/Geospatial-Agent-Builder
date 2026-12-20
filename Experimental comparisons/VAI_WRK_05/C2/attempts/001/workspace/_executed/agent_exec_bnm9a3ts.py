import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'
s=open(p).read().replace("area_km2 = {k:v.area/1e6 for k,v in polys.items()}","# CENSUSAREA is Census land area in square miles; use land area rather than\n# polygon area including water for road-density denominators.\ncounty_area = counties.set_index('GEOID')['CENSUSAREA'].astype(float)\narea_km2 = {k:float(county_area.loc[k])*2.589988110336 for k in TARGET}")
open(p,'w').write(s)
print('changed', 'CENSUSAREA' in s)
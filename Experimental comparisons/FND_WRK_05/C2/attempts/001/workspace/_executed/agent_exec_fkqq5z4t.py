import os,sys,subprocess
from pathlib import Path
import pandas as pd, geopandas as gpd, numpy as np
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
r=pd.read_csv(W/'results.csv',dtype={'county_fips':str})
for _,x in r.iterrows():
 assert np.isclose(x.open_hospitals_per_100k_population,x.open_hospitals_recorded/x.population_2024_persons*1e5,atol=5e-5)
 assert np.isclose(x.recorded_beds_per_1000_population,x.beds_recorded_sum/x.population_2024_persons*1e3,atol=5e-5)
 assert np.isclose(x.road_km_per_1000_population,x.mapped_road_length_km_clipped/x.population_2024_persons*1e3,atol=5e-5)
 assert np.isclose(x.road_km_per_sq_km_land,x.mapped_road_length_km_clipped/x.land_area_km2,atol=5e-5)
print('rate identities within 0.00005 rounding tolerance: passed')
c=gpd.read_file(D/'counties.geojson'); c['GEOID']=c.GEOID.astype(str).str.zfill(5); c=c[c.GEOID.isin(r.county_fips)].to_crs('EPSG:5070')
print('pairwise intersection areas km2')
for i in range(len(c)):
 for j in range(i+1,len(c)):
  print(c.iloc[i].GEOID,c.iloc[j].GEOID,round(c.iloc[i].geometry.intersection(c.iloc[j].geometry).area/1e6,9))
q=subprocess.run([sys.executable,str(W/'analysis.py')],capture_output=True,text=True)
print('script_exit',q.returncode,'conservation',[z for z in q.stdout.splitlines() if 'Road length sum' in z]); print(q.stderr[:500])
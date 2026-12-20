import geopandas as gpd, os, pandas as pd
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); base=Path(os.environ['AGENT_DATA_DIR'])
tract=gpd.read_file(base/'lancaster_2020_population_tracts.gpkg').to_crs('EPSG:26918')
d=pd.read_csv(ws/'tract_exposure_comparison.csv')
for _,r in tract.merge(d,on='GEOID').query('reconstructed_area_fraction>0').iterrows():
 print(r.GEOID,'gross_m2',r.geometry.area,'ALAND',int(r.ALAND),'AWATER',int(r.AWATER),'water_share_ALAND_AWATER',int(r.AWATER)/(int(r.ALAND)+int(r.AWATER)) if int(r.ALAND)+int(r.AWATER) else None, 'geometry_delta_pct',(r.geometry.area-(int(r.ALAND)+int(r.AWATER)))/(int(r.ALAND)+int(r.AWATER))*100, 'pop',r.P1_001N)

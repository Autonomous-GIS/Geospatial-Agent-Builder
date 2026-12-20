import geopandas as gpd, os, pandas as pd
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
tract=gpd.read_file(base/'lancaster_2020_population_tracts.gpkg').to_crs('EPSG:26918')
d=pd.read_csv(ws/'tract_exposure_comparison.csv',dtype={'GEOID':str})
tract['GEOID']=tract.GEOID.astype(str)
for _,r in tract.merge(d,on='GEOID').query('reconstructed_area_fraction>0').iterrows():
 print(r.GEOID,'gross_m2',round(r.geometry.area),'ALAND',int(r.ALAND),'AWATER',int(r.AWATER),'water_share_pct',round(int(r.AWATER)/(int(r.ALAND)+int(r.AWATER))*100,3) if int(r.ALAND)+int(r.AWATER) else None,'geometry_delta_pct',round((r.geometry.area-(int(r.ALAND)+int(r.AWATER)))/(int(r.ALAND)+int(r.AWATER))*100,3),'pop',int(r.P1_001N))

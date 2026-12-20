import pandas as pd, os
h=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
m=h[(h.state=='FL')&(h.county=='Miami-Dade')]
print('types',m.type.value_counts(dropna=False).to_dict()); print('status',m.status.value_counts(dropna=False).to_dict()); print(m[['hospital_id','name','type','status','beds']].to_string(index=False))
import geopandas as gpd
tr=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_fl.gpkg'))
mi=tr[(tr.STATEFP.astype(str).str.zfill(2)=='12')&(tr.COUNTYFP.astype(str).str.zfill(3)=='086')]
print('tracts',len(mi),'CRS',tr.crs,'GEOID sample',mi.GEOID.head().tolist(),'intpt',mi[['INTPTLAT','INTPTLON']].head().values.tolist())
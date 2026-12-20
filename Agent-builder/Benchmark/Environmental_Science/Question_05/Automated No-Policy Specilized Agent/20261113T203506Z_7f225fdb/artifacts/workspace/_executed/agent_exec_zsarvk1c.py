import os, numpy as np, pandas as pd, geopandas as gpd, rasterio, json
from pathlib import Path
from scipy.stats import spearmanr
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
t=gpd.read_file(D/'epa_2024_training_sites.gpkg'); v=gpd.read_file(D/'epa_2024_withheld_sites.gpkg')
with rasterio.open(D/'epa_2024_idw_8_neighbors.tif') as r:
 p=np.array([x[0] for x in r.sample([(g.x,g.y) for g in v.to_crs(r.crs).geometry])])
tr=t.to_crs(5070); te=v.to_crs(5070)
from scipy.spatial import cKDTree
d,_=cKDTree(np.c_[tr.geometry.x,tr.geometry.y]).query(np.c_[te.geometry.x,te.geometry.y]); d=d/1000
e=p-v.pm25_ug_m3.values; ae=np.abs(e)
print('abs error quantiles',np.quantile(ae,[0,.5,.75,.9,1]), 'abs>.5',sum(ae>.5),'abs>1',sum(ae>1),'signed positive',sum(e>0))
print('distance bins',pd.cut(d,[0,10,25,50,200],right=False).value_counts().sort_index().to_dict())
print('errors > distance table')
print(pd.DataFrame({'distance_km':d,'error':e,'abs_error':ae}).sort_values('distance_km').round(2).to_string(index=False))
print('Spearman distance/abs error',spearmanr(d,ae))
print('prefix counts train/test',t.site_id.str[:2].value_counts().sort_index().to_dict(),v.site_id.str[:2].value_counts().sort_index().to_dict())
# Check both rasters at test observations compare performance for context
with rasterio.open(D/'epa_2024_idw_4_neighbors.tif') as r:
 p4=np.array([x[0] for x in r.sample([(g.x,g.y) for g in v.to_crs(r.crs).geometry])])
for name,z in [('4-neighbor',p4),('8-neighbor',p)]:
 r=z-v.pm25_ug_m3.values
 print(name,'bias',round(r.mean(),3),'MAE',round(np.abs(r).mean(),3),'RMSE',round(np.mean(r*r)**.5,3),'r2',round(1-((r*r).sum()/((v.pm25_ug_m3-v.pm25_ug_m3.mean())**2).sum()),3))

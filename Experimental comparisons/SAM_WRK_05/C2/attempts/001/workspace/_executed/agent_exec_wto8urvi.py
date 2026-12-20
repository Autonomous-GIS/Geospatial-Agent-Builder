import os, geopandas as gpd,pandas as pd,numpy as np,json
from pathlib import Path
from scipy.spatial import cKDTree
from shapely.geometry import Point
b=Path(os.environ['AGENT_DATA_DIR']);w=Path(os.environ['AGENT_WORKSPACE'])
t=gpd.read_file(b/'tracts_az.gpkg');a=pd.read_csv(b/'acs_az.csv',dtype={'GEOID':str});h=pd.read_csv(b/'hospitals.csv')
p=t[t.COUNTYFP.astype(str).str.zfill(3)=='021'].merge(a,on='GEOID',validate='one_to_one',suffixes=('_geom','_acs'))
p['rate']=p.below_poverty_est/p.poverty_universe_est.replace(0,np.nan)
haz=h[h.status.str.upper().eq('OPEN') & h.state.str.upper().eq('AZ')].copy()
fac=gpd.GeoDataFrame(haz,geometry=gpd.points_from_xy(haz.longitude,haz.latitude),crs=4326).to_crs(26912)
pr=p.to_crs(26912); c=pr.geometry.centroid
D,I=cKDTree(np.c_[fac.geometry.x,fac.geometry.y]).query(np.c_[c.x,c.y])
p['calc_km']=D/1000
q=p.rate.quantile(.75); p['eligible']=(p.rate>=q)&(p.calc_km>30)
out=gpd.read_file(w/'clusters.gpkg'); s=pd.read_csv(w/'cluster_summary.csv')
print('tracts',len(p),'join missing',p.total_population_est.isna().sum(),'rate valid',p.rate.notna().sum(),'q75',q,'AZ open',len(haz))
print('independent screen',p[p.eligible][['GEOID','NAME_geom','rate','calc_km']].to_string(index=False))
print('output matching geoids',set(out.GEOID)==set(p[p.eligible].GEOID),'distance max discrepancy',max(abs(out.set_index('GEOID').nearest_open_km-p.set_index('GEOID').calc_km).loc[out.GEOID]))
print('facility types',out[['GEOID','nearest_hospital_type','nearest_hospital_county','nearest_hospital_id']].to_string(index=False))
print('file note words',len((w/'decision_note.md').read_text().split()))

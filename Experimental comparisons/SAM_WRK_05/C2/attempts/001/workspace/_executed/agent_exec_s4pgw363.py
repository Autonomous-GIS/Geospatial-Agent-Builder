import pandas as pd, os
from pathlib import Path
h=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv')
print(h.state.value_counts(dropna=False).head(10).to_dict())
# find nearest hospital details to target geos calculated UTM
import geopandas as gpd,numpy as np
from scipy.spatial import cKDTree
b=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(b/'tracts_az.gpkg');a=pd.read_csv(b/'acs_az.csv',dtype={'GEOID':str});p=g[g.COUNTYFP=='021'].merge(a,on='GEOID',suffixes=('_g','_a')).to_crs(26912)
h=h[(h.status=='OPEN') & h.latitude.notna()]; hg=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(26912)
for geoid in ['04021002200','04021002400','04021941402','04021941401']:
 row=p[p.GEOID==geoid].iloc[0]; pt=row.geometry.centroid
 ds=np.hypot(hg.geometry.x-pt.x,hg.geometry.y-pt.y); i=ds.argmin();print(geoid, 'name',row.NAME_g,'nearest',hg.iloc[i][['hospital_id','name','county','type','latitude','longitude']].to_dict(),'km',ds.iloc[i]/1000)

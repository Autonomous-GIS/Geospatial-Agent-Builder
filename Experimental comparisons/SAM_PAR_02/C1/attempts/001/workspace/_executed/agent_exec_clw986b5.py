import os, numpy as np, pandas as pd, geopandas as gpd, shapely, scipy
from shapely.geometry import box
from scipy.stats import pearsonr, spearmanr
root=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
h=pd.read_csv(root+'/hospitals.csv')
c=gpd.read_file(root+'/counties.geojson')
county=c.loc[c['GEOID'].astype(str)=='48201'].copy()
if county.empty: raise ValueError('Harris County GEOID 48201 not found')
county=county.to_crs('EPSG:32615')
W=county.geometry.union_all() if hasattr(county.geometry,'union_all') else county.geometry.unary_union
# all recorded hospitals whose stated county and state match; retain all statuses and facility types
sub=h[(h.state.astype(str).str.upper()=='TX') & (h.county.astype(str).str.upper()=='HARRIS')].copy()
sub['latitude']=pd.to_numeric(sub.latitude,errors='coerce'); sub['longitude']=pd.to_numeric(sub.longitude,errors='coerce')
sub=sub.dropna(subset=['latitude','longitude'])
pts=gpd.GeoDataFrame(sub,geometry=gpd.points_from_xy(sub.longitude,sub.latitude),crs='EPSG:4326').to_crs('EPSG:32615')
inside=pts.geometry.map(W.covers)
n_source=len(pts); n_out=int((~inside).sum()); pts=pts.loc[inside].copy()
print('source candidate',n_source,'outside',n_out,'in',len(pts),'statuses',pts.status.value_counts(dropna=False).to_dict(),'types',pts.type.nunique(),'duplicates',pts.geometry.duplicated().sum())
print('area km2',W.area/1e6,'bounds',W.bounds,'versions',gpd.__version__,shapely.__version__,scipy.__version__)

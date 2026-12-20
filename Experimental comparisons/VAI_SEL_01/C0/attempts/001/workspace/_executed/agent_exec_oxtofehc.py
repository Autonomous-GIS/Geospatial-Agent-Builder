import os, numpy as np, pandas as pd, geopandas as gpd
from scipy.spatial import cKDTree
root=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
h=pd.read_csv(os.path.join(root,'hospitals.csv'))
tracts=gpd.read_file(os.path.join(root,'tracts_az.gpkg'))
tracts=tracts[(tracts.STATEFP=='04')&(tracts.COUNTYFP=='013')].copy()
# Use Census-provided internal point coordinates as a consistent in-tract neighborhood proxy.
pts=gpd.GeoDataFrame(tracts[['GEOID','NAME','NAMELSAD']].copy(),geometry=gpd.points_from_xy(tracts.INTPTLON.astype(float),tracts.INTPTLAT.astype(float)),crs='EPSG:4326').to_crs('EPSG:26912')
xy=np.column_stack([pts.geometry.x,pts.geometry.y])
openaz=h[(h.state=='AZ')&(h.status=='OPEN')].copy()
acute=openaz[openaz.type=='GENERAL ACUTE CARE'].copy()
def hosp_xy(df):
    return gpd.GeoDataFrame(df,geometry=gpd.points_from_xy(df.longitude,df.latitude),crs='EPSG:4326').to_crs('EPSG:26912')[['geometry']].geometry

def dist_count(df, radii=(10000,25000)):
    hp=hosp_xy(df); arr=np.column_stack([hp.x,hp.y]); tree=cKDTree(arr)
    d,_=tree.query(xy,k=1)
    counts={r:np.array([len(v) for v in tree.query_ball_point(xy,r)]) for r in radii}
    return d/1000,counts
all_d, all_c=dist_count(openaz)
acute_d, acute_c=dist_count(acute)
res=pts[['GEOID','NAME','NAMELSAD']].copy()
res['tract_internal_point_lat']=tracts.INTPTLAT.astype(float).values
res['tract_internal_point_lon']=tracts.INTPTLON.astype(float).values
res['nearest_open_hospital_km']=all_d
res['open_hospitals_within_10km']=all_c[10000]
res['open_hospitals_within_25km']=all_c[25000]
res['nearest_open_general_acute_hospital_km']=acute_d
res['open_general_acute_within_10km']=acute_c[10000]
res['open_general_acute_within_25km']=acute_c[25000]
# Priority ranks: rank 1 denotes least measured access for each metric.
res['priority_rank_nearest_any_open']=res.nearest_open_hospital_km.rank(method='min',ascending=False).astype(int)
res['priority_rank_nearest_open_acute']=res.nearest_open_general_acute_hospital_km.rank(method='min',ascending=False).astype(int)
res['priority_rank_open_count_10km']=res.open_hospitals_within_10km.rank(method='min',ascending=True).astype(int)
res['priority_rank_open_count_25km']=res.open_hospitals_within_25km.rank(method='min',ascending=True).astype(int)
res['priority_rank_acute_count_10km']=res.open_general_acute_within_10km.rank(method='min',ascending=True).astype(int)
res['priority_rank_acute_count_25km']=res.open_general_acute_within_25km.rank(method='min',ascending=True).astype(int)
res=res.sort_values('priority_rank_nearest_any_open').drop(columns=[])
path=os.path.join(out,'maricopa_indicator_comparison.csv'); res.to_csv(path,index=False,float_format='%.3f')
print(path, len(res)); print(res.iloc[[0,1,2,-1]][['GEOID','nearest_open_hospital_km','nearest_open_general_acute_hospital_km','open_hospitals_within_10km','open_hospitals_within_25km','priority_rank_nearest_any_open']].to_string(index=False))
for col in ['nearest_open_hospital_km','nearest_open_general_acute_hospital_km','open_hospitals_within_10km','open_hospitals_within_25km','open_general_acute_within_10km','open_general_acute_within_25km']:
 print(col, res[col].describe(percentiles=[.5,.9,.95]).to_dict())

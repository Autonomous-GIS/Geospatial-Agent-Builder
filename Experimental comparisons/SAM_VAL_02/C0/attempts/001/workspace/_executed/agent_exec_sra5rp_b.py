import geopandas as gpd, pandas as pd, numpy as np, os
from scipy.spatial import cKDTree
from shapely.geometry import Point
base=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
tr=gpd.read_file(os.path.join(base,'tracts_az.gpkg'))
tract=tr[(tr.STATEFP=='04')&(tr.COUNTYFP=='013')].copy().reset_index(drop=True)
h=pd.read_csv(os.path.join(base,'hospitals.csv'))
haz=h[(h.state=='AZ')&(h.status.str.upper()=='OPEN')].copy().reset_index(drop=True)
crs='EPSG:26912'
tractp=tract.to_crs(crs)
hp=gpd.GeoDataFrame(haz,geometry=gpd.points_from_xy(haz.longitude,haz.latitude),crs='EPSG:4326').to_crs(crs)
methods={}
methods['centroid']=tractp.geometry.centroid
methods['point_on_surface']=tractp.geometry.representative_point()
methods['census_internal_point']=gpd.GeoSeries(gpd.points_from_xy(pd.to_numeric(tract.INTPTLON),pd.to_numeric(tract.INTPTLAT)),crs='EPSG:4326').to_crs(crs)
tree=cKDTree(np.c_[hp.geometry.x,hp.geometry.y])
out=pd.DataFrame({'GEOID':tract.GEOID,'NAME':tract.NAMELSAD})
for method,pts in methods.items():
    dd,ix=tree.query(np.c_[pts.x,pts.y],k=1)
    out[method+'_distance_km']=dd/1000
    out[method+'_hospital_id']=haz.hospital_id.iloc[ix].to_numpy()
    out[method+'_hospital_name']=haz.name.iloc[ix].to_numpy()
    out[method+'_hospital_type']=haz.type.iloc[ix].to_numpy()
    out[method+'_x_lon']=pts.to_crs('EPSG:4326').x.to_numpy()
    out[method+'_y_lat']=pts.to_crs('EPSG:4326').y.to_numpy()
# Differences relative to centroid & range
out['point_on_surface_minus_centroid_km']=out.point_on_surface_distance_km-out.centroid_distance_km
out['census_internal_minus_centroid_km']=out.census_internal_point_distance_km-out.centroid_distance_km
out['max_minus_min_km']=out[['centroid_distance_km','point_on_surface_distance_km','census_internal_point_distance_km']].max(axis=1)-out[['centroid_distance_km','point_on_surface_distance_km','census_internal_point_distance_km']].min(axis=1)
# Save
path=os.path.join(ws,'tract_distance_sensitivity.csv'); out.to_csv(path,index=False,float_format='%.6f')
print('saved',path,'rows',len(out),'AZ open hosp',len(haz),'outside centroid',sum(~tractp.geometry.covers(methods['centroid'])),'outside census internal',sum(~tractp.geometry.covers(methods['census_internal_point'])))
for col in ['centroid_distance_km','point_on_surface_distance_km','census_internal_point_distance_km','point_on_surface_minus_centroid_km','census_internal_minus_centroid_km','max_minus_min_km']:
 s=out[col]; print(col, 'mean',s.mean(),'median',s.median(),'p90',s.quantile(.9),'p95',s.quantile(.95),'max',s.max(),'min',s.min())
print('nearest differences vs centroid', {m:int((out[m+'_hospital_id']!=out.centroid_hospital_id).sum()) for m in ['point_on_surface','census_internal_point']})
print('max spread tract',out.loc[out.max_minus_min_km.idxmax(),['GEOID','NAME','centroid_distance_km','point_on_surface_distance_km','census_internal_point_distance_km','max_minus_min_km']].to_dict())
print('summary medians of absolute method shifts',out[['point_on_surface_minus_centroid_km','census_internal_minus_centroid_km']].abs().median().to_dict())
print('nearest fac county distribution', haz.loc[haz.hospital_id.isin(pd.concat([out.centroid_hospital_id,out.point_on_surface_hospital_id,out.census_internal_point_hospital_id]).unique()),'county'].value_counts().to_dict())
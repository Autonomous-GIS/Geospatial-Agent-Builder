import os, time, json, platform
import geopandas as gpd, pandas as pd, numpy as np, shapely
from shapely.geometry import MultiLineString
from pyproj import CRS
base=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
tract_path=os.path.join(base,'tracts_az.gpkg'); road_path=os.path.join(base,'roads_az.gpkg')
tracts=gpd.read_file(tract_path,layer='tracts')
tracts=tracts.loc[tracts['GEOID'].str.startswith('04013')].copy()
tracts=tracts.sort_values('GEOID').reset_index(drop=True)
roads=gpd.read_file(road_path,layer='roads')
roads=roads.loc[roads['county_geoid'].eq('04013')].copy()
# Source row ID preserves source file row ordering, retaining duplicate records.
roads['source_row_id']=roads.index.astype('int64')+1
metric='EPSG:26912'
tracts=tracts.to_crs(metric)
roads=roads.to_crs(metric)
# Intentionally use spatial intersection so each road portion is attributed to all intersected tract polygons.
right=tracts[['GEOID','NAME','NAMELSAD','geometry']].copy()
pairs=gpd.sjoin(roads[['source_row_id','LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid','geometry']],right,how='inner',predicate='intersects')
right_geom=tracts.geometry.loc[pairs['index_right']].reset_index(drop=True)
clip=shapely.intersection(pairs.geometry.array,right_geom.array)
length=np.asarray(shapely.length(clip),dtype='float64')
types=np.asarray(shapely.get_type_id(clip))
# Keep positive-length line intersections only; type ids 1/5 are LineString/MultiLineString.
keep=(length>0)&np.isin(types,[1,5])
pairs=pairs.loc[keep].copy().reset_index(drop=True)
clip=clip[keep]; length=length[keep]
# Normalize geometries to MULTILINESTRING for a consistent GPKG layer type.
clip_multi=[]
for geom in clip:
    if geom.geom_type=='LineString': clip_multi.append(MultiLineString([geom]))
    elif geom.geom_type=='MultiLineString': clip_multi.append(geom)
    else: raise ValueError('Unexpected clipped geometry type: '+geom.geom_type)
# Build output with retained road/tract lineage.
outdf=gpd.GeoDataFrame({
 'road_piece_id':np.arange(1,len(pairs)+1,dtype='int64'),
 'source_row_id':pairs['source_row_id'].to_numpy(dtype='int64'),
 'LINEARID':pairs['LINEARID'].to_numpy(), 'FULLNAME':pairs['FULLNAME'].to_numpy(),
 'RTTYP':pairs['RTTYP'].to_numpy(), 'MTFCC':pairs['MTFCC'].to_numpy(),
 'state_code':pairs['state_code'].to_numpy(), 'county_geoid':pairs['county_geoid'].to_numpy(),
 'tract_geoid':pairs['GEOID'].to_numpy(), 'tract_name':pairs['NAME'].to_numpy(),
 'tract_namelsad':pairs['NAMELSAD'].to_numpy(), 'length_m':length,
 'geometry':clip_multi},geometry='geometry',crs=metric)
# Aggregated CSV has one row for every Maricopa tract, including zero-road tracts.
agg=outdf.groupby('tract_geoid').agg(
 road_piece_count=('road_piece_id','size'),
 unique_linearid_count=('LINEARID','nunique'),
 total_road_length_m=('length_m','sum')).reset_index()
inv=tracts[['GEOID','NAME','NAMELSAD']].rename(columns={'GEOID':'tract_geoid','NAME':'tract_name','NAMELSAD':'tract_namelsad'}).merge(agg,on='tract_geoid',how='left')
inv[['road_piece_count','unique_linearid_count']]=inv[['road_piece_count','unique_linearid_count']].fillna(0).astype('int64')
inv['total_road_length_m']=inv['total_road_length_m'].fillna(0.0)
inv['total_road_length_km']=inv['total_road_length_m']/1000
inv['total_road_length_mi']=inv['total_road_length_m']/1609.344
inv=inv.sort_values('tract_geoid').reset_index(drop=True)
# Write outputs
out_gpkg=os.path.join(out,'maricopa_roads_by_tract.gpkg')
out_csv=os.path.join(out,'tract_road_inventory.csv')
outdf.to_file(out_gpkg,layer='roads_by_tract',driver='GPKG',index=False)
inv.to_csv(out_csv,index=False,float_format='%.3f')
print('intersect candidates',len(pairs),'output pieces',len(outdf),'tracts',len(inv),'zero tracts',(inv.road_piece_count==0).sum())
print('piece lengths m min/max/total',float(outdf.length_m.min()),float(outdf.length_m.max()),float(outdf.length_m.sum()))
print('inventory aggregate m',float(inv.total_road_length_m.sum()),'mi',float(inv.total_road_length_mi.sum()))
print('geometry counts',outdf.geom_type.value_counts().to_dict(),'invalid',int((~outdf.geometry.is_valid).sum()))
print('versions geopandas',gpd.__version__,'shapely',shapely.__version__,'pandas',pd.__version__,'pyproj',__import__('pyproj').__version__)

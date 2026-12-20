import os, numpy as np, pandas as pd, geopandas as gpd, shapely
from shapely.geometry import MultiLineString
base=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']; metric='EPSG:26912'
tracts=gpd.read_file(os.path.join(base,'tracts_az.gpkg'),layer='tracts')
tracts=tracts.loc[tracts.GEOID.str.startswith('04013')].copy().sort_values('GEOID').reset_index(drop=True).to_crs(metric)
roads=gpd.read_file(os.path.join(base,'roads_az.gpkg'),layer='roads')
roads=roads.loc[roads.county_geoid.eq('04013')].copy(); roads['source_row_id']=roads.index.astype('int64')+1; roads=roads.to_crs(metric)
right=tracts[['GEOID','NAME','NAMELSAD','geometry']]
pairs=gpd.sjoin(roads[['source_row_id','LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid','geometry']],right,how='inner',predicate='intersects')
right_geom=tracts.geometry.loc[pairs['index_right']].reset_index(drop=True)
clipped=shapely.intersection(pairs.geometry.array,right_geom.array)
pairs=pairs.reset_index(drop=True)
pairs['clip_geom']=list(clipped)
pairs=pairs.sort_values(['source_row_id','GEOID'],kind='stable').reset_index(drop=True)

def lineparts(g):
    if g is None or g.is_empty: return []
    if g.geom_type=='LineString': return [g] if g.length>0 else []
    if g.geom_type in ('MultiLineString','GeometryCollection'):
        res=[]
        for q in g.geoms: res.extend(lineparts(q))
        return res
    return []

out_rows=[]
for src, grp in pairs.groupby('source_row_id',sort=False):
    used=None
    for row in grp.itertuples(index=False):
        original=row.clip_geom
        unique=original if used is None else shapely.difference(original,used)
        parts=lineparts(unique)
        if parts:
            geom=MultiLineString(parts)
            out_rows.append((row.source_row_id,row.LINEARID,row.FULLNAME,row.RTTYP,row.MTFCC,row.state_code,row.county_geoid,row.GEOID,row.NAME,row.NAMELSAD,geom,geom.length))
        used=original if used is None else shapely.union(used,original)
cols=['source_row_id','LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid','tract_geoid','tract_name','tract_namelsad','geometry','length_m']
raw=pd.DataFrame(out_rows,columns=cols)
raw.insert(0,'road_piece_id',np.arange(1,len(raw)+1,dtype='int64'))
outdf=gpd.GeoDataFrame(raw,geometry='geometry',crs=metric)
agg=outdf.groupby('tract_geoid').agg(road_piece_count=('road_piece_id','size'),unique_linearid_count=('LINEARID','nunique'),total_road_length_m=('length_m','sum')).reset_index()
inv=tracts[['GEOID','NAME','NAMELSAD']].rename(columns={'GEOID':'tract_geoid','NAME':'tract_name','NAMELSAD':'tract_namelsad'}).merge(agg,on='tract_geoid',how='left')
inv[['road_piece_count','unique_linearid_count']]=inv[['road_piece_count','unique_linearid_count']].fillna(0).astype('int64')
inv['total_road_length_m']=inv['total_road_length_m'].fillna(0.0)
inv['total_road_length_km']=inv.total_road_length_m/1000
inv['total_road_length_mi']=inv.total_road_length_m/1609.344
inv=inv.sort_values('tract_geoid')
gpkg=os.path.join(out,'maricopa_roads_by_tract.gpkg'); csv=os.path.join(out,'tract_road_inventory.csv')
outdf.to_file(gpkg,layer='roads_by_tract',driver='GPKG',index=False)
inv.to_csv(csv,index=False,float_format='%.3f')
# compare source lengths, data counts
src_len=float(roads.geometry.length.sum()); clp_len=float(outdf.length_m.sum())
print('pair candidates',len(pairs),'output features',len(outdf),'tracts',len(inv),'zero',int((inv.road_piece_count==0).sum()))
print('sum output m',clp_len,'source sum m',src_len,'difference m',clp_len-src_len,'total mi',clp_len/1609.344)
print('repeated boundary parts removed vs naive m',56092347.4396291-clp_len)
print('invalid',int((~outdf.geometry.is_valid).sum()),'types',outdf.geom_type.value_counts().to_dict())
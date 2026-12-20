import os, numpy as np, pandas as pd, geopandas as gpd, shapely, time
from shapely.geometry import MultiLineString
base=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']; metric='EPSG:26912'; t0=time.time()
tracts=gpd.read_file(os.path.join(base,'tracts_az.gpkg'),layer='tracts');tracts=tracts[tracts.GEOID.str.startswith('04013')].copy().sort_values('GEOID').reset_index(drop=True).to_crs(metric)
roads=gpd.read_file(os.path.join(base,'roads_az.gpkg'),layer='roads');roads=roads[roads.county_geoid.eq('04013')].copy();roads['source_row_id']=roads.index.astype('int64')+1;roads=roads.to_crs(metric)
p=gpd.sjoin(roads[['source_row_id','LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid','geometry']],tracts[['GEOID','NAME','NAMELSAD','geometry']],how='inner',predicate='intersects')
rg=tracts.geometry.loc[p['index_right']].reset_index(drop=True)
clipped=shapely.intersection(p.geometry.array,rg.array)
p=p.reset_index(drop=True); p['clip_geom']=list(clipped); p=p.sort_values(['source_row_id','GEOID'],kind='stable').reset_index(drop=True)
sizes=p.groupby('source_row_id',sort=False).size()
single_ids=set(sizes[sizes==1].index)
# Output arrays records with standard tuple fields
rec=[]
def add(row,g):
    if g is None or g.is_empty: return
    typ=g.geom_type
    if typ=='LineString': parts=[g]
    elif typ in ('MultiLineString','GeometryCollection'):
        parts=[]; stack=list(g.geoms)
        while stack:
            x=stack.pop()
            if x.geom_type=='LineString' and x.length>0: parts.append(x)
            elif x.geom_type in ('MultiLineString','GeometryCollection'): stack.extend(x.geoms)
    else: return
    if not parts:return
    mg=MultiLineString(parts)
    if mg.length<=0:return
    rec.append((row.source_row_id,row.LINEARID,row.FULLNAME,row.RTTYP,row.MTFCC,row.state_code,row.county_geoid,row.GEOID,row.NAME,row.NAMELSAD,mg,mg.length))
# Keep singleton clips (already unique by definition)
for row in p[p.source_row_id.isin(single_ids)].itertuples(index=False): add(row,row.clip_geom)
# Resolve multiply-assigned geometry: assign exact shared linework to the first (lexicographically smallest) GEOID.
for src,grp in p[~p.source_row_id.isin(single_ids)].groupby('source_row_id',sort=False):
    used=None
    for row in grp.itertuples(index=False):
        geom=row.clip_geom
        unique=geom if used is None else shapely.difference(geom,used)
        add(row,unique)
        used=geom if used is None else shapely.union(used,geom)
print('processing seconds',round(time.time()-t0,1),'candidate',len(p),'rows',len(rec),'multi source ids',len(sizes)-len(single_ids))
cols=['source_row_id','LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid','tract_geoid','tract_name','tract_namelsad','geometry','length_m']
df=pd.DataFrame(rec,columns=cols);df.insert(0,'road_piece_id',np.arange(1,len(df)+1,dtype='int64'));o=gpd.GeoDataFrame(df,geometry='geometry',crs=metric)
agg=o.groupby('tract_geoid').agg(road_piece_count=('road_piece_id','size'),unique_linearid_count=('LINEARID','nunique'),total_road_length_m=('length_m','sum')).reset_index()
inv=tracts[['GEOID','NAME','NAMELSAD']].rename(columns={'GEOID':'tract_geoid','NAME':'tract_name','NAMELSAD':'tract_namelsad'}).merge(agg,on='tract_geoid',how='left')
inv[['road_piece_count','unique_linearid_count']]=inv[['road_piece_count','unique_linearid_count']].fillna(0).astype('int64');inv['total_road_length_m']=inv.total_road_length_m.fillna(0.0);inv['total_road_length_km']=inv.total_road_length_m/1000;inv['total_road_length_mi']=inv.total_road_length_m/1609.344;inv=inv.sort_values('tract_geoid')
gpkg=os.path.join(out,'maricopa_roads_by_tract.gpkg');csv=os.path.join(out,'tract_road_inventory.csv')
o.to_file(gpkg,layer='roads_by_tract',driver='GPKG',index=False);inv.to_csv(csv,index=False,float_format='%.3f')
source_len=float(roads.geometry.length.sum()); total=float(o.length_m.sum())
print('output pieces',len(o),'tracts',len(inv),'zero',int((inv.road_piece_count==0).sum()),'length',total,'source len',source_len,'delta',total-source_len,'miles',total/1609.344)
print('invalid',int((~o.geometry.is_valid).sum()),'seconds total',round(time.time()-t0,1))
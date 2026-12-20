import os, pathlib, geopandas as gpd, pandas as pd, numpy as np, shapely, json, time
from shapely.geometry import LineString, MultiLineString, GeometryCollection
base=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
t=gpd.read_file(base/'tracts_az.gpkg',layer='tracts',engine='pyogrio')
r=gpd.read_file(base/'roads_az.gpkg',layer='roads',engine='pyogrio')
# stable key follows immutable source feature order; original business ID can repeat
r['SRC_ROWID']=np.arange(1,len(r)+1,dtype=np.int64)
tract=t[(t.STATEFP=='04')&(t.COUNTYFP=='013')].copy().reset_index(drop=True)
assert len(tract)==tract.GEOID.nunique()==1009
# local UTM zone suitable for Maricopa
crs_out='EPSG:26912'
tract_m=tract.to_crs(crs_out)
# avoid loading irrelevant statewide lines into the spatial join: bbox is candidate filter only
b=tract.total_bounds
r_local=r.cx[b[0]:b[2],b[1]:b[3]].copy()
print('tracts',len(tract),'bbox candidate roads',len(r_local))
r_m=r_local.to_crs(crs_out).reset_index(drop=True)
# candidate source-road/tract pairs; exact clipped geometry is computed below
right=tract_m[['GEOID','NAMELSAD','geometry']].copy()
joined=gpd.sjoin(r_m, right, how='inner', predicate='intersects')
print('candidate pairs',len(joined))
# exact geometric intersection in projected CRS
left_ix=joined.index.to_numpy(dtype=np.int64)
right_ix=joined['index_right'].to_numpy(dtype=np.int64)
inter=shapely.intersection(r_m.geometry.array.take(left_ix), tract_m.geometry.array.take(right_ix))
lengths=shapely.length(inter)
keep=(~shapely.is_empty(inter)) & (lengths>0)
print('positive length pairs',int(keep.sum()),'non-line types',pd.Series(shapely.get_type_id(inter[keep])).value_counts().to_dict())
joined=joined.loc[keep].copy().reset_index(drop=True)
inter=inter[keep]; lengths=lengths[keep]
# Normalize polygon-clipped output to lineal geometry only; record any unexpected non-line components.
def line_parts(g):
    if g is None or g.is_empty: return []
    if g.geom_type=='LineString': return [g]
    if g.geom_type=='MultiLineString': return list(g.geoms)
    if g.geom_type=='GeometryCollection':
        out=[]
        for part in g.geoms: out.extend(line_parts(part))
        return out
    return []
parts=[]; unexpected=[]
for i,g in enumerate(inter):
    ls=line_parts(g)
    if not ls: unexpected.append((i,g.geom_type))
    elif len(ls)==1: parts.append(MultiLineString([ls[0]]))
    else: parts.append(MultiLineString(ls))
if unexpected: raise ValueError(f'Unexpected non-line intersections: {unexpected[:5]}')
# Build output with tract identity, source attributes, clipped MultiLineString and computed length.
out=pd.DataFrame({
 'GEOID':joined['GEOID'].astype(str).to_numpy(),
 'NAMELSAD':joined['NAMELSAD'].astype(str).to_numpy(),
 'SRC_ROWID':joined['SRC_ROWID'].astype('int64').to_numpy(),
 'LINEARID':joined['LINEARID'].to_numpy(),
 'FULLNAME':joined['FULLNAME'].to_numpy(),
 'RTTYP':joined['RTTYP'].to_numpy(),
 'ROAD_MTFCC':joined['MTFCC'].to_numpy(),
 'state_code':joined['state_code'].to_numpy(),
 'county_geoid':joined['county_geoid'].to_numpy(),
 'length_m':np.asarray(lengths,dtype=float),
})
out=gpd.GeoDataFrame(out,geometry=parts,crs=crs_out)
# summary, retaining all tracts even where no road linework is present
summary=tract_m.drop(columns='geometry')[['GEOID','NAMELSAD','ALAND','AWATER']].copy()
summary['mapped_road_feature_tract_count']=0
summary['unique_linearid_count']=0
summary['mapped_road_length_km']=0.0
for code,grp in out.groupby('GEOID',sort=False):
    ix=summary.index[summary.GEOID==code]
    summary.loc[ix,'mapped_road_feature_tract_count']=len(grp)
    summary.loc[ix,'unique_linearid_count']=grp.LINEARID.nunique(dropna=True)
    summary.loc[ix,'mapped_road_length_km']=grp.length_m.sum()/1000
# lengths by source MTFCC preserved as separate descriptive categories
wide=out.pivot_table(index='GEOID',columns='ROAD_MTFCC',values='length_m',aggfunc='sum',fill_value=0)/1000
wide.columns=[f'length_km_{c}' for c in wide.columns]
summary=summary.set_index('GEOID').join(wide,how='left').fillna(0).reset_index()
summary['mapped_road_feature_tract_count']=summary['mapped_road_feature_tract_count'].astype('int64')
summary['unique_linearid_count']=summary['unique_linearid_count'].astype('int64')
# metrics, top-level QC
print('output rows',len(out),'tracts with roads',(summary.mapped_road_feature_tract_count>0).sum(),'total km',out.length_m.sum()/1000)
print('per-tract length km quantiles',summary.mapped_road_length_km.quantile([0,.25,.5,.75,.95,1]).to_dict())
print('road output type',out.geom_type.value_counts().to_dict(),'null/empty',out.geometry.isna().sum(),out.geometry.is_empty.sum(),'invalid',(~out.geometry.is_valid).sum())
print('counts of by tract source county not same county', (out.county_geoid!='04013').sum())
# Save artifacts; include a polygon context layer alongside inventory lines.
gpkg=ws/'maricopa_roads_by_tract.gpkg'; csv=ws/'tract_road_inventory.csv'
if gpkg.exists(): gpkg.unlink()
out.to_file(gpkg,layer='roads_by_tract',driver='GPKG',engine='pyogrio',index=False)
tract_m.to_file(gpkg,layer='tracts',driver='GPKG',engine='pyogrio',index=False,mode='a')
summary.to_csv(csv,index=False)
print('wrote',gpkg.stat().st_size,csv.stat().st_size)

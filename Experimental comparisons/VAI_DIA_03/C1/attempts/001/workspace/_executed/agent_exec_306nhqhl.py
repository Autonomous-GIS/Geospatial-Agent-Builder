import geopandas as gpd, os, shapely
from shapely.ops import unary_union
D=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(os.path.join(D,'counties.geojson')); t=gpd.read_file(os.path.join(D,'tracts_fl.gpkg'))
c=c[c.GEOID=='12086'].copy(); t=t[(t.STATEFP=='12')&(t.COUNTYFP=='086')].copy()
print('county',len(c),c.NAME.tolist(),c.crs, c.geometry.is_valid.tolist(),c.geometry.area.tolist())
print('tracts',len(t),'invalid',sum(~t.geometry.is_valid),'empty',sum(t.geometry.is_empty),'dupes',t.GEOID.duplicated().sum())
print('geometry types',t.geom_type.value_counts().to_dict(),'county geom',c.geom_type.tolist())
cp=c.to_crs('EPSG:5070').geometry.iloc[0]; tp=t.to_crs('EPSG:5070'); tu=shapely.union_all(tp.geometry.array)
inter=cp.intersection(tu); diff_c=cp.difference(tu); diff_t=tu.difference(cp); union=cp.union(tu)
for n,g in [('county',cp),('tract_union',tu),('intersection',inter),('county_only',diff_c),('tract_only',diff_t),('symdiff',cp.symmetric_difference(tu)),('union',union)]: print(n,g.area/1e6,'km2', 'pct county', g.area/cp.area*100)
print('iou',inter.area/union.area, 'relative symdiff',cp.symmetric_difference(tu).area/union.area)
print('sum tracts',tp.geometry.area.sum()/1e6,'union tracts',tu.area/1e6,'overlap excess', (tp.geometry.area.sum()-tu.area)/1e6)
print('Censusarea sqmi',c.CENSUSAREA.iloc[0], 'geometry area sqkm',cp.area/1e6)
print('tract geom area vs ALAND+AWATER sqm',tp.geometry.area.sum(), t.ALAND.sum()+t.AWATER.sum())
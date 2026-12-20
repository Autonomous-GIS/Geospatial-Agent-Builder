import geopandas as gpd, pandas as pd, os
w=os.environ['AGENT_WORKSPACE']; g=gpd.read_file(w+'/maricopa_roads_by_tract.gpkg',layer='roads_by_tract',engine='pyogrio'); t=gpd.read_file(w+'/maricopa_roads_by_tract.gpkg',layer='tracts',engine='pyogrio'); c=pd.read_csv(w+'/tract_road_inventory.csv',dtype={'GEOID':str})
for geoid in c.nlargest(10,'mapped_road_length_km').GEOID:
 z=t[t.GEOID==geoid]
 gg=g[g.GEOID==geoid]
 print(geoid,z.NAMELSAD.iloc[0], 'area',z.geometry.area.iloc[0]/1e6,'km2; roads',len(gg),'max line',gg.length_m.max()/1000,'sum',gg.length_m.sum()/1000,'bbox',z.total_bounds)
print('tract lengths vs area density max',((c.mapped_road_length_km)/(t.set_index('GEOID').geometry.area.reindex(c.GEOID).to_numpy()/1e6)).max())

import geopandas as gpd, pandas as pd, os, numpy as np, shapely
w=os.environ['AGENT_WORKSPACE']; g=gpd.read_file(w+'/maricopa_roads_by_tract.gpkg',layer='roads_by_tract',engine='pyogrio'); t=gpd.read_file(w+'/maricopa_roads_by_tract.gpkg',layer='tracts',engine='pyogrio'); c=pd.read_csv(w+'/tract_road_inventory.csv')
print('geom length delta',float((g.geometry.length-g.length_m).abs().max()),'total',g.geometry.length.sum()/1000)
print(c.nlargest(10,'mapped_road_length_km')[['GEOID','NAMELSAD','mapped_road_feature_tract_count','unique_linearid_count','mapped_road_length_km']].to_string(index=False))
print('tract max area km2', t.set_index('GEOID').geometry.area.div(1e6).loc[c.nlargest(1,'mapped_road_length_km').GEOID.iloc[0]])
print('source roads in max tract'); print(g[g.GEOID==c.nlargest(1,'mapped_road_length_km').GEOID.iloc[0]][['SRC_ROWID','LINEARID','FULLNAME','ROAD_MTFCC','county_geoid','length_m']].nlargest(10,'length_m').to_string(index=False))
print('counts min max csv',len(c),c.GEOID.nunique(),c.mapped_road_feature_tract_count.min(),c.mapped_road_feature_tract_count.max())

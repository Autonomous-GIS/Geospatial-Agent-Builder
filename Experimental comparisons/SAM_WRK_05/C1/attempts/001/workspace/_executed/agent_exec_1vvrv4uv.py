import geopandas as gpd,pandas as pd, pathlib,os
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
g=gpd.read_file(ws/'clusters.gpkg'); s=pd.read_csv(ws/'cluster_summary.csv')
print('gpkg',len(g),'valid',g.geometry.is_valid.all(),'crs',g.crs,'ids',g.cluster_id.value_counts().to_dict(),'dup',g.GEOID.duplicated().sum())
print(s[['cluster_id','n_tracts','tract_geoids','population_est','poverty_universe_est','below_poverty_est','group_poverty_rate','median_nearest_open_km','min_nearest_open_km','max_nearest_open_km','rep_point_centroid_lon','rep_point_centroid_lat','p70_component_geoid_sets','p80_component_geoid_sets','queen_component_count_for_members']].to_string(index=False))
print('population all',s.population_est.sum(),'below poverty',s.below_poverty_est.sum(),'pop major',s[s.n_tracts>1].population_est.sum())
# ensure output structures and geometry attrs
print('fields',g.columns.tolist())
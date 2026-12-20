import os,geopandas as gpd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_wa.gpkg'); g=gpd.read_file(p)
k=g[g.STATEFP.eq('53')&g.COUNTYFP.eq('033')]
print('crs',g.crs,'valid',k.geometry.is_valid.sum(),len(k),'empty',k.geometry.is_empty.sum(),'types',k.geom_type.value_counts().to_dict())
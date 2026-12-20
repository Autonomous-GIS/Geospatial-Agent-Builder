import geopandas as gpd, os, pandas as pd, fiona
b=os.environ['AGENT_DATA_DIR']
print('CSV')
print(pd.read_csv(os.path.join(b,'ida_population_exposure_draft.csv')).to_string(index=False))
for fn in ['lancaster_2020_population_tracts.gpkg','ida_2021_lancaster_footprint.gpkg']:
 p=os.path.join(b,fn); g=gpd.read_file(p)
 print('\n',fn, 'count',len(g),'crs',g.crs,'bounds',g.total_bounds,'valid',g.geometry.is_valid.sum(),'empty',g.geometry.is_empty.sum())
 print(g.drop(columns='geometry').to_string(index=False))
 print('area geom in epsg 26918 km2',g.to_crs(26918).geometry.area.sum()/1e6)
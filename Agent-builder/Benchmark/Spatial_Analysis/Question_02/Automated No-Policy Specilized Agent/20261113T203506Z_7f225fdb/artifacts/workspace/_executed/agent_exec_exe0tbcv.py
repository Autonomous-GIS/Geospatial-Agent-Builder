import os, json, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 if f.endswith('metadata.json'):
  print('\n##',f); print(open(os.path.join(D,f)).read())
for fn in ['nta_population_brooklyn.gpkg','park_property_footprints_nyc.gpkg']:
 x=gpd.read_file(os.path.join(D,fn)); print('\n',fn,x.shape,x.crs,x.columns.tolist()); print('unique boros',x.get('boroname',x.get('borough')).value_counts(dropna=False).head(10).to_dict()); print(x.iloc[0].drop('geometry').to_dict())
import geopandas as gpd, os, json
p=os.environ['AGENT_DATA_DIR']
t=gpd.read_file(os.path.join(p,'tracts_az.gpkg'))
r=gpd.read_file(os.path.join(p,'roads_az.gpkg'))
print('tract',len(t),t.STATEFP.value_counts().head().to_dict(),t[t.COUNTYFP=='013'].shape)
print('roads',len(r),r.county_geoid.value_counts().head(15).to_dict())
print('geometry invalid',t.geometry.is_valid.sum(),len(t),r.geometry.is_valid.sum(),len(r))
print('nulls',t.geometry.isna().sum(),r.geometry.isna().sum(), 'road duplicate IDs',r.LINEARID.duplicated().sum())
print('county Maricopa feature',[(f['properties']) for f in json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))['features'] if f['properties'].get('GEOID')=='04013'][:1])
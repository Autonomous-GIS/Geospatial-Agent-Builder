import geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(os.path.join(D,'counties.geojson')); t=gpd.read_file(os.path.join(D,'tracts_fl.gpkg'))
print('county rows',len(c),'Miami-Dade?',c[c.GEOID=='12086'][['GEOID','NAME']].to_dict('records'))
print('tract row count',len(t),'tract county codes', sorted(t.COUNTYFP.unique()))
print('086 count',sum(t.COUNTYFP=='086'))
print('county geoid null count',c.GEOID.isna().sum())
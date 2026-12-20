import geopandas as gpd, os, pandas as pd
D=os.environ['AGENT_DATA_DIR']
c=gpd.read_file(os.path.join(D,'counties.geojson'))
print(c[['GEOID','NAME','CENSUSAREA']].to_string(index=False)); print('bounds',c.total_bounds)
t=gpd.read_file(os.path.join(D,'tracts_fl.gpkg'))
print('tracts',len(t),'county counts:'); print(t.groupby(['COUNTYFP']).size().to_string()); print(t[t.COUNTYFP=='086'][['GEOID','NAME']].head())

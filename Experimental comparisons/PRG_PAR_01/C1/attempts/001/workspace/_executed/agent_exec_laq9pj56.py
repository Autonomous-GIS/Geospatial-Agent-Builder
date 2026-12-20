import pandas as pd, geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(p+'/hospitals.csv')
print('WA',len(h[h.state=='WA']), 'WA open',len(h[(h.state=='WA')&(h.status=='OPEN')]))
print(h[h.state=='WA'].status.value_counts(dropna=False).to_dict())
g=gpd.read_file(p+'/tracts_wa.gpkg', where="COUNTYFP = '033'")
print('county 033',len(g),g[['STATEFP','COUNTYFP']].drop_duplicates().to_dict('records'))
print(g[['GEOID','NAMELSAD']].head().to_string(index=False))
import geopandas, shapely, pyproj
print('versions',geopandas.__version__,shapely.__version__,pyproj.__version__)
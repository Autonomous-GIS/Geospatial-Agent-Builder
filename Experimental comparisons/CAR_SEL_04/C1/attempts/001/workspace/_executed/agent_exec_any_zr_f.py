import geopandas as gpd,pandas as pd,os
b=os.environ['AGENT_DATA_DIR']; r=gpd.read_file(b+'/roads_pa.gpkg',rows=3);print('roads',r.crs, r.columns.tolist(),r.geom_type.to_dict(),r.drop(columns='geometry').to_string(index=False));
h=pd.read_csv(b+'/hospitals.csv');print('hospital shape',h.shape,'columns',h.columns.tolist());print(h.head(8).to_string(index=False));
c=gpd.read_file(b+'/counties.geojson',where="NAME = 'Centre'");print('county',len(c),c[['NAME','GEOID','STATEFP','COUNTYFP','CENSUSAREA']].to_string(index=False),c.total_bounds)
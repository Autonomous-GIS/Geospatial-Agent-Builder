import geopandas as gpd,pandas as pd,os,fiona
p=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(p+'/counties.geojson'); print(c[['GEOID','NAME','STATEFP','CENSUSAREA']].groupby('STATEFP').size().to_string());
r=gpd.read_file(p+'/roads_wa.gpkg'); print('roads',len(r),'crs',r.crs, 'cols',r.columns.tolist()); print(r.dtypes); print(r.head(3).drop(columns='geometry').to_string())
pop=pd.read_csv(p+'/county_population.csv'); print(pop.shape,pop.columns.tolist()); print(pop.head(10).to_string(index=False))
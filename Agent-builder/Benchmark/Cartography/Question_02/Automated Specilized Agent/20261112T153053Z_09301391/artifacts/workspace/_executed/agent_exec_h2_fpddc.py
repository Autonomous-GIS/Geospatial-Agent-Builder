import os,geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for b in ['brooklyn','queens']:
 x=gpd.read_file(os.path.join(D,'nta_population_'+b+'.gpkg'))
 print(b,len(x),x.crs,list(x.columns));print(x.drop(columns='geometry').head(5).to_string(index=False)); print(x.drop(columns='geometry').tail(2).to_string(index=False))
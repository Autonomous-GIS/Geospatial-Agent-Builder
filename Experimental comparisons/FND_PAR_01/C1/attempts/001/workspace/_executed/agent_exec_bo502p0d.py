import os, geopandas as gpd, pandas as pd, fiona
p=os.environ['AGENT_DATA_DIR']+'/roads_tx.gpkg'
print(fiona.listlayers(p))
for l in fiona.listlayers(p):
 with fiona.open(p,layer=l) as src:
  print(l,len(src),src.schema,src.crs)
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv')
x=h[(h.state=='TX')&(h.county.str.upper()=='TRAVIS')&(h.status.str.upper()=='OPEN')]
print('selection',x.shape);print(x[['hospital_id','name','latitude','longitude','type','status']].to_string(index=False))
c=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/counties.geojson',where="GEOID='48453'")
print('county',c.shape,c[['GEOID','NAME','CENSUSAREA']].to_string(index=False),c.crs)
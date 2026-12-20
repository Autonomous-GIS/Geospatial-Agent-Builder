import os, pandas as pd
p=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(p+'/hospitals.csv')
print(h.shape, h.dtypes.to_dict()); print(h.head(8).to_string())
import fiona
f=p+'/tracts_az.gpkg'
print(fiona.listlayers(f))
for layer in fiona.listlayers(f):
 with fiona.open(f,layer=layer) as src:
  print(layer,len(src),src.schema,src.crs)
  for feat in list(src)[:2]: print(dict(feat['properties']),feat['geometry']['type'])
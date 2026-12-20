import pandas as pd, os, json
D=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','acs_tx.csv']:
 df=pd.read_csv(os.path.join(D,f)); print('\n',f,df.shape,df.columns.tolist()); print(df.head(3).to_string(index=False)); print(df.dtypes.to_string())
import fiona
p=os.path.join(D,'tracts_tx.gpkg'); print('\nlayers',fiona.listlayers(p))
for layer in fiona.listlayers(p):
 with fiona.open(p,layer=layer) as src:
  print(layer,len(src),src.schema,src.crs); print(next(iter(src))['properties'])

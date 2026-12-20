import pandas as pd, os
D=os.environ['AGENT_DATA_DIR']
for f in ['places_nyc_tracts.csv','svi_nyc_tracts.csv']:
 d=pd.read_csv(os.path.join(D,f)); print('\n',f,d.shape); print(d.columns.tolist()); print(d.head(2).iloc[:,:12].to_string(index=False)); print('tail cols',d.iloc[:2,-5:].to_string(index=False))
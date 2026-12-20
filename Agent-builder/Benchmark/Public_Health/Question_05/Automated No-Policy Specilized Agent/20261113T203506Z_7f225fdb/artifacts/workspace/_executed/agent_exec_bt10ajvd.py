import pandas as pd, os
D=os.environ['AGENT_DATA_DIR']
for fn in ['places_nyc_tracts.csv','svi_nyc_tracts.csv']:
 p=os.path.join(D,fn); df=pd.read_csv(p)
 print('\n',fn,df.shape,df.columns.tolist())
 print(df.head(3).to_string(index=False))
 print(df.dtypes.to_string())
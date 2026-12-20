import os,pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for f in ['acs_pa.csv','pm25_daily.csv']:
 df=pd.read_csv(os.path.join(D,f),nrows=5)
 print('\n',f,df.shape,df.columns.tolist());print(df.to_string(index=False))
g=gpd.read_file(os.path.join(D,'tracts_pa.gpkg'))
print('\nGPKG',g.shape,g.crs,g.columns.tolist());print(g.head(3).to_string())
import geopandas as gpd,pandas as pd,numpy as np,os,libpysal,esda, inspect
base=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(base+'/acs_pa.csv',dtype={'GEOID':str}); g=gpd.read_file(base+'/tracts_pa.gpkg',dtype={'GEOID':str})
print('versions',libpysal.__version__,esda.__version__)
print('count',sum(g.GEOID.astype(str).str.startswith('42027')),sum(df.GEOID.astype(str).str.startswith('42027')))
print(df[df.GEOID.astype(str).str.startswith('42027')].to_string(index=False))

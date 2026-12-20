import os,pandas as pd, geopandas as gpd
base=os.environ['AGENT_DATA_DIR']; f=os.path.join(base,'acs_fl.csv'); df=pd.read_csv(f,nrows=5); print(df.columns.tolist());print(df.to_string(index=False));
g=gpd.read_file(os.path.join(base,'tracts_fl.gpkg'),rows=3);print(g.columns.tolist());print(g.crs);print(g.head().to_string())
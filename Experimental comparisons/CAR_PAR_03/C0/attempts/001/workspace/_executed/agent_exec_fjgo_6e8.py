import os, geopandas as gpd,pandas as pd
root=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(root,'tracts_az.gpkg'),layer='tracts')
print(g.shape,g.crs,g.columns.tolist());print(g.head(3).drop(columns='geometry').to_string(index=False)); print(g.dtypes)
df=pd.read_csv(os.path.join(root,'acs_az.csv'),dtype={'GEOID':str,'state':str,'county':str,'tract':str})
print(df.shape,df.dtypes.to_dict()); print(df[df.county=='21'].head().to_string(index=False));print(df[df.county==21].shape)

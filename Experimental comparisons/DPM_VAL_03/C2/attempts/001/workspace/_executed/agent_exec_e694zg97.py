import pandas as pd, json, geopandas as gpd
from pathlib import Path
root=Path(__import__('os').environ['AGENT_DATA_DIR'])
print(pd.read_csv(root/'hospitals.csv',nrows=5).to_string())
df=pd.read_csv(root/'hospitals.csv',low_memory=False)
print('\nshape',df.shape,'cols',list(df.columns)); print(df.dtypes.to_string())
for c in df.columns:
 print('\n',c,'unique',df[c].nunique(dropna=False),'null',df[c].isna().sum(),'top',df[c].value_counts(dropna=False).head(10).to_dict())
print('\ncounty geojson')
g=gpd.read_file(root/'counties.geojson'); print(g.shape,g.crs,g.columns.tolist()); print(g.head(2).to_string())
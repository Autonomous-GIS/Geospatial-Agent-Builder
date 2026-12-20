import pandas as pd, json, geopandas as gpd, pathlib, os
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
f=root/'hospitals.csv'; df=pd.read_csv(f)
print('shape',df.shape,'cols',list(df.columns)); print(df.dtypes.to_string()); print('\nhead\n',df.head(6).to_string(index=False)); print('\nnulls\n',df.isna().sum().to_string())
print('\ncounty schema')
g=gpd.read_file(root/'counties.geojson'); print(g.shape,g.crs,g.columns.tolist(),g.dtypes.to_dict()); print(g.head().to_string())
for c in df.columns:
 if df[c].nunique(dropna=True)<40: print('\n',c, df[c].value_counts(dropna=False).head(30).to_dict())
print('\npackages')
import geopandas, shapely, pyproj
print(geopandas.__version__,shapely.__version__,pyproj.__version__)
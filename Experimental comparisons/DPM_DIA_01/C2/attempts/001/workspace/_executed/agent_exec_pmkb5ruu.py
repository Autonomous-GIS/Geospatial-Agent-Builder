import geopandas as gpd, pandas as pd, pyogrio, os, pathlib, json, hashlib
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
roads=gpd.read_file(root/'roads_wa.gpkg',layer='roads')
print(roads.shape, roads.crs, roads.geom_type.value_counts(dropna=False).to_dict(), roads.total_bounds)
print('nulls',roads.isna().sum().to_dict())
for c in roads.columns.drop(roads.geometry.name):
 print('\n',c,'unique',roads[c].nunique(dropna=True),'null',int(roads[c].isna().sum()))
 print(roads[c].value_counts(dropna=False).head(20).to_dict())
king=gpd.read_file(root/'counties.geojson')
king=king[king.GEOID.astype(str)=='53033']
print('King record',king[['GEOID','NAME','STATEFP','COUNTYFP','CENSUSAREA']].to_dict('records'))
print('roaddf sample',roads.head(8).drop(columns='geometry').to_dict('records'))

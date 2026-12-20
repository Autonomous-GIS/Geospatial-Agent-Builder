import geopandas as gpd, pandas as pd, pathlib, os, json, collections
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); g=gpd.read_file(ws/'facilities.gpkg'); a=pd.read_csv(ws/'audit.csv')
print('schema',g.dtypes.astype(str).to_dict()); print('rows',len(g),'audit',len(a),'included audit',a.included.sum())
print('selected types',g.type.value_counts().to_dict(),'bed sum',g.beds.sum(),'null beds',g.beds.isna().sum(),'all names',g.name.value_counts().to_dict())
print('quality target',g[['coordinates_valid_lonlat_range','point_within_broward_boundary','beds_missing','beds_nonpositive','name_not_distinctive_in_broward','nearby_candidate_count_lt250m']].sum(numeric_only=True).to_dict())
print('source field',g.source.unique().tolist(),'status',g.status.value_counts().to_dict(),'crs',g.crs)
print('flags nearby count distribution',g.nearby_candidate_count_lt250m.value_counts().to_dict())
import os, geopandas as gpd, pandas as pd, fiona
w=os.environ['AGENT_WORKSPACE']
g=gpd.read_file(os.path.join(w,'facilities.gpkg'),layer='facilities'); a=pd.read_csv(os.path.join(w,'audit.csv'))
print('files',[(f,os.path.getsize(os.path.join(w,f))) for f in ['facilities.gpkg','audit.csv','decision_note.md','analysis.py']])
print('gpkg',len(g),g.crs,g.geometry.geom_type.value_counts().to_dict(),g[['beds','status','county_fips']].dtypes.astype(str).to_dict(),g.beds.sum())
print('audit',len(a),a.included.sum(),a.loc[a.included,'broward_point_check'].value_counts(dropna=False).to_dict(),a.loc[a.included,'beds_positive_integer'].value_counts().to_dict(),a.loc[a.included,'name'].value_counts().to_dict())
print('layers',fiona.listlayers(os.path.join(w,'facilities.gpkg')))
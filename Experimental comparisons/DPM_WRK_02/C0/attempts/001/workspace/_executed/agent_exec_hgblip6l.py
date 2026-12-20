import os, geopandas as gpd, pandas as pd, fiona, numpy as np
ws=os.environ['AGENT_WORKSPACE']; gp=os.path.join(ws,'maricopa_roads_by_tract.gpkg'); csvp=os.path.join(ws,'tract_road_inventory.csv')
print('layers',fiona.listlayers(gp))
for l in fiona.listlayers(gp):
 with fiona.open(gp,layer=l) as f: print(l,len(f),f.crs, f.schema)
df=pd.read_csv(csvp)
print('csv shape',df.shape,'unique tracts',df.tract_geoid.nunique(),'nulls',int(df.isna().sum().sum()))
print('summary range/count',df.road_length_mi.min(),df.road_length_mi.max(),df.road_feature_count.min(),df.road_feature_count.max())
cc=[x for x in df.columns if x.startswith('feature_count_')]
lc=[x for x in df.columns if x.startswith('road_length_m_')]
print('class counts reconcile',int((df[cc].sum(axis=1)==df.road_feature_count).all()), 'length max difference', (df[lc].sum(axis=1)-df.road_length_m).abs().max())
print('csv sample',df[['tract_geoid','tract_name','road_feature_count','road_length_mi']].head().to_string(index=False))
roads=gpd.read_file(gp,layer='road_segments')
tracts=gpd.read_file(gp,layer='tract_inventory')
print('geom types',roads.geom_type.value_counts().to_dict(),'empty',roads.geometry.is_empty.sum(),'valid',roads.geometry.is_valid.all())
print('feature lengths diff',np.max(np.abs(roads.geometry.length-roads.road_length_m)))
print('county attr',roads.county_geoid.value_counts().to_dict(),'GEOID prefix',tracts.tract_geoid.astype(str).str[:5].unique()[:5])
print('file sizes',[(f,os.path.getsize(os.path.join(ws,f))) for f in ['maricopa_roads_by_tract.gpkg','tract_road_inventory.csv','build_maricopa_roads_by_tract.py']])
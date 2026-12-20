import os,pathlib,geopandas as gpd,pandas as pd,fiona,json,numpy as np
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(W/'county_roads.csv'); g=gpd.read_file(W/'county_roads.gpkg',layer='county_roads')
p=pd.read_csv(D/'county_population.csv');p=p[p.state_fips==53]
r=gpd.read_file(D/'roads_wa.gpkg',layer='roads',where="state_code = 'WA'",engine='fiona')
print('csv columns',df.columns.tolist(),'n',len(df),'gpkg n',len(g),'crs',g.crs,'geom valid',g.geometry.is_valid.all(),'bounds',g.total_bounds)
print('pop total',df.population_2024.sum(),'road total',df.road_length_km.sum())
print('by roads min/max',df.loc[df.road_length_km.idxmin(),['county_name','road_length_km','population_2024','road_km_per_1000_population']].to_dict(),df.loc[df.road_length_km.idxmax(),['county_name','road_length_km','population_2024','road_km_per_1000_population']].to_dict())
print('rate minmax',df.loc[df.road_km_per_1000_population.idxmin(),['county_name','road_km_per_1000_population']].to_dict(),df.loc[df.road_km_per_1000_population.idxmax(),['county_name','road_km_per_1000_population']].to_dict())
print('RTTYP NA',r.RTTYP.isna().sum(),len(r),r.RTTYP.isna().mean())
print('feature records',len(r),'unique LINEARID',r.LINEARID.nunique(),'duplicate IDs count',r.LINEARID.duplicated().sum(),'duplicate attribute rows',r.drop(columns='geometry').duplicated().sum())
print('CSV head',df.head(3).to_string(index=False))
print('GPKG fields',g.columns.tolist())
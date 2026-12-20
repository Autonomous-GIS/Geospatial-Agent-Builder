import os, geopandas as gpd,pandas as pd
D=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(D+'/counties.geojson'); r=gpd.read_file(D+'/roads_wa.gpkg');p=pd.read_csv(D+'/county_population.csv')
print('county cols',c.columns.tolist(),'n',len(c),'state counts',c.STATEFP.value_counts().head().to_dict())
print('roads',len(r),r.crs,r.columns.tolist(),r.geom_type.value_counts().to_dict()); print(r.drop(columns='geometry').head(5).to_string(index=False))
print('pop cols',p.columns.tolist(),'n',len(p));print(p.head(5).to_string(index=False));print(p.dtypes.to_dict())
print('WA county names',c[c.STATEFP=='53'][['GEOID','NAME','CENSUSAREA']].to_string(index=False))
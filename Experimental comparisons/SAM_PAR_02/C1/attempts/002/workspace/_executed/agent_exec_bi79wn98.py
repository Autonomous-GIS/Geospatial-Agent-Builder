import geopandas as gpd, pandas as pd, os
from shapely.geometry import Point
counties=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'))
h=counties[(counties.STATEFP=='48') & (counties.NAME=='Harris')]
print(h[['GEOID','NAME']].to_string(index=False))
print('harris geom bounds',h.total_bounds)
# county neighboring list via projected buffer distance
p=h.to_crs(26915); geom=p.geometry.union_all()
c=counties.to_crs(26915)
dist=c.geometry.distance(geom)
near=c.loc[dist<1000,['GEOID','NAME','STATEFP']].copy(); near['dist_m']=dist[dist<1000].values
print(near.sort_values('dist_m').to_string(index=False))
df=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
print('\nstates',df.state.value_counts().head().to_dict(),'status',df.status.value_counts(dropna=False).to_dict())
print('TX count',sum(df.state=='TX'))

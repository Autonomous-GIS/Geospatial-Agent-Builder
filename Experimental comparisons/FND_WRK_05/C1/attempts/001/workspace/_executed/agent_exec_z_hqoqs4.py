import geopandas as gpd, pandas as pd, os
D=os.environ['AGENT_DATA_DIR']; roads=gpd.read_file(D+'/roads_az.gpkg',layer='roads',columns=['LINEARID','MTFCC']);roads=roads.drop_duplicates('LINEARID')
c=gpd.read_file(D+'/counties.geojson'); c['GEOID']=c.GEOID.astype(str).str.zfill(5); c=c[c.GEOID.isin(['04013','04021','04019'])]
for _,row in c.iterrows():
 sub=roads.iloc[roads.sindex.query(row.geometry,predicate='intersects')]
 clip=gpd.clip(sub,gpd.GeoDataFrame(geometry=[row.geometry],crs=c.crs)).to_crs('EPSG:26912')
 by=clip.assign(km=clip.geometry.length/1000).groupby('MTFCC').km.sum().sort_values(ascending=False)
 print(row.NAME, 'total',by.sum().round(2), 'class shares top', (by/by.sum()*100).round(3).to_dict())
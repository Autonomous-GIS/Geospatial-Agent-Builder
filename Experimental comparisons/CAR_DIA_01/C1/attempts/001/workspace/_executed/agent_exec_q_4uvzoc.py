import os, pandas as pd, geopandas as gpd
from shapely.geometry import Point
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
counties=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'))
metro=['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise']
c= counties[(counties.STATEFP=='48')&counties.NAME.isin(metro)].copy()
x=D[(D.state=='TX')&D.county.isin(metro)].copy()
pts=gpd.GeoDataFrame(x,geometry=gpd.points_from_xy(x.longitude,x.latitude),crs='EPSG:4326')
j=gpd.sjoin(pts,c[['NAME','geometry']],how='left',predicate='within')
print('counties',len(c),c[['NAME','GEOID']].sort_values('NAME').values.tolist())
print('spatial join counts',len(j),j.NAME.value_counts(dropna=False).to_dict())
print('text mismatch',int((j.county!=j.NAME).sum()),j[j.county!=j.NAME][['hospital_id','name','county','NAME','latitude','longitude']].to_string(index=False))

import geopandas as gpd, pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg'); t=gpd.read_file(p)
print('tract shape/crs',t.shape,t.crs,'counties',t.groupby(['STATEFP','COUNTYFP']).size().to_dict())
d=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
a=d[(d.state=='AZ')&(d.county_fips==4019)&(d.status=='OPEN')]
print('AZ Pima OPEN',len(a)); print('OPEN AZ',sum((d.state=='AZ')&(d.status=='OPEN')))
print('coord ranges',d.latitude.min(),d.latitude.max(),d.longitude.min(),d.longitude.max(),'na',d[['latitude','longitude']].isna().sum().to_dict())
print('tract geoms valid',t.geometry.is_valid.sum(), 'intpt ranges',t.INTPTLAT.min(),t.INTPTLAT.max(),t.INTPTLON.min(),t.INTPTLON.max())
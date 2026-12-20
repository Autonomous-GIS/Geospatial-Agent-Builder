import geopandas as gpd,pandas as pd,os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
co=gpd.read_file(D/'counties.geojson'); co['GEOID']=co.GEOID.astype(str).str.zfill(5); co=co[co.GEOID.isin(['04013','04021','04019'])][['GEOID','NAME','geometry']].to_crs('EPSG:5070')
h=pd.read_csv(D/'hospitals.csv'); h['cf']=h.county_fips.astype(str).str.zfill(5); target=['04013','04021','04019']; ho=h[(h.state=='AZ')&(h.status=='OPEN')&h.cf.isin(target)].copy()
pts=gpd.GeoDataFrame(ho,geometry=gpd.points_from_xy(ho.longitude,ho.latitude),crs='EPSG:4326').to_crs('EPSG:5070')
j=gpd.sjoin(pts,co,how='left',predicate='within',lsuffix='h',rsuffix='c')
print(j.columns.tolist())
print('within match:',((j.cf==j.GEOID)).sum(),'of',len(j),'missing',int(j.GEOID.isna().sum()))
print('mismatch',j[j.cf!=j.GEOID][['hospital_id','county','cf','GEOID']].to_string(index=False))
print('bbox validity', ho.latitude.between(31,37).all(),ho.longitude.between(-115,-108).all())
# hospital counts all rows fips/state/check names
print('all target fips records status/counties:')
print(h[(h.state=='AZ') & h.cf.isin(target)].groupby(['cf','county','status']).size().to_string())
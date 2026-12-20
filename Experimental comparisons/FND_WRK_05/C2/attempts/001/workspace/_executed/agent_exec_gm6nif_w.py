import geopandas as gpd,pandas as pd, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
co=gpd.read_file(D/'counties.geojson')
print(co[co.GEOID.astype(str).str.zfill(5).isin(['04013','04021','04019'])][['GEOID','NAME','CENSUSAREA']].to_string(index=False))
roads=gpd.read_file(D/'roads_az.gpkg')
print('roads',len(roads),'crs',roads.crs,'geomtypes',roads.geom_type.value_counts().to_dict(),'null',roads.geometry.isna().sum(),'empty',roads.geometry.is_empty.sum())
print('state',roads.state_code.value_counts(dropna=False).head(10).to_dict())
print('county geoid target',roads[roads.county_geoid.astype(str).isin(['04013','04021','04019'])].county_geoid.value_counts().to_dict())
print('all AZ counties',roads[roads.state_code=='AZ'].county_geoid.nunique(), roads.loc[roads.state_code=='AZ','county_geoid'].astype(str).str.len().value_counts().to_dict())
h=pd.read_csv(D/'hospitals.csv'); print('status',h.status.value_counts(dropna=False).to_dict()); print('az',h.state.value_counts(dropna=False).head().to_dict()); print('target h',h[h.county.isin(['Maricopa','Pinal','Pima'])].groupby(['county','status']).size().to_dict())
p=pd.read_csv(D/'county_population.csv'); print(p[(p.county_name.str.contains('Maricopa|Pinal|Pima')) & (p.state_name=='Arizona')].to_string(index=False))
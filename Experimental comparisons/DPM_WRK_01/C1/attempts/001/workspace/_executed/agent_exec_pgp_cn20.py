import os,pandas as pd,geopandas as gpd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'tx_county_services.csv',dtype={'GEOID':str,'county_fips':str}); g=gpd.read_file(w/'tx_county_services.gpkg')
print('csv shape',d.shape,'gpkg',g.shape,'crs',g.crs,'geometry types',g.geom_type.value_counts().to_dict())
print('county population sum',d.population_2024.sum(),'facility count',d.hospital_count.sum(),'status totals',d[['open_hospital_count','closed_hospital_count','status_other_or_missing_count']].sum().to_dict())
print('bed totals',d[['beds_reported_all_sum','beds_reported_open_sum','hospitals_with_beds_all_count','hospitals_with_beds_open_count','hospitals_missing_beds_count']].sum().to_dict())
print('zero facility',int((d.hospital_count==0).sum()),'missing population',int(d.population_2024.isna().sum()),'invalid geom',int((~g.geometry.is_valid).sum()))
print(d.sort_values('population_2024',ascending=False).head(5)[['GEOID','county_name','population_2024','hospital_count','beds_reported_all_sum']].to_string(index=False))
print('files',[(p.name,p.stat().st_size) for p in w.glob('*') if p.name.startswith(('tx_county','build_services'))])
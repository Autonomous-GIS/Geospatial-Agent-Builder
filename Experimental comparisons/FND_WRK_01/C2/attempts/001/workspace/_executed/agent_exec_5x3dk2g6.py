from pathlib import Path
import os, pandas as pd, geopandas as gpd, json
out=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
c=pd.read_csv(out/'monitored_counties_2024.csv',dtype={'county_fips':str})
g=gpd.read_file(out/'monitored_counties_2024.gpkg')
d=pd.read_csv(data/'pm25_daily.csv')
d=d[(d.state_fips==53)&d.date_local.astype(str).str.startswith('2024-')]
print('deliverables',[(p.name,p.exists(),p.stat().st_size) for p in [out/'monitored_counties_2024.csv',out/'monitored_counties_2024.gpkg',out/'methods.md']])
print('input rows filtered',len(d),'states',d.state_fips.unique().tolist(),'date bounds',d.date_local.min(),d.date_local.max(),'units',d.units.unique().tolist(),'duration',d.sample_duration.value_counts().to_dict())
print('site-poc distinct',d[['county_fips','site_num','poc']].drop_duplicates().shape[0])
print('csv rows',len(c),'gpkg',len(g),'CRS',g.crs,'geometry valid',g.geometry.is_valid.all(),'same FIPS sequence',c.county_fips.tolist()==g.county_fips.tolist())
print('top results',c[['county_name','peak_daily_mean_ug_m3','peak_date_local','peak_sample_duration']].head().to_dict('records'))
print('methods has embedded code', '```python' in (out/'methods.md').read_text(), 'primary definition', 'maximum' in (out/'methods.md').read_text().lower())

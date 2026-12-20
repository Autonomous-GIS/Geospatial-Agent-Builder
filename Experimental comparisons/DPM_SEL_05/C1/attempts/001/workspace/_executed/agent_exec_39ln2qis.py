import pandas as pd, geopandas as gpd, pathlib, os
base=pathlib.Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(base/'pm25_daily.csv',dtype={'state_fips':'string','county_fips':'string','site_num':'string','poc':'string'}); pa=d[(d.state_fips=='42') & d.date_local.str.startswith('2024')].copy()
k=['state_fips','county_fips','site_num','poc','date_local']; du=pa[pa.duplicated(k,False)]
print('dup rows',len(du),'duplicate groups',du.groupby(k,dropna=False).ngroups)
print(du.sort_values(k).head(12).to_string(index=False))
print('durations',pa.sample_duration.value_counts().to_dict(),'units',pa.units.value_counts().to_dict())
# county fields details
c=gpd.read_file(base/'counties.geojson'); print(c[c.STATEFP=='42'][['GEOID','STATEFP','COUNTYFP','NAME']].to_string(index=False))

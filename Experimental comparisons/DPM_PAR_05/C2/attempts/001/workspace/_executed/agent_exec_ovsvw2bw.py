import pandas as pd, geopandas as gpd, json, pathlib, os
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(root/'hospitals.csv', dtype={'hospital_id':'string','county_fips':'string'})
print('rows',len(df),'states',df.state.nunique(),'status',df.status.value_counts(dropna=False).to_dict())
print(df.dtypes.to_dict())
wa=df[(df.state=='WA') & (df.county.str.casefold()=='king')]
print('WA king all',len(wa),'status',wa.status.value_counts(dropna=False).to_dict())
print(wa[['hospital_id','name','county','county_fips','latitude','longitude','beds','type','status']].to_string(index=False))
print('countyfips',wa.county_fips.value_counts(dropna=False).to_dict())
# boundary
counties=gpd.read_file(root/'counties.geojson')
king=counties[counties['GEOID']=='53033']
print('king boundary',len(king),king.crs)

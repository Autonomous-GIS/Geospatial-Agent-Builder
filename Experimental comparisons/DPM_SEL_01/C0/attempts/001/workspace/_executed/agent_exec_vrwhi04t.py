import os,json,pandas as pd
p=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(p+'/hospitals.csv'); az=df[df.state=='AZ'].copy(); print(az.shape); print(az.groupby(['county','county_fips']).size().to_string()); print('fips-zfill unique', sorted(az.county_fips.astype(str).str.zfill(5).unique())); print('bounds',az.longitude.min(),az.longitude.max(),az.latitude.min(),az.latitude.max()); print('not AZ ranges?')
print(az[~az.county_fips.astype(str).str.zfill(5).str.startswith('04')].to_string(index=False));print('CRS',json.load(open(p+'/counties.geojson')).get('crs'))
try:
 import geopandas as gpd; print('gpd',gpd.__version__)
except Exception as e: print('gpd err',e)

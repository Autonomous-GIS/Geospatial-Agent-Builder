import geopandas as gpd, os, pandas as pd
r=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_wa.gpkg')
print(r.MTFCC.value_counts(dropna=False).to_string());print('RTTYP',r.RTTYP.value_counts(dropna=False).to_dict()); print('county attr mismatch?')
print(r.county_geoid.isna().sum(), r.state_code.value_counts(dropna=False).to_dict(),r.county_geoid.nunique())
print('empty/invalid',r.geometry.is_empty.sum(),r.geometry.is_valid.sum(),r.geometry.length.describe(percentiles=[.5,.9,.99]).to_dict())
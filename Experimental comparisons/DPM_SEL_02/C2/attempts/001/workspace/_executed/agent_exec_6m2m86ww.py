import os, json
from pathlib import Path
import pandas as pd, geopandas as gpd
root=Path(os.environ['AGENT_DATA_DIR']); csv=root/'acs_wa.csv'; gpkg=root/'tracts_wa.gpkg'
df=pd.read_csv(csv,dtype='string',keep_default_na=False)
gdf=gpd.read_file(gpkg,layer='tracts')
print('geom rows',len(gdf),'unique',gdf.GEOID.nunique(),'county counts',gdf.COUNTYFP.value_counts().to_dict())
print('csv rows',len(df),'unique geoid',df.GEOID.nunique(),'county counts',df.county.value_counts().to_dict())
print('dups csv',df.GEOID[df.GEOID.duplicated()].head(10).tolist(),'dups geom',gdf.GEOID[gdf.GEOID.duplicated()].head(10).tolist())
kingdf=df[df.county.eq('033')]; kinggeo=gdf[gdf.COUNTYFP.eq('033')]
print('King counts',len(kinggeo),len(kingdf),'geoid intersection',len(set(kinggeo.GEOID)&set(kingdf.GEOID)))
print('geom missing stats',sorted(set(kinggeo.GEOID)-set(kingdf.GEOID))[:20]); print('stats missing geom',sorted(set(kingdf.GEOID)-set(kinggeo.GEOID))[:20])
for col in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 vals=pd.to_numeric(df[col],errors='coerce'); print(col,'bad',int(vals.isna().sum()),'range',vals.min(),vals.max())
print('King sample',kingdf.head(2).to_dict('records'))
print('geometry invalid',int((~gdf.geometry.is_valid).sum()),'null',int(gdf.geometry.isna().sum()),'empty',int(gdf.geometry.is_empty.sum()),'bounds',gdf.total_bounds.tolist())

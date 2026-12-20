import pandas as pd, geopandas as gpd, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(r/'hospitals.csv')
print('states PA',len(h[h.state=='PA'])); print('status',h.status.value_counts(dropna=False).to_dict()); print('types',h.type.value_counts(dropna=False).head(15).to_dict()); print('PA county fips',h[h.state=='PA'].county_fips.unique()[:10]); print('Centre candidates',h[(h.county_fips==42027) | (h.county.str.contains('Centre',case=False,na=False))].to_string(index=False))
t=gpd.read_file(r/'tracts_pa.gpkg'); print('tracts',len(t),'counties',t.groupby('COUNTYFP').size().to_dict().get('027')); print(t[t.COUNTYFP=='027'][['GEOID','NAME','INTPTLAT','INTPTLON']].head(3).to_string(index=False))

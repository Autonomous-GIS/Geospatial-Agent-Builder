import pandas as pd, os, geopandas as gpd, numpy as np
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(b/'hospitals.csv'); g=gpd.read_file(b/'tracts_az.gpkg')
print('sources',h.source.value_counts(dropna=False).to_dict())
print('states AZ records',len(h[h.state=='AZ']),'statuses among AZ',h[h.state=='AZ'].status.value_counts().to_dict())
openaz=h[(h.state=='AZ')&(h.status=='OPEN')]
print('hospital IDs example',openaz[['hospital_id','name','county','county_fips','type','beds']].head().to_string(index=False))
print('intpt all numeric',g.INTPTLAT.astype(float).notna().all(),g.INTPTLON.astype(float).notna().all())

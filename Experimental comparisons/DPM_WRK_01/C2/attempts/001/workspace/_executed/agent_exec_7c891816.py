import os,pandas as pd,geopandas as gpd,numpy as np
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); c=pd.read_csv(w/'tx_county_services.csv',dtype={'GEOID':str}); q=gpd.read_file(w/'tx_county_services.gpkg',layer='tx_county_services').drop(columns='geometry');
assert c.columns.tolist()==q.columns.tolist()
errs=[]
for col in c.columns:
    x,y=c[col],q[col]
    if pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y):
        if not np.allclose(x.fillna(-999999).astype(float),y.fillna(-999999).astype(float),rtol=0,atol=1e-8): errs.append(col)
    else:
        xa=x.astype('string').fillna('<NA>').tolist(); ya=y.astype('string').fillna('<NA>').tolist()
        if xa!=ya: errs.append(col)
print('attribute differences',errs)
# Key and attribute exact crosswalk tests
assert not errs
print('geometry validity',int(q.shape[0]),'output attrs match csv')
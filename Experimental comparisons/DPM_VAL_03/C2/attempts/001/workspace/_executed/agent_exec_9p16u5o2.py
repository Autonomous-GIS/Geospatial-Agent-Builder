import pandas as pd, os
p=os.environ['AGENT_WORKSPACE']+'/validation.csv'; d=pd.read_csv(p); print(d.loc[d.check=='source_attribute_preservation',['details']].iloc[0,0]);
import geopandas as gpd
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(root/'hospitals.csv',low_memory=False); a=a[(a.state=='AZ')&(a.county=='Pima')&(a.county_fips==4019)&(a.status=='OPEN')].set_index('hospital_id').sort_index()
b=gpd.read_file(os.environ['AGENT_WORKSPACE']+'/validated_facilities.gpkg').set_index('hospital_id').sort_index()
for c in a.columns:
 x=a[c].reset_index(drop=True); y=b[c].reset_index(drop=True)
 if not bool((x.eq(y)|(x.isna()&y.isna())).all()):
  print(c,x.dtype,y.dtype)
  diff=~(x.eq(y)|(x.isna()&y.isna())); print(pd.DataFrame({'x':x[diff],'y':y[diff]}).head(10).to_string())
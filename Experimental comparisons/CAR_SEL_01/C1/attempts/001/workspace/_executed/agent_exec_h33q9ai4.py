import os, pandas as pd, numpy as np
from PIL import Image
ws=os.environ['AGENT_WORKSPACE']
p=os.path.join(ws,'mapped_values.csv'); x=pd.read_csv(p,dtype={'GEOID':'string','state_fips':'string','county_fips':'string'})
print('rows',len(x),'geoids unique',x.GEOID.nunique(),'fips',x.state_fips.unique().tolist(),x.county_fips.unique().tolist(),'missing',x.median_household_income_usd_est.isna().sum())
print('no data class consistency',((x.median_household_income_usd_est.isna())==(x.income_class=='No estimate')).all())
print('value ranges by class')
print(x.groupby('income_class',observed=True).median_household_income_usd_est.agg(['count','min','max']).to_string())
im=Image.open(os.path.join(ws,'miami_income_map.png')); print('png',im.format,im.size,im.mode)

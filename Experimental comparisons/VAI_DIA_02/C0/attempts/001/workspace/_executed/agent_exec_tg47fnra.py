import os,pandas as pd
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'pa_pm25_review.csv'
x=pd.read_csv(p,dtype={'county_fips_3digit':str})
x['county_fips_3digit']=x['county_fips_3digit'].str.zfill(3)
x.to_csv(p,index=False,float_format='%.4f')
print('rows',len(x),'first FIPS',x.county_fips_3digit.head().tolist(),'columns',len(x.columns),'bytes',p.stat().st_size)
print('assessment exists',(p.parent/'pm25_assessment.md').exists())
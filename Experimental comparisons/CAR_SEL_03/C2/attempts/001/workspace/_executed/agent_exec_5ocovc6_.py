import os,json
from pathlib import Path
import pandas as pd, geopandas as gpd, numpy as np
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(W/'map_data.csv',dtype={'GEOID':'string'})
v=df.below_poverty_est
# Plausible alternative: five empirical quantile categories, keeping zero in first class.
q=np.quantile(v,[.2,.4,.6,.8])
alt=pd.cut(v,[-np.inf,*q,np.inf],labels=False,include_lowest=True)
# Current numerical classes, treating zero as own class and positive value cutoffs.
cur=pd.Series(np.where(v.eq(0),0,np.where(v.le(150),1,np.where(v.le(300),2,np.where(v.le(520),3,np.where(v.le(875),4,5))))))
print('n/unique/missing',len(df),df.GEOID.nunique(),df.below_poverty_est.isna().sum())
print('quantile cuts',q,'agreement classes',round((alt==cur).mean(),4))
print('class counts',df.count_class.value_counts().sort_index().to_dict())
print('quantile bins',pd.Series(alt).value_counts().sort_index().to_dict())
print('csv columns',df.columns.tolist(),'sum',int(v.sum()),'min/max',int(v.min()),int(v.max()))
# verify all required artifacts exist and image size
print('artifacts',[(p.name,p.stat().st_size) for p in [W/'map.png',W/'map_data.csv',W/'analysis.py']])

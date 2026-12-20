import os, sqlite3, pandas as pd, geopandas as gpd, numpy as np
root=os.environ['AGENT_DATA_DIR']; db=sqlite3.connect(root+'/tracts_fl.gpkg')
print('gpkg metadata tables',pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%metadata%'",db).to_dict('records'))
df=pd.read_csv(root+'/acs_fl.csv',dtype={'GEOID':'string','state':'string','county':'string','tract':'string'})
m=df.loc[(df.state=='12')&(df.county=='086')].copy()
v=m.median_household_income_usd_est.dropna()
q=v.quantile([.2,.4,.6,.8])
print('quantile breaks',q.to_dict()); print('duplicates',q.duplicated().any())
bins=[-np.inf,*q.values,np.inf]
cl=pd.cut(v,bins=bins,labels=False,include_lowest=True)
print('counts',cl.value_counts().sort_index().tolist(),'range',v.min(),v.max(),'missing',m.median_household_income_usd_est.isna().sum())
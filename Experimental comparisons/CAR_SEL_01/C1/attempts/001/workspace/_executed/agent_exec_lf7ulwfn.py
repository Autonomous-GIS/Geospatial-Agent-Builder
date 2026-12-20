import os,pandas as pd, geopandas as gpd
root=os.environ['AGENT_DATA_DIR']
df=pd.read_csv(root+'/acs_fl.csv',dtype={'GEOID':'string','state':'string','county':'string','tract':'string'})
print('rows cols',df.shape,'dtype',df.dtypes.to_dict())
print('states',df.state.unique(),'county lengths',df.county.str.len().value_counts().to_dict())
print('cols missing',df.isna().sum().to_dict())
print('geoid dup',df.GEOID.duplicated().sum(),'Miami counties',df[df.county.str.zfill(3)=='086'].shape)
m=df[df.county.str.zfill(3)=='086']
print(m.head(3).to_string(index=False)); print(m.tail(3).to_string(index=False)); print('measure stats',m.median_household_income_usd_est.describe(percentiles=[.1,.25,.5,.75,.9]).to_string())
g=gpd.read_file(root+'/tracts_fl.gpkg',where="COUNTYFP = '086'")
print('geo shape',g.shape,'crs',g.crs, 'geoids',g.GEOID.nunique(),'dup',g.GEOID.duplicated().sum(),'bounds',g.total_bounds)
print('geometry',g.geom_type.value_counts().to_dict(),'missing',g.geometry.isna().sum(),'empty',g.geometry.is_empty.sum(),'invalid',(~g.geometry.is_valid).sum())
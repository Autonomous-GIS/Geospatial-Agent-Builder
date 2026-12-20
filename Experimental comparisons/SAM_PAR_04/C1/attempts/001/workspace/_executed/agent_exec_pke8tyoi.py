import os, geopandas as gpd, pandas as pd
p=os.environ['AGENT_DATA_DIR']+'/roads_pa.gpkg'
r=gpd.read_file(p, where="county_geoid = '42027'")
print('rows',len(r),'crs',r.crs,'null',r.geometry.isna().sum(),'empty',r.geometry.is_empty.sum(),'types',r.geom_type.value_counts().to_dict())
print('road type',r.RTTYP.value_counts(dropna=False).to_dict()); print('mtfcc',r.MTFCC.value_counts(dropna=False).to_dict());print('IDs dup',r.LINEARID.duplicated().sum(), 'geoms dup',r.geometry.to_wkb().duplicated().sum())
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv'); h=h[(h.state=='PA') & (h.county=='Centre') & (h.status=='OPEN')].copy(); print(h[['hospital_id','name','type','latitude','longitude']].to_string(index=False))
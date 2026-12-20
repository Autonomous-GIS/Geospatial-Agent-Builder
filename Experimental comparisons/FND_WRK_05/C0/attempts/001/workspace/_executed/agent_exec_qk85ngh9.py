import os, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); h=h[(h.state=='AZ')&h.county.isin(['Maricopa','Pinal','Pima'])]
print('n',len(h),'unique id',h.hospital_id.nunique(),'dup',h.duplicated('hospital_id').sum(),'coords missing',h[['latitude','longitude']].isna().any(axis=1).sum())
print(h[['county','hospital_id','name','type','status','latitude','longitude']].head(10).to_string(index=False))
# MTFCC distribution
r=gpd.read_file(D+'/roads_az.gpkg',where="county_geoid IN ('04013','04021','04019')")
print(r.MTFCC.value_counts().to_string())

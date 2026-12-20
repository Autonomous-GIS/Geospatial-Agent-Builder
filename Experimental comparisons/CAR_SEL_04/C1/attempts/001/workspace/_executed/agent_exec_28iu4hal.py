import geopandas as gpd,pandas as pd,os
b=os.environ['AGENT_DATA_DIR'];
r=gpd.read_file(b+'/roads_pa.gpkg',where="county_geoid = '42027'");print('roads',len(r),r.crs,r.MTFCC.value_counts().head(20).to_dict(),r.RTTYP.value_counts(dropna=False).to_dict());print(r.drop(columns='geometry').head(15).to_string(index=False));
h=pd.read_csv(b+'/hospitals.csv');x=h[(h.county_fips==42027)&(h.status.astype(str).str.upper()=='OPEN')];print('hosp count',len(x));print(x[['hospital_id','name','county','latitude','longitude','type','status']].to_string(index=False))
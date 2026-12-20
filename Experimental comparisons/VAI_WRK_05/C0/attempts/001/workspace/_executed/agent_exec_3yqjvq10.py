import os, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); w=h[(h.state=='WA')&(h.status=='OPEN')]
print('WA open count',len(w),'by counties of interest',w[w.county_fips.isin([53033,53053])].groupby(['county','type']).size().to_string())
print('tract CRS area etc')
t=gpd.read_file(D+'/tracts_wa.gpkg'); print(t.dtypes.to_string()); print(t[t.COUNTYFP.isin(['033','053'])].groupby('COUNTYFP').size());
a=pd.read_csv(D+'/acs_wa.csv'); print(a.GEOID.dtype,a.GEOID.str.len().value_counts().to_dict()); print(a[a.GEOID.str[:5].isin(['53033','53053'])].groupby(a.GEOID.str[:5]).agg(n=('GEOID','size'),pop=('total_population_est','sum')).to_string())
r=gpd.read_file(D+'/roads_wa.gpkg'); print(r.county_geoid.value_counts().head()); print(r[r.county_geoid.isin(['53033','53053'])].groupby(['county_geoid','MTFCC']).size().to_string())
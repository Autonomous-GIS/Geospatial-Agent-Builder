import pandas as pd, geopandas as gpd, os, numpy as np
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); g=gpd.read_file(D+'/tracts_wa.gpkg'); a=pd.read_csv(D+'/acs_wa.csv')
king=h[(h.state=='WA')&(h.county_fips.astype(str).str.zfill(5)=='53033')]
print(king.status.value_counts(), '\nOPEN types\n',king[king.status=='OPEN'].type.value_counts(dropna=False))
print('duplicate coords',king[king.status=='OPEN'].groupby(['latitude','longitude']).size().sort_values(ascending=False).head(10))
kg=g[g.GEOID.astype(str).str.zfill(11).str.startswith('53033')].copy(); print('tracts',len(kg)); print(kg[['GEOID','NAMELSAD','INTPTLAT','INTPTLON']].head())
print('pop tract count',len(a[a.GEOID.astype(str).str.startswith('53033')]),a.GEOID.dtype)
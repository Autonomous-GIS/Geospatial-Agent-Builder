import os,pandas as pd,geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(D+'/hospitals.csv'); print(h.state.value_counts().head()); print(h.status.value_counts(dropna=False)); print(h[(h.state=='WA')].shape, h[(h.state=='WA')].status.value_counts(dropna=False)); print(h[(h.state=='WA')].groupby('county').size().sort_values(ascending=False).head(12))
co=gpd.read_file(D+'/counties.geojson'); print(co[co.GEOID.isin(['53033','53053'])][['GEOID','NAME','CENSUSAREA']])
r=gpd.read_file(D+'/roads_wa.gpkg'); print('roads target county geoid',r[r.county_geoid.isin(['53033','53053'])].groupby('county_geoid').size()); print('unique id?',r.LINEARID.nunique(),r.duplicated('LINEARID').sum()); print(r[r.county_geoid.isin(['53033','53053'])].MTFCC.value_counts().head(15))
a=pd.read_csv(D+'/acs_wa.csv',dtype={'GEOID':str}); print(a.GEOID.str[:5].value_counts().loc[['53033','53053']]); print(a[a.GEOID.str[:5].isin(['53033','53053'])][['GEOID','total_population_est']].describe())
print('tracts ids',gpd.read_file(D+'/tracts_wa.gpkg').GEOID.str[:5].value_counts().loc[['53033','53053']])
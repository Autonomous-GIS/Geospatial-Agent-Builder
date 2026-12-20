import geopandas as gpd, pandas as pd, pathlib, os, json, shapely
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); acs=pd.read_csv(root/'acs_pa.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str})
ct=acs[(acs.state=='42')&(acs.county=='027')].copy()
for c in ['poverty_universe_est','below_poverty_est']:
 ct[c]=pd.to_numeric(ct[c],errors='coerce')
ct['rate']=ct.below_poverty_est/ct.poverty_universe_est
print('ct count',len(ct),'duplicate geoid',ct.GEOID.duplicated().sum(),'nulls',ct[['poverty_universe_est','below_poverty_est','rate']].isna().sum().to_dict())
print('invalid denominator', (ct.poverty_universe_est<=0).sum(), 'rate bounds',ct.rate.min(),ct.rate.max(),'median',ct.rate.median())
print(ct[['GEOID','NAME','poverty_universe_est','below_poverty_est','rate']].sort_values('rate').to_string(index=False))
g=gpd.read_file(root/'tracts_pa.gpkg'); gc=g[(g.STATEFP=='42')&(g.COUNTYFP=='027')].copy()
print('geometry count',len(gc),'unique ids',gc.GEOID.nunique(),'missing/empty',gc.geometry.isna().sum(),gc.geometry.is_empty.sum(),'invalid',(~gc.geometry.is_valid).sum(),'types',gc.geom_type.value_counts().to_dict())
print('join differences geo only',set(gc.GEOID)-set(ct.GEOID),'csv only',set(ct.GEOID)-set(gc.GEOID))
print('versions shapely',shapely.__version__,'geopandas',gpd.__version__)

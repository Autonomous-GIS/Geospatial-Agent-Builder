import pandas as pd, os, geopandas as gpd
w=os.environ['AGENT_WORKSPACE']; c=pd.read_csv(w+'/tx_county_services.csv',dtype={'GEOID':str}); g=gpd.read_file(w+'/tx_county_services.gpkg',layer='tx_county_services')
print(c.shape,len(c.columns),g.shape,g.crs)
print('unique ids',c.GEOID.nunique(),g.GEOID.nunique(),'identical',set(c.GEOID)==set(g.GEOID))
print('county examples',c[['GEOID','county_name','population_2024','hospitals_recorded','hospitals_open','beds_open_sum_known']].head(4).to_dict('records'))
print('nulls',c.isna().sum()[c.isna().sum()>0].to_dict(),'empty geom',g.geometry.is_empty.sum(),'invalid',(~g.geometry.is_valid).sum())
print('types', [x for x in c.columns if x.startswith('hospitals_type_')])
print('zero record counties',int((c.hospitals_recorded==0).sum()),'hospital totals',c.hospitals_recorded.sum(),c.hospitals_open.sum(),c.hospitals_closed.sum())
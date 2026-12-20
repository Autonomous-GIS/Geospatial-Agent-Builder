import geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(D+'/park_property_area_nta.gpkg')
cols=['boroname','nta2020','ntaname','park_property_fraction','park_property_m2','total_population_estimate','geography_support']
print(g[cols].sort_values('park_property_fraction').groupby('boroname',group_keys=False).head(12).to_string(index=False))
print('\nGeography support:',g.geography_support.value_counts(dropna=False).to_dict())
print('\nFraction thresholds')
for b,d in g.groupby('boroname'):
 print(b, 'zero',sum(d.park_property_fraction==0),'<1%',sum(d.park_property_fraction<.01),'under 3%',sum(d.park_property_fraction<.03))
try:
 x=g.to_crs('EPSG:2263'); print('projected bounds',x.total_bounds)
except Exception as e: print('projection failed',repr(e))
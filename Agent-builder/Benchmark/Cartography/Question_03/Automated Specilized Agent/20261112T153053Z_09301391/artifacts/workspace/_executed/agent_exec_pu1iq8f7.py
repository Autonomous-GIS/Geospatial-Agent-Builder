import geopandas as gpd, os, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']; a=gpd.read_file(D+'/nta_population_brooklyn.gpkg'); b=gpd.read_file(D+'/park_property_area_nta.gpkg'); b=b[b.borocode.astype(str)=='3'].copy()
print('key equality',set(a.nta2020)==set(b.nta2020),'join counts',a.nta2020.isin(b.nta2020).sum())
print('pop nulls',a[['age65_count_estimate','total_population_estimate','age65_share_pct']].isna().sum().to_dict(),'zeros', (a.age65_count_estimate==0).sum())
print('pop min max',a.age65_count_estimate.min(),a.age65_count_estimate.max(),a.age65_share_pct.min(),a.age65_share_pct.max())
print('age count quintile quantiles',a.age65_count_estimate.quantile([0,.2,.4,.6,.8,1]).round(0).to_dict())
print('fraction quintiles',b.park_property_fraction.quantile([0,.2,.4,.6,.8,1]).round(3).to_dict())
print('high count')
print(a.nlargest(12,'age65_count_estimate')[['nta2020','ntaname','age65_count_estimate','age65_share_pct']].to_string(index=False))
print('high coverage')
print(b.nlargest(12,'park_property_fraction')[['nta2020','ntaname','park_property_fraction','park_property_m2']].to_string(index=False))
print('low coverage >0?')
print(b.nsmallest(12,'park_property_fraction')[['nta2020','ntaname','park_property_fraction']].to_string(index=False))
# combined
j=a.merge(b[['nta2020','park_property_fraction']],on='nta2020'); print('pearson count fraction',j[['age65_count_estimate','park_property_fraction']].corr().iloc[0,1]); print('pearson share frac',j[['age65_share_pct','park_property_fraction']].corr().iloc[0,1]);
print('overall park fraction area weighted? sum / area')
# geometrical area equal area
x=a.to_crs('EPSG:2263'); ar=x.area
print((b.park_property_m2.sum(),b.park_property_m2.sum()/1e6, (b.park_property_m2.sum()/ar.sum())*100, ar.sum()/1e6))
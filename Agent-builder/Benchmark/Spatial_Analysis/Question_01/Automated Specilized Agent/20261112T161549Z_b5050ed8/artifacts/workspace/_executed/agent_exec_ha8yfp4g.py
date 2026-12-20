import os, geopandas as gpd, pandas as pd, numpy as np, json
D=os.environ['AGENT_DATA_DIR']
pop=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg'))
pa=gpd.read_file(os.path.join(D,'park_property_area_nta.gpkg'))
b=pa[pa.boroname=='Brooklyn'].copy()
d=pop.merge(b[['nta2020','park_property_m2','park_property_fraction','park_data_semantics']],on='nta2020',how='left',validate='one_to_one')
print('join',len(d),'missing',d.park_property_m2.isna().sum(),'pop null',d.total_population_estimate.isna().sum(),'unique codes',d.nta2020.nunique())
d['m2_per_person']=d.park_property_m2/d.total_population_estimate
d['park_acres']=d.park_property_m2/4046.8564224
d['pop_per_park_acre']=d.total_population_estimate/d.park_acres
d['NTA_km2_approx']=d.shape_area.astype(float)/1e6 # check units later
cols=['nta2020','ntaname','total_population_estimate','park_property_m2','park_property_fraction','m2_per_person']
print('Population sum',d.total_population_estimate.sum(),'park prop m2 sum',d.park_property_m2.sum())
print('\nBOTTOM frac')
print(d.sort_values('park_property_fraction')[cols].head(20).to_string(index=False,formatters={'park_property_m2':'{:,.0f}'.format,'park_property_fraction':'{:.2%}'.format,'m2_per_person':'{:.2f}'.format,'total_population_estimate':'{:,.0f}'.format}))
print('\nBOTTOM per capita')
print(d.sort_values('m2_per_person')[cols].head(20).to_string(index=False,formatters={'park_property_m2':'{:,.0f}'.format,'park_property_fraction':'{:.2%}'.format,'m2_per_person':'{:.2f}'.format,'total_population_estimate':'{:,.0f}'.format}))
print('\nTOP population low metrics')
print(d.sort_values('total_population_estimate',ascending=False)[cols].head(25).to_string(index=False,formatters={'park_property_m2':'{:,.0f}'.format,'park_property_fraction':'{:.2%}'.format,'m2_per_person':'{:.2f}'.format,'total_population_estimate':'{:,.0f}'.format}))
print('\nrank correlations',d[['park_property_fraction','m2_per_person']].corr(method='spearman').iloc[0,1])
print('\nNTA area field sample',d[['shape_area','shape_leng']].head(3).to_dict('records'))
print('\nfootprint attributes for B')
fp=gpd.read_file(os.path.join(D,'park_property_footprints_nyc.gpkg'))
print(fp[fp.borough=='B']['mapped'].value_counts(dropna=False).to_dict(), 'retired',fp[fp.borough=='B']['retired'].value_counts(dropna=False).to_dict(), 'count',sum(fp.borough=='B'))
print('juris',fp[fp.borough=='B']['jurisdiction'].value_counts(dropna=False).head(12).to_dict())
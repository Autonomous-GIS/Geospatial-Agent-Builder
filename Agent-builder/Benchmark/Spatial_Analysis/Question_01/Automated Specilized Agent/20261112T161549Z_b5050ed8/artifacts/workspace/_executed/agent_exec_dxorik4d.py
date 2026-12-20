import os, geopandas as gpd, pandas as pd, numpy as np
from shapely.ops import unary_union
D=os.environ['AGENT_DATA_DIR']; nta=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg')); pa=gpd.read_file(os.path.join(D,'park_property_area_nta.gpkg')); fp=gpd.read_file(os.path.join(D,'park_property_footprints_nyc.gpkg'))
b=pa[pa.boroname=='Brooklyn'][['nta2020','park_property_m2','park_property_fraction']]
d=nta.merge(b,on='nta2020',how='left',validate='one_to_one'); d['m2pp']=d.park_property_m2/d.total_population_estimate
ntap=d.to_crs(2263); fpp=fp.to_crs(2263); pu=unary_union(fpp.geometry.values)
for m in (400,800): ntap[f'within_{m}m_pct']=ntap.geometry.intersection(pu.buffer(m*3.280833333333333)).area/ntap.geometry.area*100
ntap['geom_union_park_m2']=[pu.intersection(g).area*0.09290304 for g in ntap.geometry]
out=d[['nta2020','ntaname','total_population_estimate','park_property_m2','park_property_fraction','m2pp']].merge(ntap[['nta2020','within_400m_pct','within_800m_pct','geom_union_park_m2']],on='nta2020'); out['popn']=out.total_population_estimate
print('pop count',len(out),'pop valid',out.popn.notna().sum(),'zero prop residents',((out.popn>0)&(out.park_property_m2==0)).sum())
ratio=(out.park_property_m2-out.geom_union_park_m2).abs()/out.park_property_m2.replace(0,np.nan)
print('area check correlation/sums',out[['park_property_m2','geom_union_park_m2']].corr().iloc[0,1],round(out.park_property_m2.sum()),round(out.geom_union_park_m2.sum()),'relative difference p50,p90,max',np.nanpercentile(ratio,[50,90,100])*100)
valid=out[out.popn.notna()&(out.popn>=100)]
fmt={'popn':'{:,.0f}'.format,'park_property_m2':'{:,.0f}'.format,'park_property_fraction':'{:.2%}'.format,'m2pp':'{:.2f}'.format,'within_400m_pct':'{:.1f}%'.format,'within_800m_pct':'{:.1f}%'.format}
cols=['nta2020','ntaname','popn','park_property_m2','park_property_fraction','m2pp','within_400m_pct','within_800m_pct']
for metric in ['park_property_fraction','m2pp','within_400m_pct','within_800m_pct']:
 print('\nLOW',metric); print(valid.sort_values(metric)[cols].head(12).to_string(index=False,formatters=fmt))
print('\nMEDIANS',valid[['park_property_fraction','m2pp','within_400m_pct','within_800m_pct']].median().to_dict())
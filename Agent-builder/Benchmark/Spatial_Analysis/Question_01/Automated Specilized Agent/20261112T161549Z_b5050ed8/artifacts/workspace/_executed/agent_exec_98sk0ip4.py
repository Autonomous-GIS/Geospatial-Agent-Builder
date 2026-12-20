import os, geopandas as gpd, pandas as pd, numpy as np
from shapely.ops import unary_union
D=os.environ['AGENT_DATA_DIR']
nta=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg'))
pa=gpd.read_file(os.path.join(D,'park_property_area_nta.gpkg'))
fp=gpd.read_file(os.path.join(D,'park_property_footprints_nyc.gpkg'))
b=pa[pa.boroname=='Brooklyn'][['nta2020','park_property_m2','park_property_fraction']]
d=nta.merge(b,on='nta2020',how='left',validate='one_to_one')
d['m2pp']=d.park_property_m2/d.total_population_estimate
# projected geometries EPSG:2263, units US survey feet
ntap=d.to_crs(2263)
fpp=fp.to_crs(2263)
# union all mapped park-property footprint polygons across NYC; keep all given records and no status filter
park_union=unary_union(fpp.geometry.values)
# straight-line proximity footprint coverage: area fraction of NTA within 400/800m of any property polygon
for m in [400,800]:
 buf=park_union.buffer(m*3.280833333333333)
 ntap[f'within_{m}m_pct']=ntap.geometry.intersection(buf).area/ntap.geometry.area*100
# check physical property-area overlay to provided summary, using unioned park footprint clipped to each NTA
calc=[]
for _,r in ntap.iterrows():
 geomarea=park_union.intersection(r.geometry).area*0.09290304
 calc.append(geomarea)
ntap['geom_union_park_m2']=calc
out=d[['nta2020','ntaname','total_population_estimate','park_property_m2','park_property_fraction','m2pp']].merge(ntap[['nta2020','within_400m_pct','within_800m_pct','geom_union_park_m2']],on='nta2020')
out['pop']=out.total_population_estimate
print('population NTA count',len(out),'positive pop',out.pop.notna().sum(),'zero prop with residents',((out.pop>0)&(out.park_property_m2==0)).sum())
print('summary area correlation / sum',out[['park_property_m2','geom_union_park_m2']].corr().iloc[0,1],out.park_property_m2.sum(),out.geom_union_park_m2.sum())
print('area mismatch med/p90/max %',np.nanmedian(abs(out.park_property_m2-out.geom_union_park_m2)/out.park_property_m2.replace(0,np.nan))*100,np.nanpercentile(abs(out.park_property_m2-out.geom_union_park_m2)/out.park_property_m2.replace(0,np.nan),90)*100,np.nanmax(abs(out.park_property_m2-out.geom_union_park_m2)/out.park_property_m2.replace(0,np.nan))*100)
valid=out[out.pop.notna() & (out.pop>=100)]
for metric in ['park_property_fraction','m2pp','within_400m_pct','within_800m_pct']:
 print('\nLOW',metric)
 print(valid.sort_values(metric)[['nta2020','ntaname','pop','park_property_m2','park_property_fraction','m2pp','within_400m_pct','within_800m_pct']].head(15).to_string(index=False,formatters={'pop':'{:,.0f}'.format,'park_property_m2':'{:,.0f}'.format,'park_property_fraction':'{:.2%}'.format,'m2pp':'{:.2f}'.format,'within_400m_pct':'{:.1f}%'.format,'within_800m_pct':'{:.1f}%'.format}))
print('\nCross-metric selected low both area fraction and per cap')
low=valid.sort_values('m2pp').head(15)
print(low[['nta2020','ntaname','pop','park_property_m2','park_property_fraction','m2pp','within_400m_pct','within_800m_pct']].to_string(index=False,formatters={'pop':'{:,.0f}'.format,'park_property_m2':'{:,.0f}'.format,'park_property_fraction':'{:.2%}'.format,'m2pp':'{:.2f}'.format,'within_400m_pct':'{:.1f}%'.format,'within_800m_pct':'{:.1f}%'.format}))
print('\nthreshold overall median/pop area metrics',valid[['park_property_fraction','m2pp','within_400m_pct','within_800m_pct']].median().to_dict())
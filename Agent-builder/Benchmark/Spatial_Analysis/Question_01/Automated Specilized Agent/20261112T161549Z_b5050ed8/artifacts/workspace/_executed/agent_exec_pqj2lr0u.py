import os, geopandas as gpd, pandas as pd, numpy as np, json
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
nta=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg')); pa=gpd.read_file(os.path.join(D,'park_property_area_nta.gpkg'))
b=pa[pa.boroname=='Brooklyn'][['nta2020','park_property_m2','park_property_fraction']]
d=nta[['nta2020','ntaname','total_population_estimate','age65_count_estimate','age65_share_pct','shape_area']].merge(b,on='nta2020',how='left',validate='one_to_one')
d['m2_per_person']=d.park_property_m2/d.total_population_estimate
d['park_acres']=d.park_property_m2/4046.8564224
d['property_per_capita_rank_low']=d.m2_per_person.rank(method='min',ascending=True)
d['property_fraction_rank_low']=d.park_property_fraction.rank(method='min',ascending=True)
popd=d[d.total_population_estimate.notna() & (d.total_population_estimate>=100)].copy()
# Load already-computed spatial coverage again for persistence
fp=gpd.read_file(os.path.join(D,'park_property_footprints_nyc.gpkg'))
from shapely.ops import unary_union
ntap=d.to_crs(2263); fpp=fp.to_crs(2263); pu=unary_union(fpp.geometry.values)
for m in (400,800):
 buf=pu.buffer(m*3.280833333333333)
 ntap[f'within_{m}m_pct']=ntap.geometry.intersection(buf).area/ntap.geometry.area*100
cover=ntap[['nta2020','within_400m_pct','within_800m_pct']]
d=d.merge(cover,on='nta2020',validate='one_to_one')
popd=d[d.total_population_estimate.notna() & (d.total_population_estimate>=100)].copy()
for col in ['m2_per_person','park_property_fraction']:
 popd[col+'_rank']=popd[col].rank(method='min',ascending=True).astype(int)
for col in ['within_400m_pct','within_800m_pct']:
 popd[col+'_rank_low']=popd[col].rank(method='min',ascending=True).astype(int)
popd['park_property_fraction_pct']=100*popd.park_property_fraction
# Save all populated neighborhood summary with requested metrics
cols=['nta2020','ntaname','total_population_estimate','park_property_m2','park_acres','park_property_fraction_pct','m2_per_person','m2_per_person_rank','within_400m_pct','within_800m_pct','within_400m_pct_rank_low','age65_count_estimate','age65_share_pct']
popd[cols].sort_values('m2_per_person').to_csv(os.path.join(W,'brooklyn_park_property_screen.csv'),index=False)
# numeric summary
print('n resident NTAs',len(popd),'borough population',popd.total_population_estimate.sum(),'park area resident NTAs',popd.park_property_m2.sum(),'borough within-resident-NTAs m2/person',popd.park_property_m2.sum()/popd.total_population_estimate.sum())
print('median property fraction %',100*popd.park_property_fraction.median(),'median m2/person',popd.m2_per_person.median(),'p25,p75 m2/person',popd.m2_per_person.quantile([.25,.75]).to_dict(),'median 400m,800m',popd[['within_400m_pct','within_800m_pct']].median().to_dict())
print('bottom 15 full')
print(popd.sort_values('m2_per_person')[cols].head(15).to_string(index=False,formatters={'total_population_estimate':'{:,.0f}'.format,'park_property_m2':'{:,.0f}'.format,'park_acres':'{:.2f}'.format,'park_property_fraction_pct':'{:.2f}%'.format,'m2_per_person':'{:.2f}'.format,'within_400m_pct':'{:.1f}%'.format,'within_800m_pct':'{:.1f}%'.format,'age65_share_pct':'{:.1f}%'.format}))
# save state updated
p=os.path.join(W,'skill_task_state.json'); s=json.load(open(p)); s['verified_evidence'].update({'Brooklyn NTA join':{'features':69,'matched':69,'missing park-area summaries':0,'population_valid_ge_100':55,'population_null':14},'park footprint quality':{'features':len(fp),'valid_geometry':int(fp.geometry.is_valid.sum()),'empty_geometry':int(fp.geometry.is_empty.sum()),'Brooklyn footprint records':int((fp.borough=='B').sum()),'filtering':'All supplied footprints used; retired=False for all; mapped flag retained as unresolved status and not used as inclusion filter.'},'area_overlay_check':'Projected (EPSG:2263) footprint union clipped by Brooklyn NTAs matched supplied park_property_m2 with correlation 0.9999999999 and total absolute difference about 0.06% (small projection/area-method discrepancy).','proximity_proxy':'Union of all supplied NYC property footprints, including cross-borough neighbors, buffered in EPSG:2263; fraction of each NTA land polygon in 400 m and 800 m straight-line buffers. Area-weighted, not population-weighted; thresholds exploratory.'})
 s['completed_operations'] += ['Joined 69 Brooklyn NTAs to property area and ACS population; 55 have resident population >=100; 14 null-population NTAs excluded from per-capita ranking.','Computed property m²/resident and property fraction of NTA area; calculated all-footprint buffer proximity coverage at 400/800 m and checked overlay totals against the supplied property area summary.','Saved neighborhood screening metrics to brooklyn_park_property_screen.csv.']
 s['unresolved_assumptions'] += ['Park footprints can include properties with restricted/conditional access (field types include gardens, jointly operated sites, buildings and other categories); public accessibility, operating hours, capacity, amenities, condition and eligibility are not in the data.','No sub-NTA population locations or tract-specific denominators are supplied; proximity coverage is area-weighted, not people-weighted. Straight-line buffers omit street networks, barriers, entrances, and travel impedance.','Park area assigned to its containing NTA may miss cross-boundary park use; proximity buffers include properties across NTA/city boundaries, but property stock remains a within-NTA metric.']
 s['validation_gates'] += ['Overlay independent check passed: projected property footprint union areas agree with supplied summary to within 0.064% maximum relative difference.','Neighborhood ranks are descriptive within 55 populated NTAs; 400m and 800m cutoffs are screening thresholds only.']
 s['next_action']='Report the strongest low-stock plus weaker short-range coverage candidates; distinguish low property inventory from proximity proxy and public access.'
 json.dump(s,open(p,'w'),indent=2)
print('saved',os.path.join(W,'brooklyn_park_property_screen.csv'))
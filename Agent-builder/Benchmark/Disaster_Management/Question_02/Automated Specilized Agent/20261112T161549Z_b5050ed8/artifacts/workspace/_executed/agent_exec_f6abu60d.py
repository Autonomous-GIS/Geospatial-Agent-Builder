import os, json
from pathlib import Path
import geopandas as gpd
import pandas as pd
from shapely.ops import unary_union
from shapely.validation import explain_validity
from shapely.geometry import Polygon
base=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
fp=gpd.read_file(base/'ida_2021_lancaster_footprint.gpkg').to_crs('EPSG:26918')
sens=gpd.read_file(base/'ida_boundary_sensitivity.gpkg').to_crs('EPSG:26918')
tract=gpd.read_file(base/'lancaster_2020_population_tracts.gpkg').to_crs('EPSG:26918')
sch=gpd.read_file(base/'schools_lancaster_2021.gpkg').to_crs('EPSG:26918')
# Geometry QA
print('Validity:',{'fp_invalid':int((~fp.is_valid).sum()),'sens_invalid':int((~sens.is_valid).sum()),'tract_invalid':int((~tract.is_valid).sum())})
F=unary_union(fp.geometry.tolist()); S=unary_union(sens.geometry.tolist())
print('Zones areas km2:',F.area/1e6,S.area/1e6,'ratio',S.area/F.area)
print('Zone intersection km2',F.intersection(S).area/1e6,'F-only',F.difference(S).area/1e6,'S-only',S.difference(F).area/1e6,'IoU',F.intersection(S).area/F.union(S).area)
# estimate with fractional area of tract polygons
tract['pop']=pd.to_numeric(tract['P1_001N'])
tract['area_m2']=tract.geometry.area
results={}
per_tract=[]
for nm,zone in [('reconstructed',F),('sensitivity',S)]:
 vals=[]; records=[]
 for _,r in tract.iterrows():
  inter=r.geometry.intersection(zone).area
  frac=inter/r.area_m2 if r.area_m2 else 0
  est=r['pop']*frac
  vals.append(est)
  if est>0: records.append((r.GEOID, r['pop'], inter, frac, est))
 results[nm]={'exposed_pop_est':sum(vals),'tracts_intersected':sum(v>0 for v in vals),'max_tract_fraction':max([x[3] for x in records],default=0),'tracts':records}
# spatial overlap attributed population too
for nm,zone in [('overlap',F.intersection(S)),('reconstructed_only',F.difference(S)),('sensitivity_only',S.difference(F))]:
 total=sum(r['pop']*r.geometry.intersection(zone).area/r.geometry.area for _,r in tract.iterrows())
 results[nm+'_pop_est']=total
# schools point exposure via intersects
for nm,zone in [('reconstructed',F),('sensitivity',S)]:
 exposed=sch.geometry.apply(zone.intersects)
 results[nm]['schools_count']=int(exposed.sum())
 results[nm]['schools'] = sch.loc[exposed,'NAME'].tolist()
print('Results')
for k,v in results.items():
 if isinstance(v,dict): print(k,{a:b for a,b in v.items() if a!='tracts' and a!='schools'}, 'schools',v.get('schools'))
 else: print(k,v)
pop0=results['reconstructed']['exposed_pop_est']; pop1=results['sensitivity']['exposed_pop_est']
print('diff',pop1-pop0,'pct',100*(pop1-pop0)/pop0)
# write results, per-tract estimates and zone feature file (for reproducible artifact)
rows=[]
for _,r in tract.iterrows():
 row={'GEOID':r.GEOID,'population_2020':int(r['pop'])}
 for nm,zone in [('reconstructed',F),('sensitivity',S)]:
  inter=r.geometry.intersection(zone).area
  row[f'{nm}_area_fraction']=inter/r.geometry.area if r.geometry.area else 0
  row[f'{nm}_estimated_population']=r['pop']*row[f'{nm}_area_fraction']
 rows.append(row)
pd.DataFrame(rows).to_csv(ws/'tract_exposure_comparison.csv',index=False)
# Save zone boundaries to GPKG as comparison layers
out=gpd.GeoDataFrame({'zone':['reconstructed','sensitivity'],'geometry':[F,S]},crs='EPSG:26918')
out.to_file(ws/'flood_zone_comparison.gpkg',layer='comparison',driver='GPKG')
# JSON summary without large details
summary={'crs':'EPSG:26918','population_method':'tract area-weighted allocation of P1_001N','results':{k:{kk:vv for kk,vv in v.items() if kk not in ('tracts','schools')} if isinstance(v,dict) else v for k,v in results.items()},'population_percent_change_sensitivity_vs_reconstructed':100*(pop1-pop0)/pop0 if pop0 else None,'school_names':{k:results[k]['schools'] for k in ('reconstructed','sensitivity')},'geometry':{'reconstructed_area_km2':F.area/1e6,'sensitivity_area_km2':S.area/1e6,'intersection_km2':F.intersection(S).area/1e6,'reconstructed_only_km2':F.difference(S).area/1e6,'sensitivity_only_km2':S.difference(F).area/1e6,'iou':F.intersection(S).area/F.union(S).area}}
(ws/'exposure_comparison_summary.json').write_text(json.dumps(summary,indent=2))

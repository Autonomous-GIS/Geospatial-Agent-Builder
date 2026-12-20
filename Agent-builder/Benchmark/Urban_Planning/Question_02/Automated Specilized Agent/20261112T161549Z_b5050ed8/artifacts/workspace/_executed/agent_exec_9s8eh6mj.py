import os, json, numpy as np, pandas as pd, geopandas as gpd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
p=gpd.read_file(D/'bronx_housing_population_allocated.gpkg'); e=gpd.read_file(D/'bronx_housing_equal_nta_allocated.gpkg'); g=gpd.read_file(D/'nta_bronx.gpkg')
# Core join, support, and geometry assertions
assert p['nta2020'].is_unique and e['nta2020'].is_unique and g['nta2020'].is_unique
assert set(p.nta2020)==set(e.nta2020)==set(g.nta2020)
assert p.crs==e.crs==g.crs
pp=p.set_index('nta2020').sort_index(); ee=e.set_index('nta2020').sort_index(); gg=g.set_index('nta2020').sort_index()
geom_mismatches=sum(not pp.loc[k].geometry.equals(gg.loc[k].geometry) or not ee.loc[k].geometry.equals(gg.loc[k].geometry) for k in gg.index)
formula=12000*p.estimated_residents/p.estimated_residents.sum()
max_formula_err=float(np.max(np.abs(p.hypothetical_new_units.to_numpy()-formula.to_numpy())))
zero=int((p.estimated_residents==0).sum())
zero_equal=float(e.loc[e.nta2020.isin(p.loc[p.estimated_residents==0,'nta2020']),'hypothetical_new_units'].sum())
valid={name:int(layer.geometry.is_valid.sum()) for name,layer in [('population',p),('equal',e),('nta',g)]}
# crosscheck outputs
c=pd.read_csv(W/'bronx_allocation_comparison.csv')
print({'rows':(len(p),len(e),len(g),len(c)),'CRS':[str(x.crs) for x in [p,e,g]],'geometry_mismatches_vs_nta':geom_mismatches,'valid_geom_counts':valid,'scenario_sums':[float(p.hypothetical_new_units.sum()),float(e.hypothetical_new_units.sum())],'population_total':float(p.estimated_residents.sum()),'max_prop_formula_abs_error':max_formula_err,'equal_all_values_240':bool(np.allclose(e.hypothetical_new_units,240)),'zero_population_NTAs':zero,'equal_units_in_zero_population_NTAs':zero_equal,'comparison_sums':[float(c.hypothetical_new_units_pop.sum()),float(c.hypothetical_new_units_equal.sum()),float(c.delta_equal_minus_pop.sum())],'artifacts':[(f,(W/f).exists(),(W/f).stat().st_size if (W/f).exists() else None) for f in ['bronx_allocation_comparison.csv','bronx_allocation_shift_map.png','skill_task_state.json'])})

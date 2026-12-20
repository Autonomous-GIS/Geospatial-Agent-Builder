import os, geopandas as gpd, numpy as np, pandas as pd, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
allg=pd.concat([gpd.read_file(f) for f in sorted(root.glob('nta_population_*.gpkg'))],ignore_index=True)
v=allg[allg.age65_share_pct.notna()].copy()
recalc=100*v.age65_count_estimate/v.total_population_estimate
print('share formula max_abs_difference_pp',float((recalc-v.age65_share_pct).abs().max()))
print('valid denominator zero-or-negative',int((v.total_population_estimate<=0).sum()),'negative counts',int((v.age65_count_estimate<0).sum()),'shares outside 0..100',int(((v.age65_share_pct<0)|(v.age65_share_pct>100)).sum()))
print('duplicate borough/NTA id rows',int(allg.duplicated(['boroname','nta2020']).sum()))
print('all 151 geometry valid',bool(allg.geometry.is_valid.all()),'crs',str(allg.crs))
print('metadata',json.loads(Path(str(root/'nta_population_queens.gpkg')+'.metadata.json').read_text()))
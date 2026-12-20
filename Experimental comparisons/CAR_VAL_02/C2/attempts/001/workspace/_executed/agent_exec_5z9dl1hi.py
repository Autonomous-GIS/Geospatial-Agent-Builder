import os, json, hashlib
from pathlib import Path
import geopandas as gpd, pandas as pd, numpy as np, mapclassify
from PIL import Image
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR']); st=json.loads((w/'skill_task_state.json').read_text())
c=pd.read_csv(w/'county_classes.csv',dtype={'GEOID':str}); g=gpd.read_file(d/'counties.geojson'); p=pd.read_csv(d/'county_population.csv',dtype={'GEOID':str})
pa=g[g.STATEFP.astype(str).str.zfill(2)=='42'].merge(p[p.state_fips.eq(42)][['GEOID','population_2024']],on='GEOID',how='outer',validate='one_to_one',indicator=True)
assert len(pa)==67 and pa['_merge'].eq('both').all() and pa.GEOID.is_unique
m=c.merge(pa[['GEOID','population_2024','CENSUSAREA','geometry']],on='GEOID',how='outer',validate='one_to_one',indicator=True,suffixes=('_csv','_src'))
assert len(m)==67 and m['_merge'].eq('both').all()
assert np.allclose(m.density_per_sq_mi,m.population_2024_csv/m.land_area_sq_mi,rtol=1e-10,atol=1e-10)
assert np.allclose(m.land_area_sq_mi,m.CENSUSAREA,rtol=0,atol=1e-10)
assert m.geometry.notna().all() and m.geometry.apply(lambda x:x.is_valid).all() and m.CENSUSAREA.gt(0).all()
q=mapclassify.Quantiles(m.density_per_sq_mi,k=5); n=mapclassify.NaturalBreaks(m.density_per_sq_mi,k=5)
assert np.array_equal(m.quantile_class.to_numpy(),q.yb+1)
assert np.array_equal(m.natural_breaks_class.to_numpy(),n.yb+1)
assert np.allclose(st['method']['classifiers'][0]['upper-inclusive breaks'],q.bins)
assert np.allclose(st['method']['classifiers'][1]['upper-inclusive breaks'],n.bins)
assert m.quantile_label.notna().all() and m.natural_breaks_label.notna().all()
for f in ['pa_density_map_a.png','pa_density_map_b.png']:
 im=Image.open(w/f); assert im.format=='PNG' and im.width>1000 and im.height>1000
print('Audit PASS')
print('PA rows, complete match:',len(m),m['_merge'].eq('both').all())
print('geometry valid:',m.geometry.apply(lambda x:x.is_valid).sum(),'/',len(m),'source CRS:',g.crs)
print('quantile breaks/counts:',q.bins.tolist(),q.counts.tolist())
print('natural breaks/counts:',n.bins.tolist(),n.counts.tolist())
for f in ['pa_density_map_a.png','pa_density_map_b.png','county_classes.csv','skill_task_state.json']:
 x=w/f; print(f,x.stat().st_size,hashlib.sha256(x.read_bytes()).hexdigest()[:12])
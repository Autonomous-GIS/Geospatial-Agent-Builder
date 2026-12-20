import os, json, numpy as np, pandas as pd, geopandas as gpd
from pathlib import Path
from pyproj import Geod
from PIL import Image
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
s=gpd.read_file(D/'park_property_area_nta.gpkg')
o=gpd.read_file(W/'park_property_coverage_final.gpkg',layer='nta_coverage')
csv=pd.read_csv(W/'park_property_coverage_nta_values.csv')
sm=pd.read_csv(W/'park_property_coverage_borough_summary.csv')
print('source n/boro',len(s),s.groupby('boroname').size().to_dict())
print('export n/crs/unique keys',len(o),o.crs.to_epsg(),o.nta2020.nunique())
print('csv rows',len(csv),'nulls',csv[['nta2020','ntaname','boroname','park_property_fraction','coverage_class']].isna().sum().to_dict())
print('classes',o.coverage_class.value_counts().to_dict())
print('classes equal csv',o[['nta2020','coverage_class']].merge(csv[['nta2020','coverage_class']],on='nta2020',suffixes=('_g','_c')).eval('coverage_class_g == coverage_class_c').all())
print('null src share',int(s.park_property_fraction.isna().sum()),'range',float(s.park_property_fraction.min()),float(s.park_property_fraction.max()))
print('summary',sm[['borough','nta_count','area_weighted_coverage_pct','median_nta_coverage_pct']].round(3).to_dict('records'))
for name in ['park_property_coverage_brooklyn_queens_bronx.png','park_property_coverage_brooklyn_queens_bronx.pdf','park_property_coverage_final.gpkg','park_property_coverage_nta_values.csv','park_property_coverage_borough_summary.csv','skill_task_state.json']:
 p=W/name
 print(name,p.exists(),p.stat().st_size if p.exists() else None)
print('png pixels',Image.open(W/'park_property_coverage_brooklyn_queens_bronx.png').size)
print('state unresolved',json.loads((W/'skill_task_state.json').read_text())['unresolved_assumptions'])
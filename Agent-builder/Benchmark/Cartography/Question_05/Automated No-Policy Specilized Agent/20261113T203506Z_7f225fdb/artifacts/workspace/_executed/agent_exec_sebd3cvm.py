import os, json
from pathlib import Path
import geopandas as gpd, pandas as pd, numpy as np
D=Path(os.environ['AGENT_DATA_DIR']); s=gpd.read_file(D/'park_property_area_nta.gpkg'); d=gpd.read_file(D/'park_space_draft_map.gpkg')
x=s.merge(d,on='nta2020',how='outer',suffixes=('_src','_draft'),indicator=True)
x['draft_delta']=x.mapped_park_area-x.park_property_m2
x['calc_fraction']=x.park_property_m2/x.shape_area.astype(float)
print('join',x._merge.value_counts().to_dict(),'duplicates',s.nta2020.duplicated().sum(),d.nta2020.duplicated().sum())
print('draft error',x.draft_delta.abs().max(), 'ratioerr', (x.calc_fraction-x.park_property_fraction).abs().max())
print('property fraction >1', (x.calc_fraction>1).sum(), 'neg', (x.calc_fraction<0).sum())
print('borough stats')
print(s.assign(pct=100*s.park_property_fraction).groupby('boroname').pct.agg(['count','mean','median','min','max']).round(2).to_string())
print('Quantiles',s.park_property_fraction.quantile([0,.1,.2,.4,.6,.8,.9,.95,1]).to_dict())
print('High values')
print(s.nlargest(12,'park_property_fraction')[['boroname','ntaname','park_property_fraction','park_property_m2','shape_area']].to_string(index=False))
print('zero count',int((s.park_property_fraction==0).sum()))
try:
 from pyproj import CRS, Transformer, datadir
 print('projdata',datadir.get_data_dir()); tr=Transformer.from_crs('EPSG:4326','EPSG:2263',always_xy=True); print('transform',tr.transform(-73.9,40.7))
except Exception as e: print('proj failure',repr(e))
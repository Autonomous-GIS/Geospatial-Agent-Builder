import geopandas as gpd, os, numpy as np
from pathlib import Path
base=os.environ['AGENT_DATA_DIR']
for f in ['nta_population_brooklyn.gpkg','nta_population_queens.gpkg']:
 g=gpd.read_file(Path(base)/f)
 print(f, 'rows',len(g),'valid',g.geometry.is_valid.sum(),'empty',g.geometry.is_empty.sum(),'null share',g.age65_share_pct.isna().sum(),'population<100', (g.total_population_estimate<100).sum())
 print('borough',g.boroname.unique(),'names',g.ntaname.nunique(),'age share range',g.age65_share_pct.min(),g.age65_share_pct.max(),'mean',g.age65_share_pct.mean(),'median',g.age65_share_pct.median())
 print('null rows',g.loc[g.age65_share_pct.isna(),['ntaname','total_population_estimate','geography_support']].to_dict('records'))
try:
 import libpysal, esda
 print('spatial packages',libpysal.__version__,esda.__version__)
except Exception as e: print('libpysal/esda error',repr(e))
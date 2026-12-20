import geopandas as gpd, shapely, numpy as np, pandas as pd, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
src=gpd.read_file(D/'roads_wa.gpkg',layer='roads',where="county_geoid = '53033'")
out=gpd.read_file(W/'roads_reviewed.gpkg',layer='roads_reviewed')
# compare sorted source IDs, base attributes, geometric equality (order exactly keyed)
src=src.sort_values('LINEARID').reset_index(drop=True); out=out.sort_values('LINEARID').reset_index(drop=True)
print('IDs exact',src.LINEARID.equals(out.LINEARID))
for c in ['FULLNAME','RTTYP','MTFCC','state_code','county_geoid']:
 print(c,'exact',src[c].fillna('<NA>').equals(out[c].fillna('<NA>')))
eq=np.asarray(shapely.equals_exact(np.asarray(src.geometry.values,dtype=object),np.asarray(out.geometry.values,dtype=object),tolerance=0))
print('geometry equals exact count',int(eq.sum()),'of',len(eq))
# audit IDs and relevant metrics match inventory
au=pd.read_csv(W/'audit.csv').sort_values('LINEARID').reset_index(drop=True)
print('audit ids exact',au.LINEARID.astype(str).equals(out.LINEARID.astype(str)))
print('metrics NaN',out[['length_m','inside_kc_m','outside_kc_m']].isna().sum().to_dict())
print('reconcile max abs',np.max(np.abs(out.length_m-out.inside_kc_m-out.outside_kc_m)))
# verify script syntax and notes <400 words
import ast
ast.parse((W/'analysis.py').read_text()); print('syntax OK, note words',len((W/'decision_note.md').read_text().split()))

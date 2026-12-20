import os, geopandas as gpd, pandas as pd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
g=gpd.read_file(D/'H02_regional.gpkg'); h=g[g.huc12.notna()]
csv=pd.read_csv(W/'conestoga_wbd_upstream_units.csv',dtype={'huc12':str,'tohuc':str})
ids=set(csv.huc12)
sel=h[h.huc12.astype(str).isin(ids)]
print('set-equal',set(sel.huc12.astype(str))==ids,'n',len(sel),'area sum',sel.areasqkm.sum())
print('source load dates',[(int(v),pd.to_datetime(int(v),unit='ms',utc=True).isoformat()) for v in sorted(g.loaddate.dropna().unique())])
print('relevant source load dates',sorted({pd.to_datetime(int(v),unit='ms',utc=True).date().isoformat() for v in sel.loaddate.dropna()}))

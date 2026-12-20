import os, sqlite3, json, pandas as pd
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'brooklyn_public_services.gpkg'
g=pd.read_file(p,layer='facilities',engine='pyogrio')
print('optype',g.optype.value_counts(dropna=False).to_dict())
print('overlevel',g.overlevel.value_counts(dropna=False).to_dict())
print('servarea',g.servarea.value_counts(dropna=False).to_dict())
print('source domains',g.facdomain.value_counts().to_dict())
print('missing geometry zero coords', ((g.geometry.isna()) & (g.latitude.eq(0)) & (g.longitude.eq(0)) & (g.xcoord.eq(0)) & (g.ycoord.eq(0))).sum())
print('located zeros coord fields', ((g.geometry.notna()) & ((g.latitude.eq(0)) | (g.longitude.eq(0)) | (g.xcoord.eq(0)) | (g.ycoord.eq(0)))).sum())
print('capacity zeros', int(g.capacity.eq(0).sum()),'captype null',int(g.captype.isna().sum()))
print('source geometry input rows?')
con=sqlite3.connect(p); print('schema',con.execute('pragma table_info(facilities)').fetchall()); print('spatial index extension',con.execute("select extension_name from gpkg_extensions where table_name='facilities'").fetchall());con.close()

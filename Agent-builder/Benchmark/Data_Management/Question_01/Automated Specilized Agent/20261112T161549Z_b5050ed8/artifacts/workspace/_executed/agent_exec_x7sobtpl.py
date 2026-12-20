import os, sqlite3
from pathlib import Path
import geopandas as gpd
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'brooklyn_public_services.gpkg'
g=gpd.read_file(p,layer='facilities',engine='pyogrio')
print('optype',g.optype.value_counts(dropna=False).to_dict())
print('overlevel',g.overlevel.value_counts(dropna=False).to_dict())
print('servarea',g.servarea.value_counts(dropna=False).to_dict())
print('domains',g.facdomain.value_counts().to_dict())
print('missing geom plus zero coordinates',int(((g.geometry.isna()) & (g.latitude.eq(0)) & (g.longitude.eq(0)) & (g.xcoord.eq(0)) & (g.ycoord.eq(0))).sum()))
print('located with zero coordinate',int(((g.geometry.notna()) & ((g.latitude.eq(0)) | (g.longitude.eq(0)) | (g.xcoord.eq(0)) | (g.ycoord.eq(0)))).sum()))
print('capacity zeros',int(g.capacity.eq(0).sum()),'captype null',int(g.captype.isna().sum()))
con=sqlite3.connect(p); print('schema',con.execute('pragma table_info(facilities)').fetchall()); print('spatial index extension',con.execute("select extension_name from gpkg_extensions where table_name='facilities'").fetchall());con.close()

import os,sqlite3,collections
from pathlib import Path
import pandas as pd
from shapely.geometry import shape
import fiona
D=Path(os.environ['AGENT_DATA_DIR']); csvp=D/'facilities_brooklyn.csv'; gp=D/'nta_brooklyn.gpkg'
df=pd.read_csv(csvp,dtype={'geometry':str,'nta2020':str},low_memory=False)
print('alignment zero/null geo',int((df.latitude.eq(0)&df.longitude.eq(0)).sum()),int(df.geometry.isna().sum()),'mismatch masks',int((df.geometry.isna() != (df.latitude.eq(0)&df.longitude.eq(0))).sum()))
print('latlon extent nonzero',df.loc[df.latitude.ne(0),'latitude'].min(),df.loc[df.latitude.ne(0),'latitude'].max(),df.loc[df.longitude.ne(0),'longitude'].min(),df.loc[df.longitude.ne(0),'longitude'].max())
print('header',open(csvp,encoding='utf-8').readline().strip())
con=sqlite3.connect(gp)
print('contents',con.execute('select table_name,data_type,srs_id,min_x,min_y,max_x,max_y from gpkg_contents').fetchall())
print('metadata table exists',con.execute("select name from sqlite_master where type='table' and name='gpkg_metadata'").fetchall())
try:
 rows=con.execute('select md_scope,md_standard_uri,mime_type,length(metadata),substr(metadata,1,1200) from gpkg_metadata').fetchall();print('metadata',rows[:4])
except Exception as e: print('metadata error',str(e))
con.close()
with fiona.open(gp) as src:
 fs=list(src); print('featurecount',len(fs),'unique ntaname/codes',len({f['properties']['nta2020'] for f in fs}), 'bad geom',sum(not shape(f['geometry']).is_valid for f in fs),'empty',sum(shape(f['geometry']).is_empty for f in fs))

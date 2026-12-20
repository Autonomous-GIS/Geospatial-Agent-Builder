import os,sqlite3,json,hashlib
from pathlib import Path
import pandas as pd, geopandas as gpd
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
p=W/'brooklyn_city_facilities_inventory.gpkg'; src=D/'facilities_brooklyn.csv'
con=sqlite3.connect(p)
print('tables',con.execute("select name,type from sqlite_master where type in ('table','view') order by name").fetchall())
print('contents',con.execute('select table_name,data_type,srs_id,min_x,min_y,max_x,max_y from gpkg_contents').fetchall())
print('srs',con.execute('select srs_id,organization,organization_coordsys_id,definition from gpkg_spatial_ref_sys where srs_id=4326').fetchone())
print('gpkg row count',con.execute('select count(*) from brooklyn_facilities').fetchone()[0])
con.close()
g=gpd.read_file(p,layer='brooklyn_facilities')
s=pd.read_csv(src,dtype={'uid':'string','zipcode':'string','bin':'string','bbl':'string'})
print('source/output exact matching selected attributes', (g.uid.astype(str).tolist()==s.uid.astype(str).tolist()), 'uid set count',g.uid.nunique())
# compare exact values for available retained fields
cols=['facname','address','facgroup','factype','optype','source_latitude','source_longitude','source_geometry_wkt']
checks={}
for outc, sc in [('facname','facname'),('address','address'),('facgroup','facgroup'),('factype','factype'),('optype','optype'),('source_latitude','latitude'),('source_longitude','longitude'),('source_geometry_wkt','geometry')]:
 a=g[outc].fillna('<NA>').astype(str).tolist(); b=s[sc].fillna('<NA>').astype(str).tolist()
 checks[outc]=sum(x!=y for x,y in zip(a,b))
print('exact source-field mismatches',checks)
meta=json.loads((W/'brooklyn_city_facilities_inventory_metadata.json').read_text())
print('metadata fields',len(meta['fields']),'names unique',len(set(x['name'] for x in meta['fields']))==len(meta['fields']))
print('files',[(x.name,x.stat().st_size,hashlib.sha256(x.read_bytes()).hexdigest()[:16]) for x in [p,W/'brooklyn_city_facilities_inventory_metadata.json',W/'README_brooklyn_city_facilities_inventory.md']])
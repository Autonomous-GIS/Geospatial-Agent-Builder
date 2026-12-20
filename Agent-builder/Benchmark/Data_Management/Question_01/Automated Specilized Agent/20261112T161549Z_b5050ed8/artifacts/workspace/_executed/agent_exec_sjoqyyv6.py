import os, csv, json, hashlib, sqlite3
from pathlib import Path
import geopandas as gpd
import numpy as np
from pyproj import Transformer
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
files=['brooklyn_public_services.gpkg','README_brooklyn_public_services.md','brooklyn_public_services_metadata.json','skill_task_state.json']
print('workspace',W)
for n in files:
 p=W/n; print(n,p.exists(),p.stat().st_size if p.exists() else None)
gpkg=W/'brooklyn_public_services.gpkg'; src=D/'facilities_brooklyn.csv'
with src.open(newline='',encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
g=gpd.read_file(gpkg,layer='facilities',engine='pyogrio')
print('readback',len(g),'crs',g.crs,'geometry null',int(g.geometry.isna().sum()),'point',int(g.geom_type.eq('Point').sum()),'uid null/unique',int(g.uid.isna().sum()),int(g.uid.nunique()))
print('source rows',len(rows),'source unique ids',len(set(r['uid'] for r in rows)))
# Independently verify all source WKT counts, missing-coordinate pattern, IDs, operator classes, output metadata.
blank_geom=[r for r in rows if not r['geometry']]
print('blank WKT',len(blank_geom),'blank WKT all zero coords',all(all(r[k] in ('0','0.0') for k in ['latitude','longitude','xcoord','ycoord']) for r in blank_geom))
print('nonblank source WKT',len(rows)-len(blank_geom),'source labeled boroughs',set(r['boro'] for r in rows),'codes',set(r['borocode'] for r in rows))
print('operator counts',g.optype.value_counts(dropna=False).to_dict())
# CRS cross-check using output geometries to supplied lat/lon
xf=Transformer.from_crs('EPSG:2263','EPSG:4326',always_xy=True)
sel=g.loc[g.geometry.notna()]
xlon,xlat=xf.transform(sel.geometry.x.values,sel.geometry.y.values)
print('max abs degree diffs',float(np.max(np.abs(xlon-sel.longitude.values))),float(np.max(np.abs(xlat-sel.latitude.values))))
# output/metadata integrity
con=sqlite3.connect(gpkg)
print('contents',con.execute('select table_name,data_type,srs_id from gpkg_contents').fetchall())
print('geometry columns',con.execute('select table_name,column_name,geometry_type_name,srs_id from gpkg_geometry_columns').fetchall())
print('rtree',con.execute("select extension_name from gpkg_extensions where table_name='facilities'").fetchall())
con.close()
meta=json.loads((W/'brooklyn_public_services_metadata.json').read_text())
print('metadata hash matches?',meta['prepared_dataset']['sha256']==hashlib.sha256(gpkg.read_bytes()).hexdigest())
print('metadata counts',meta['prepared_dataset']['feature_records'],meta['crs_and_location']['located_records'],meta['crs_and_location']['missing_geometry_records'])
print('facgroup n',g.facgroup.nunique(),'facdomain n',g.facdomain.nunique(),'datasource n',g.datasource.nunique())

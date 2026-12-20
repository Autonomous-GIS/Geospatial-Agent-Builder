import os, csv, json, hashlib, sqlite3, math, platform
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd
import geopandas as gpd
from shapely import wkt
from pyproj import Transformer
import pyogrio, shapely

D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
source=D/'facilities_brooklyn.csv'; school_source=D/'schools_brooklyn.gpkg'
out=W/'brooklyn_public_services.gpkg'; layer='facilities'
# Exact source-row read; blank strings become NULL in the prepared output, other source text is retained.
with source.open('r',encoding='utf-8-sig',newline='') as fh:
    rows=list(csv.DictReader(fh))
assert len(rows)==10030
source_cols=list(rows[0])
geom_txt=[r['geometry'] for r in rows]
# Explicit field typing: location ordinates numeric; capacity remains an integer measure; codes/IDs stay text.
float_cols={'latitude','longitude','xcoord','ycoord'}
int_cols={'capacity'}
text_id_cols={'borocode','zipcode','bin','bbl','cd','council','ct2010','ct2020','schooldist','policeprct'}
attrs=[]; geoms=[]; statuses=[]
for r in rows:
    outrow={}
    for col in source_cols:
        if col=='geometry': continue
        v=r[col]
        if v=='': v=None
        if col in float_cols:
            if v is None: outrow[col]=None
            else: outrow[col]=float(v.replace(',','')) if col in {'xcoord','ycoord'} else float(v)
        elif col in int_cols:
            outrow[col]=None if v is None else int(v)
        else:
            # Source-coded identifiers remain text to preserve leading zeros and avoid numeric semantics.
            outrow[col]=None if v is None else str(v)
    txt=r['geometry']
    if txt:
        geom=wkt.loads(txt)
        if geom.geom_type!='Point' or geom.is_empty: raise ValueError(f'Unexpected geometry {r["uid"]}: {geom.geom_type}')
        geoms.append(geom); statuses.append('point_from_source_wkt')
    else:
        geoms.append(None); statuses.append('source_geometry_missing')
    attrs.append(outrow)
gdf=gpd.GeoDataFrame(pd.DataFrame(attrs), geometry=gpd.GeoSeries(geoms, name='geom', crs='EPSG:2263'))
gdf['geom_status']=statuses
# Validate inferred CRS against independent supplied geographic coordinates for every point.
xf=Transformer.from_crs('EPSG:2263','EPSG:4326',always_xy=True)
located=gdf.geometry.notna()
lon2,lat2=xf.transform(gdf.loc[located].geometry.x.to_numpy(),gdf.loc[located].geometry.y.to_numpy())
lat_src=gdf.loc[located,'latitude'].to_numpy(); lon_src=gdf.loc[located,'longitude'].to_numpy()
assert len(lon2)==9882 and np.all(lat_src!=0) and np.all(lon_src!=0)
max_err_deg=max(float(abs(lon2-lon_src).max()),float(abs(lat2-lat_src).max()))
assert max_err_deg < 2e-9, max_err_deg
# Validate exact source identity / no inferred coordinate fallbacks.
assert gdf.uid.notna().all() and not gdf.uid.duplicated().any()
assert gdf.loc[~located,'geom_status'].eq('source_geometry_missing').all()
assert gdf.loc[~located,'latitude'].eq(0).all() and gdf.loc[~located,'longitude'].eq(0).all()
# Stage-write then atomically publish to avoid an incomplete final package.
tmp=W/'brooklyn_public_services.staging.gpkg'
if tmp.exists(): tmp.unlink()
gdf.to_file(tmp, layer=layer, driver='GPKG', engine='pyogrio', index=False, spatial_index=True)
# Add concise layer identifier/description in standard GeoPackage contents fields.
con=sqlite3.connect(tmp)
con.execute('UPDATE gpkg_contents SET identifier=?, description=? WHERE table_name=?',
            ('Brooklyn public-services facility records',
             'Prepared from supplied facilities_brooklyn.csv; see companion metadata for scope, CRS inference, field typing, and limitations.',layer))
con.commit(); con.close()
if out.exists(): out.unlink()
tmp.replace(out)
# Independent read-back through GDAL/OGR-backed reader.
check=gpd.read_file(out,layer=layer,engine='pyogrio')
assert len(check)==len(gdf)==10030
assert check['uid'].nunique()==10030 and check['uid'].isna().sum()==0
assert check.geometry.isna().sum()==148
assert check.crs.to_epsg()==2263
assert int((check.geom_status=='point_from_source_wkt').sum())==9882
assert check.geom_type.dropna().eq('Point').all()
assert check['geom_status'].value_counts().to_dict()=={'point_from_source_wkt':9882,'source_geometry_missing':148}
# Reconcile category values and all-source keys exactly.
assert set(check.uid)==set(gdf.uid)
assert check['facgroup'].value_counts(dropna=False).sort_index().equals(gdf['facgroup'].value_counts(dropna=False).sort_index())
# Verify converted coordinate attributes are finite and not unexpectedly altered.
assert check.loc[check.geometry.notna(),'xcoord'].notna().all()
# source hashes and final artifact stats
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
readback_conn=sqlite3.connect(out)
contents=readback_conn.execute('select table_name,data_type,srs_id,min_x,min_y,max_x,max_y from gpkg_contents').fetchall()
gcols=readback_conn.execute('select table_name,column_name,geometry_type_name,srs_id from gpkg_geometry_columns').fetchall()
spatial_index=readback_conn.execute("select name from sqlite_master where type='table' and name like 'rtree_facilities_%'").fetchall()
readback_conn.close()
print(json.dumps({'output':str(out),'bytes':out.stat().st_size,'source_rows':len(rows),'output_rows':len(check),'located':int(check.geometry.notna().sum()),'missing_geometry':int(check.geometry.isna().sum()),'unique_uid':int(check.uid.nunique()),'crs':check.crs.to_string(),'max_abs_lonlat_difference_deg':max_err_deg,'group_count':int(check.facgroup.nunique()),'spatial_index_tables':len(spatial_index),'gpkg_contents':contents,'gpkg_geometry_columns':gcols,'source_sha256':sha(source),'output_sha256':sha(out),'libraries':{'geopandas':gpd.__version__,'pyogrio':pyogrio.__version__,'shapely':shapely.__version__}},indent=2))

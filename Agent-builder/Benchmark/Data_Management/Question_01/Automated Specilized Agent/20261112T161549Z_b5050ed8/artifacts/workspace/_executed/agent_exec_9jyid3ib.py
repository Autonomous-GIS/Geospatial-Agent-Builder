import os, pyproj
projdir=pyproj.datadir.get_data_dir()
os.environ['PROJ_LIB']=projdir; os.environ['PROJ_DATA']=projdir
import numpy as np, csv, json, hashlib, sqlite3
from pathlib import Path
import pandas as pd, geopandas as gpd, pyogrio, shapely
from shapely import wkt
from pyproj import Transformer
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
source=D/'facilities_brooklyn.csv'; out=W/'brooklyn_public_services.gpkg'; layer='facilities'
with source.open('r',encoding='utf-8-sig',newline='') as fh: rows=list(csv.DictReader(fh))
source_cols=list(rows[0]); float_cols={'latitude','longitude','xcoord','ycoord'}; int_cols={'capacity'}
attrs=[]; geoms=[]; statuses=[]
for r in rows:
    a={}
    for col in source_cols:
        if col=='geometry': continue
        v=r[col]
        if v=='': v=None
        if col in float_cols:
            a[col]=None if v is None else (float(v.replace(',','')) if col in {'xcoord','ycoord'} else float(v))
        elif col in int_cols: a[col]=None if v is None else int(v)
        else: a[col]=None if v is None else str(v)
    txt=r['geometry']
    if txt:
        geoms.append(wkt.loads(txt)); statuses.append('point_from_source_wkt')
    else:
        geoms.append(None); statuses.append('source_geometry_missing')
    attrs.append(a)
gdf=gpd.GeoDataFrame(pd.DataFrame(attrs),geometry=gpd.GeoSeries(geoms,name='geom',crs='EPSG:2263'))
gdf['geom_status']=statuses
assert len(gdf)==10030 and gdf.uid.notna().all() and not gdf.uid.duplicated().any()
located=gdf.geometry.notna()
assert int(located.sum())==9882 and int((~located).sum())==148
assert gdf.loc[~located,'latitude'].eq(0).all() and gdf.loc[~located,'longitude'].eq(0).all()
xf=Transformer.from_crs('EPSG:2263','EPSG:4326',always_xy=True)
lon2,lat2=xf.transform(gdf.loc[located].geometry.x.to_numpy(),gdf.loc[located].geometry.y.to_numpy())
lat_src=gdf.loc[located,'latitude'].to_numpy(); lon_src=gdf.loc[located,'longitude'].to_numpy()
max_err_deg=max(float(np.abs(lon2-lon_src).max()),float(np.abs(lat2-lat_src).max()))
assert max_err_deg<2e-9, max_err_deg
# Staged write and atomic promotion.
tmp=W/'brooklyn_public_services.staging.gpkg'
if tmp.exists(): tmp.unlink()
gdf.to_file(tmp,layer=layer,driver='GPKG',engine='pyogrio',index=False,spatial_index=True)
con=sqlite3.connect(tmp)
con.execute('UPDATE gpkg_contents SET identifier=?, description=? WHERE table_name=?',('Brooklyn public-services facility records','Prepared from supplied facilities_brooklyn.csv; see companion metadata for scope, CRS inference, field typing, and limitations.',layer))
con.commit(); con.close()
if out.exists(): out.unlink()
tmp.replace(out)
check=gpd.read_file(out,layer=layer,engine='pyogrio')
assert len(check)==10030 and check.uid.nunique()==10030 and check.uid.isna().sum()==0
assert int(check.geometry.isna().sum())==148 and check.crs.to_epsg()==2263
assert int((check.geom_status=='point_from_source_wkt').sum())==9882
assert check.geom_type.dropna().eq('Point').all() and set(check.uid)==set(gdf.uid)
assert check.facgroup.value_counts(dropna=False).sort_index().equals(gdf.facgroup.value_counts(dropna=False).sort_index())
con=sqlite3.connect(out)
contents=con.execute('select table_name,data_type,srs_id,min_x,min_y,max_x,max_y from gpkg_contents').fetchall()
gcols=con.execute('select table_name,column_name,geometry_type_name,srs_id from gpkg_geometry_columns').fetchall()
spatial_index=con.execute("select name from sqlite_master where type='table' and name like 'rtree_facilities_%'").fetchall()
con.close()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
print(json.dumps({'output':str(out),'bytes':out.stat().st_size,'rows':len(check),'located':int(check.geometry.notna().sum()),'missing_geometry':int(check.geometry.isna().sum()),'unique_uid':int(check.uid.nunique()),'crs':check.crs.to_string(),'max_abs_lonlat_difference_deg':max_err_deg,'facgroup_count':int(check.facgroup.nunique()),'spatial_index_tables':len(spatial_index),'gpkg_contents':contents,'gpkg_geometry_columns':gcols,'source_sha256':sha(source),'output_sha256':sha(out),'software':{'geopandas':gpd.__version__,'pyogrio':pyogrio.__version__,'shapely':shapely.__version__}},indent=2))
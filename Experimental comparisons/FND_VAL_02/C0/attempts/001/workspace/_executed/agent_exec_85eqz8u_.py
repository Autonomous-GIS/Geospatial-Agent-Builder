import os,csv,fiona,shapely,pandas as pd
from shapely.geometry import shape
ws=os.environ['AGENT_WORKSPACE']; base=os.environ['AGENT_DATA_DIR']
path=os.path.join(ws,'road_boundary_audit.csv')
df=pd.read_csv(path,dtype={'source_fid':str,'LINEARID':str,'county_geoid':str})
assert len(df)==66653 and df.source_fid.is_unique
# Rewrite source geometry WKT with full coordinate precision from the read-only original.
geom_by_id={}
with fiona.open(os.path.join(base,'roads_wa.gpkg'),layer='roads') as src:
 for f in src:
  if f['properties']['county_geoid']=='53033':
   geom_by_id[str(f.id)]=shapely.to_wkt(shape(f['geometry']),rounding_precision=-1,trim=True)
assert set(df.source_fid)==set(geom_by_id)
df['source_geometry_wkt']=df.source_fid.map(geom_by_id)
df.to_csv(path,index=False,encoding='utf-8',float_format='%.6f')
# Validate WKT loads, lengths/categories and fields retained
check=pd.read_csv(path,dtype={'source_fid':str,'LINEARID':str,'county_geoid':str})
assert len(check)==66653 and check.source_fid.is_unique and check.source_geometry_wkt.notna().all()
assert check[['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid']].notna().all().all()
assert check.source_geometry_wkt.map(lambda x: shapely.from_wkt(x).geom_type=='LineString').all()
print('validated rows',len(check),'unique source ids',check.source_fid.nunique(),'csv bytes',os.path.getsize(path))
print('counts',check.audit_class.value_counts().to_dict(),'pct >=99',round((check.king_overlap_pct>=99).mean()*100,4))
print('files',os.listdir(ws))
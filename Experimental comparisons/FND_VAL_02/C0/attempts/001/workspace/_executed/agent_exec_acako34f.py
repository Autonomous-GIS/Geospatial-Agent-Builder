import os,csv,fiona,shapely,pandas as pd
ws=os.environ['AGENT_WORKSPACE']; base=os.environ['AGENT_DATA_DIR']; path=os.path.join(ws,'road_boundary_audit.csv')
df=pd.read_csv(path,dtype={'source_fid':str,'LINEARID':str,'county_geoid':str})
print('rows',len(df),'unique fid',df.source_fid.nunique(),'nulls',df[['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid','source_geometry_wkt']].isna().sum().to_dict())
print('class',df.audit_class.value_counts().to_dict(),'pct99',round((df.king_overlap_pct>=99).mean()*100,4),'geometry type valid',df.source_geometry_wkt.map(lambda x:shapely.from_wkt(x).geom_type=='LineString').all())
# Compare source record attributes and geometry fidelity for selected sample ids.
lookup={}
with fiona.open(os.path.join(base,'roads_wa.gpkg'),layer='roads') as src:
 for f in src:
  if f.id in set(df.source_fid.iloc[[0,1,1000,10000,30000,66652]]):
   lookup[f.id]=f
for ix in [0,1,1000,10000,30000,66652]:
 row=df.iloc[ix]; src=lookup[row.source_fid]
 assert str(src['properties']['LINEARID'])==row.LINEARID
 assert shapely.from_wkt(row.source_geometry_wkt).equals_exact(shapely.geometry.shape(src['geometry']),0)
print('sample source records and full precision WKT verified')
print('size',os.path.getsize(path),'note',os.path.getsize(os.path.join(ws,'audit_note.md')))
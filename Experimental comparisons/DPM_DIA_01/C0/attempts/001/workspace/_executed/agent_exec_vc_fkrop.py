import geopandas as gpd,pandas as pd,os
ws=os.environ['AGENT_WORKSPACE']; p=ws+'/king_roads_reviewed.gpkg'
x=gpd.read_file(p,layer='king_roads_reviewed'); a=pd.read_csv(ws+'/road_attribute_audit.csv')
print('roundtrip',len(x),x.crs,x.geom_type.value_counts().to_dict(),x.geometry.is_valid.all(),x.geometry.is_empty.sum())
print('cols',x.columns.tolist())
print('csv',len(a),'id matches',x.linearid.astype(str).equals(a.linearid.astype(str)))
print('flags',x.audit_flags.value_counts().head(10).to_dict())
print('nulls gpkg',x[['linearid','mtfcc','state_code','county_geoid']].isna().sum().to_dict(),'key unique',x.linearid.nunique())
print('mtfcc',x.mtfcc.value_counts().to_dict())
print('files',[(f,os.path.getsize(ws+'/'+f)) for f in os.listdir(ws) if f in ['king_roads_reviewed.gpkg','road_attribute_audit.csv']])
import os, geopandas as gpd, pandas as pd, shapely, numpy as np
from shapely.geometry import MultiLineString
W=os.environ['AGENT_WORKSPACE']; gp=os.path.join(W,'king_roads_reviewed.gpkg'); layer='king_roads_reviewed'
x=gpd.read_file(gp,layer=layer)
# Make the mixed line/multipart output schema explicitly MultiLineString for stable GeoPackage serialization.
x['geometry']=x.geometry.map(lambda g: MultiLineString([g]) if g.geom_type=='LineString' else g)
tmp=os.path.join(W,'_king_roads_tmp.gpkg')
x.to_file(tmp,layer=layer,driver='GPKG',index=False)
os.replace(tmp,gp)
# Update geometry-type audit entries to match the delivered, round-tripped layer.
ap=os.path.join(W,'road_attribute_audit.csv'); a=pd.read_csv(ap)
a=a[~((a.section=='geometry')&(a.metric=='type'))].copy()
for geomtype,count in x.geom_type.value_counts().items():
 a.loc[len(a)]={'section':'geometry','metric':'type','field':'geometry','value':geomtype,'count':int(count),'denominator':len(x),'percent':round(100*count/len(x),4),'assessment':'descriptive','notes':'Homogeneous MultiLineString GeoPackage storage; single-part geometries are wrapped as one-part multipart lines.'}
a.to_csv(ap,index=False)
# Roundtrip test
z=gpd.read_file(gp,layer=layer)
print('n',len(z),'types',z.geom_type.value_counts().to_dict(),'crs',z.crs,'valid',bool(z.geometry.is_valid.all()),'nullgeom',int(z.geometry.isna().sum()),'uniqueIDs',z.LINEARID.nunique(),'length diff max',float(np.max(np.abs(z.length_m-z.geometry.length))))

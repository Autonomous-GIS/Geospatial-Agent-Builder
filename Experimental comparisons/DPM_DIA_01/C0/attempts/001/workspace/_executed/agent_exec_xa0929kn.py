import geopandas as gpd, pandas as pd, os
r=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_wa.gpkg'); k=r[r.county_geoid=='53033'].copy()
c=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/counties.geojson'); king=c[c.GEOID=='53033']
print(king.geometry.geom_type.tolist(),king.total_bounds)
d=k[k.geometry.to_wkb().duplicated(keep=False)].sort_values('LINEARID')
print('dup geometry rows',len(d),'distinct LINEARID',d.LINEARID.nunique(),'identical attr sets groups?')
print(d[['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid']].head(20).to_string(index=False))
kp=k.to_crs(2926); cp=king.to_crs(2926).geometry.iloc[0]
# distances/intersection fraction sample computations
outside=[]; intersects=0; mid_out=0; lengths=[]
for geom in kp.geometry:
 l=geom.length
 if geom.intersects(cp): intersects+=1
 if not cp.covers(geom.interpolate(.5,normalized=True)): mid_out+=1
 if l and geom.intersects(cp):
  outside.append(max(0,l-geom.intersection(cp).length)/l)
print('intersects',intersects,'midpoint not covered',mid_out,'outside frac >1%',sum(x>.01 for x in outside),'max',max(outside))
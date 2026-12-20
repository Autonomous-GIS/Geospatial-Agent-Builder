import geopandas as gpd, pandas as pd, numpy as np, os, json
base=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']; out=os.path.join(ws,'king_roads_reviewed.gpkg')
r=gpd.read_file(base+'/roads_wa.gpkg',layer='roads')
k=r[r['county_geoid']=='53033'].copy().reset_index(drop=True)
c=gpd.read_file(base+'/counties.geojson')
king=c[c['GEOID']=='53033']
if len(king)!=1: raise ValueError('Expected one King County polygon')
projected=k.to_crs('EPSG:2926')
county=king.to_crs('EPSG:2926').geometry.iloc[0]
ft_to_m=1200/3937
n=len(k)
length_m=projected.geometry.length.to_numpy()*ft_to_m
outside_frac=np.zeros(n); dist_m=np.zeros(n)
for i,g in enumerate(projected.geometry):
    L=g.length
    inter=g.intersection(county).length if g.intersects(county) else 0.0
    outside_frac[i]=max(0.0,L-inter)/L if L else 1.0
    dist_m[i]=g.distance(county)*ft_to_m
wkb=k.geometry.to_wkb()
dup_geom=pd.Series(wkb).duplicated(keep=False).to_numpy()
# Grouping broad MTFCC groups preserves source class code; ancillary features are retained.
labels={'S1100':'Primary road','S1200':'Secondary road','S1400':'Local/neighborhood road or street','S1500':'Vehicular trail','S1630':'Ramp','S1640':'Service drive','S1710':'Walkway/pedestrian trail','S1720':'Stairway','S1730':'Alley','S1740':'Private road','S1750':'Internal park road','S1780':'Parking lot road','S1820':'Bike path/trail'}
# stable normalized columns while retaining source values exactly
outdf=projected.rename(columns={'LINEARID':'linearid','FULLNAME':'fullname','RTTYP':'rttyp','MTFCC':'mtfcc','state_code':'state_code','county_geoid':'county_geoid'})
outdf['mtfcc_label']=outdf['mtfcc'].map(labels).fillna('Unmapped/unknown MTFCC')
outdf['length_m']=length_m.round(3)
outdf['fullname_missing']=outdf['fullname'].isna()
outdf['rttyp_missing']=outdf['rttyp'].isna()
outdf['duplicate_geometry']=dup_geom
outdf['outside_county_frac']=outside_frac.round(6)
outdf['outside_county_gt1pct']=outside_frac>0.01
# concise flags; explicit values are also represented in separate columns
def flags(i):
    a=[]
    if pd.isna(k.loc[i,'FULLNAME']): a.append('missing_fullname')
    if pd.isna(k.loc[i,'RTTYP']): a.append('missing_rttyp')
    if dup_geom[i]: a.append('duplicate_geometry_review')
    if outside_frac[i]>.01: a.append('geometry_outside_county_gt1pct')
    if k.loc[i,'MTFCC'] not in labels: a.append('unmapped_mtfcc')
    return '|'.join(a) if a else 'none'
outdf['audit_flags']=[flags(i) for i in range(n)]
# Set field order; original code fields retained, no imputation or filtering except King county key.
cols=['linearid','fullname','rttyp','mtfcc','mtfcc_label','state_code','county_geoid','length_m','fullname_missing','rttyp_missing','duplicate_geometry','outside_county_frac','outside_county_gt1pct','audit_flags','geometry']
outdf=outdf[cols]
if os.path.exists(out): os.remove(out)
outdf.to_file(out,layer='king_roads_reviewed',driver='GPKG',index=False)
# Row-level, traceable audit table
au=pd.DataFrame({
 'linearid':k.LINEARID.astype(str), 'state_code':k.state_code, 'county_geoid':k.county_geoid,
 'fullname':k.FULLNAME, 'rttyp':k.RTTYP, 'mtfcc':k.MTFCC,
 'mtfcc_label':[labels.get(x,'Unmapped/unknown MTFCC') for x in k.MTFCC],
 'length_m':length_m.round(3), 'fullname_missing':k.FULLNAME.isna(),
 'rttyp_missing':k.RTTYP.isna(), 'duplicate_geometry':dup_geom,
 'outside_county_frac':outside_frac.round(6), 'outside_county_gt1pct':outside_frac>.01,
 'distance_to_county_boundary_m':dist_m.round(3), 'audit_flags':outdf.audit_flags.to_numpy()
})
au.to_csv(os.path.join(ws,'road_attribute_audit.csv'),index=False)
print('saved',os.path.getsize(out),'gpkg bytes',os.path.getsize(os.path.join(ws,'road_attribute_audit.csv')),'csv bytes')
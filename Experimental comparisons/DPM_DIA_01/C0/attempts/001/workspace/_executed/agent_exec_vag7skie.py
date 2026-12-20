import geopandas as gpd, pandas as pd, numpy as np, os, json, collections
base=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
r=gpd.read_file(base+'/roads_wa.gpkg'); k=r[r['county_geoid']=='53033'].copy().reset_index(drop=True)
c=gpd.read_file(base+'/counties.geojson'); county=c[c['GEOID']=='53033'].to_crs('EPSG:2926').geometry.iloc[0]
kp=k.to_crs('EPSG:2926')
# length meter; EPSG:2926 units = US survey feet
FT_TO_M=1200/3937
length_m=kp.geometry.length.to_numpy()*FT_TO_M
outside_frac=np.empty(len(k)); dist_m=np.empty(len(k))
for i,g in enumerate(kp.geometry):
    ln=g.length
    inter=g.intersection(county).length if g.intersects(county) else 0.0
    outside_frac[i]=max(0.,ln-inter)/ln if ln else 1.
    dist_m[i]=g.distance(county)*FT_TO_M
wkb=k.geometry.to_wkb()
wg=pd.Series(wkb).duplicated(keep=False).to_numpy()
print('n',len(k),'total km',length_m.sum()/1000,'median m',np.median(length_m),'mean',length_m.mean())
print('null fullname',k.FULLNAME.isna().sum(), 'rate', k.FULLNAME.isna().mean(),'RTTYP',k.RTTYP.isna().sum())
print('duplicated geometry records',wg.sum(),'unique groups',pd.Series(wkb).value_counts().gt(1).sum(),'records extra',pd.Series(wkb).duplicated().sum())
print('outside fractions:',{str(t):int((outside_frac>t).sum()) for t in [0,.01,.05,.5,.99]},'disjoint',int((dist_m>0).sum()),'dist>100m',int((dist_m>100).sum()),'maxdist',dist_m.max())
print('MTFCC',k.MTFCC.value_counts().to_dict())
print('RTTYP',k.RTTYP.value_counts(dropna=False).to_dict())
print('pair null',((k.FULLNAME.isna()) & (k.RTTYP.isna())).sum())

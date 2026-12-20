import geopandas as gpd, pandas as pd, shapely, os, numpy as np
from collections import defaultdict,Counter
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); r=gpd.read_file(D/'roads_wa.gpkg',layer='roads'); k=r[r.county_geoid=='53033'].copy().reset_index(drop=True)
ct=gpd.read_file(D/'counties.geojson'); poly=ct.loc[ct.GEOID.astype(str)=='53033'].geometry.iloc[0]
# duplicate geometry groups in lonlat normalized
norm=[shapely.normalize(x).wkb for x in k.geometry.array]; gr=defaultdict(list)
for i,x in enumerate(norm): gr[x].append(i)
groups=[ix for ix in gr.values() if len(ix)>1]
print('dup groups',len(groups),'excess',sum(len(x)-1 for x in groups),'group sizes',Counter(map(len,groups)))
cols=['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid']
print('same non-ID attributes groups',sum(len({tuple(k.loc[i,c] if pd.notna(k.loc[i,c]) else None for c in cols[1:]) for i in ix})==1 for ix in groups))
print('same full attrs groups',sum(len({tuple(k.loc[i,c] if pd.notna(k.loc[i,c]) else None for c in cols) for i in ix})==1 for ix in groups))
# repeat ids statewide
cnt=r.groupby('LINEARID').size(); repe=r[r.LINEARID.isin(cnt[cnt>1].index)]
print('statewide repeated IDs groups rows',int((cnt>1).sum()),len(repe),'king rows sharing ID outside county',int(k.LINEARID.isin(r.loc[r.county_geoid!='53033','LINEARID']).sum()))
# projection, endpoint-boundary and length unique geom
kp=k.to_crs(2926); pp=gpd.GeoSeries([poly],crs=4326).to_crs(2926).iloc[0]; b=pp.boundary; gs=kp.geometry.array
ends1=[shapely.Point(list(g.coords)[0]) for g in gs]; ends2=[shapely.Point(list(g.coords)[-1]) for g in gs]
d1=shapely.distance(np.array(ends1,dtype=object),b); d2=shapely.distance(np.array(ends2,dtype=object),b)
print('endpoint within boundary 1ft / 10ft',sum(d1<=1)+sum(d2<=1),sum(d1<=10)+sum(d2<=10),'individual features with any <1',sum((d1<=1)|(d2<=1)))
length=shapely.length(gs); within=shapely.length(shapely.intersection(gs,pp)); out=shapely.length(shapely.difference(gs,pp));
excess=0
for ix in groups: excess += (len(ix)-1)*length[ix[0]]
# equivalent unique sum metrics
print('raw totals mi',length.sum()/5280,'inside mi',within.sum()/5280,'outside mi',out.sum()/5280,'duplicate excess mi',excess/5280,'normalized unique geom mi', (length.sum()-excess)/5280)
print('fragment lengths quantiles ft',np.quantile(length,[0,.25,.5,.75,.9,.95,.99,1]).tolist())
print('outside length rows >1 etc',sum(out>1),sum(out>528),sum(out>5280))

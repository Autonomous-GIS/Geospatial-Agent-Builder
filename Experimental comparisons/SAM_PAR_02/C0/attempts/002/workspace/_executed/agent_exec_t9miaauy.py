import os, numpy as np, pandas as pd, geopandas as gpd
from shapely.geometry import box, Point
from sklearn.neighbors import KernelDensity
from scipy.stats import spearmanr
from scipy.spatial.distance import cdist
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
os.makedirs(ws,exist_ok=True)
county=gpd.read_file(os.path.join(root,'counties.geojson'))
harris=county[county.GEOID.astype(str).str.zfill(5)=='48201'].to_crs(26915).copy()
H=harris.geometry.iloc[0]
aoi=H.buffer(50000)
raw=pd.read_csv(os.path.join(root,'hospitals.csv'))
pts=gpd.GeoDataFrame(raw,geometry=gpd.points_from_xy(raw.longitude,raw.latitude),crs='EPSG:4326').to_crs(26915)
# Select every recorded location up to 120 km beyond the AOI to capture practically all influence at h=30 km (4 bandwidths).
near_mask=pts.geometry.distance(aoi)<=120000
kpts=pts.loc[near_mask].copy()
mappts=pts.loc[pts.geometry.intersects(aoi)].copy()
# Create a 2-km square grid, retaining cells with centers inside the 50-km Harris buffer.
res=2000
xmin,ymin,xmax,ymax=aoi.bounds
xs=np.arange(np.floor(xmin/res)*res, np.ceil(xmax/res)*res, res)
ys=np.arange(np.floor(ymin/res)*res, np.ceil(ymax/res)*res, res)
polys=[]; centers=[]
for x in xs:
 for y in ys:
  c=Point(x+res/2,y+res/2)
  if aoi.covers(c):
   polys.append(box(x,y,x+res,y+res)); centers.append((x+res/2,y+res/2))
centers=np.asarray(centers)
print('aoi km2',aoi.area/1e6,'grid n',len(polys),'points within aoi',len(mappts),'KDE input',len(kpts),'county',int(pts.geometry.intersects(H).sum()))
# Gaussian KDE, normalized as recorded locations per square km.
values={}
for bw in (10000,30000):
 model=KernelDensity(kernel='gaussian',bandwidth=bw,metric='euclidean').fit(np.asarray([[p.x,p.y] for p in kpts.geometry]))
 values[bw]=np.exp(model.score_samples(centers))*1e6
print('quantiles',[(b,np.quantile(v,[0,.5,.9,.95,1]).round(4).tolist()) for b,v in values.items()])
# Comparison statistics on identical grid cells
v10,v30=values[10000],values[30000]
rank=spearmanr(v10,v30).statistic
n_top=max(1,int(np.ceil(.1*len(centers))))
i10=set(np.argpartition(v10,-n_top)[-n_top:].tolist()); i30=set(np.argpartition(v30,-n_top)[-n_top:].tolist())
inter=len(i10&i30); union=len(i10|i30)
peakdist=float(np.linalg.norm(centers[np.argmax(v10)]-centers[np.argmax(v30)])/1000)
print('rho',rank,'top',n_top,inter,union,inter/union,'peak km',peakdist)

# independent haversine and centroid diagnostics
import os, pandas as pd, numpy as np, fiona
from pyproj import Geod,Transformer
from scipy.spatial.distance import cdist
p=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(p+'/hospitals.csv'); O=h[(h.state=='AZ')&(h.status=='OPEN')].reset_index(drop=True)
with fiona.open(p+'/tracts_az.gpkg') as src: fs=list(src); tr=pd.DataFrame([dict(x['properties']) for x in fs]); geoms=[x['geometry'] for x in fs]
lat=tr.INTPTLAT.astype(float).to_numpy();lon=tr.INTPTLON.astype(float).to_numpy(); hl=O.latitude.to_numpy();ho=O.longitude.to_numpy()
# haversine R mean earth
r=6371.0088; p1=np.radians(lat[:,None]); p2=np.radians(hl[None,:]); dp=p2-p1; dl=np.radians(ho[None,:]-lon[:,None]); a=np.sin(dp/2)**2+np.cos(p1)*np.cos(p2)*np.sin(dl/2)**2; H=2*r*np.arcsin(np.sqrt(a)); iH=H.argmin(axis=1)
G=np.empty_like(H); geo=Geod(ellps='WGS84')
for i in range(len(lat)):
 _,_,d=geo.inv(np.full(len(O),lon[i]),np.full(len(O),lat[i]),ho,hl); G[i]=d/1000
ig=G.argmin(1); print('haversine disagreement',sum(iH!=ig),'max distance delta km',np.max(abs(H-G)),'mean',np.mean(abs(H-G)))
# centroid of polygons in 5070 then back to ll (centroid planar projection)
from shapely.geometry import shape
trf=Transformer.from_crs(4326,5070,always_xy=True); inv=Transformer.from_crs(5070,4326,always_xy=True)
cent=[]
for geom in geoms:
 g=shape(geom); x,y=trf.transform(*g.exterior.xy) if False else (None,None)
 # shapely transform
 from shapely.ops import transform
 gp=transform(trf.transform,g); c=gp.centroid; cent.append(inv.transform(c.x,c.y))
clon=np.array([x[0] for x in cent]); clat=np.array([x[1] for x in cent]); Dc=np.empty_like(G)
for i in range(len(lat)):
 _,_,d=geo.inv(np.full(len(O),clon[i]),np.full(len(O),clat[i]),ho,hl); Dc[i]=d/1000
ic=Dc.argmin(1); neq=ig!=ic
print('centroid vs census int point assignments',neq.sum(),'dist change median,max',np.median(abs(Dc.min(1)-G.min(1))),np.max(abs(Dc.min(1)-G.min(1))))
print('mismatch examples')
for i in np.where(neq)[0][:8]: print(tr.GEOID[i], 'int point',O.iloc[ig[i]].hospital_id,round(G[i,ig[i]],3),'centroid',O.iloc[ic[i]].hospital_id,round(Dc[i,ic[i]],3),'delta coord km',geo.inv(lon[i],lat[i],clon[i],clat[i])[2]/1000)

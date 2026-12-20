import geopandas as gpd,pandas as pd,os,numpy as np
from shapely.geometry import Point
from sklearn.neighbors import KernelDensity
root=os.environ['AGENT_DATA_DIR']; county=gpd.read_file(os.path.join(root,'counties.geojson')); H=county[county.GEOID=='48201'].to_crs(26915).geometry.iloc[0]; a=H.buffer(50000)
df=pd.read_csv(os.path.join(root,'hospitals.csv')); pts=gpd.GeoDataFrame(df,geometry=gpd.points_from_xy(df.longitude,df.latitude),crs=4326).to_crs(26915)
mask=pts.geometry.distance(a)<=120000
arr=np.array([[p.x,p.y] for p in pts.loc[mask].geometry]); print(arr.shape,arr.min(0),arr.max(0),arr[:3]); print('bbox',a.bounds)
# nearest distances to grid peak center approximated county centroid
cen=np.array([[a.centroid.x,a.centroid.y]])
for b in [10000,30000]:
 m=KernelDensity(kernel='gaussian',bandwidth=b).fit(arr); print(b, m.score_samples(cen),np.exp(m.score_samples(cen))*1e6)
print('distance med',np.median(np.linalg.norm(arr-cen,axis=1)))
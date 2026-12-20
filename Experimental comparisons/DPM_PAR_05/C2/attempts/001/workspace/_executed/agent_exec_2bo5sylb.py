import pandas as pd, geopandas as gpd, pathlib, os, numpy as np
from shapely.geometry import Point
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(root/'hospitals.csv',dtype={'hospital_id':'string','county_fips':'string'})
t=d[(d.state=='WA')&(d.county_fips=='53033')&(d.status=='OPEN')].copy()
t['geometry']=gpd.points_from_xy(t.longitude,t.latitude); g=gpd.GeoDataFrame(t,geometry='geometry',crs='EPSG:4326')
king=gpd.read_file(root/'counties.geojson').query("GEOID == '53033'").to_crs(4326)
print('within',g.geometry.within(king.geometry.iloc[0]).sum(),'boundary',g.geometry.touches(king.geometry.iloc[0]).sum())
print('dupe ids',g.hospital_id.duplicated(keep=False).sum(),'unique',g.hospital_id.nunique(),'exact dup rows',g.duplicated(['latitude','longitude'],keep=False).sum())
print(g.groupby(['latitude','longitude']).agg(n=('hospital_id','size'),names=('name',lambda x:' | '.join(x)),beds=('beds',lambda x: ','.join('NA' if pd.isna(v) else str(int(v)) for v in x))).query('n>1').to_string())
print('records',len(g),'known beds',g.beds.notna().sum(),'unknown',g.beds.isna().sum(),'sum',g.beds.sum(),'mean',g.beds.mean())
# distances nearest in local projected
m=g.to_crs(26910); arr=np.array([(geom.x,geom.y) for geom in m.geometry]);
from scipy.spatial.distance import cdist
D=cdist(arr,arr); np.fill_diagonal(D,np.inf)
for i,j in zip(*np.where(np.triu(D<500,1))):
 print(f'{D[i,j]:.1f}m {g.iloc[i].hospital_id} {g.iloc[i].name} ({g.iloc[i].beds}) <> {g.iloc[j].hospital_id} {g.iloc[j].name} ({g.iloc[j].beds})')
print('nearest max etc',np.min(D,axis=1).min(),np.percentile(np.min(D,axis=1),[0,10,25,50]))
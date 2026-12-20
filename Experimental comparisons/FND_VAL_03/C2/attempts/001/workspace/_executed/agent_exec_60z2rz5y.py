import os,json,pandas as pd,numpy as np
from pathlib import Path
from shapely.geometry import shape,Point
from shapely.ops import transform
from pyproj import Transformer
b=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
h=pd.read_csv(b/'hospitals.csv'); p=pd.read_csv(b/'county_population.csv'); gj=json.loads((b/'counties.geojson').read_text()); tr=Transformer.from_crs(4326,32612,always_xy=True).transform
features={f['properties']['GEOID']:f for f in gj['features']}; az=p[p.state_name.eq('Arizona')]
geoms=[transform(tr,shape(features[f'{int(r.GEOID):05d}']['geometry'])) for _,r in az.iterrows()]
openh=h[h.status.eq('OPEN')].copy(); pts=[Point(*tr(r.longitude,r.latitude)) for r in openh.itertuples()]
D=np.array([[g.distance(pt) for g in geoms] for pt in pts]); statepop=int(az.population_2024.sum())
c=pd.read_csv(w/'county_service_accounts.csv')
# preserve GEOID formatting
c['county_fips']=c.county_fips.map(lambda x:f'{int(x):05d}')
c.to_csv(w/'county_service_accounts.csv',index=False,float_format='%.6f')
for km in [20,10]:
 i,j=np.where(D<=km*1000+1e-7); uniq=np.unique(i); sub=openh.iloc[uniq]
 cb=np.nansum(openh.iloc[i].beds)
 ub=sub.beds.sum(skipna=True)
 print(km,'acct facilities',len(i),'unique',len(uniq),'dup',len(i)-len(uniq),'account beds',cb,'unique beds',ub,
       'rate(sum accounts)',cb/statepop*1000,'rate unique',ub/statepop*1000,
       'sum county rates',c[f'beds_per_1000_{km}km'].sum(),
       'unique miss',sub.beds.isna().sum(),'unique outside',sum(sub.state!='AZ'))
 print('county no facility',c.loc[c[f'open_facilities_{km}km']==0,'county_name'].tolist())
print('delta beds=',int(c.recorded_beds_20km.sum()-c.recorded_beds_10km.sum()), '20/10 pct',(c.recorded_beds_20km.sum()/c.recorded_beds_10km.sum()-1)*100)
print('county sensitivity rank')
print(c.nlargest(5,'beds_change_20km_vs_10km')[['county_name','beds_per_1000_10km','beds_per_1000_20km','beds_change_20km_vs_10km']].to_string(index=False))
print('base rate')
print(c.nlargest(5,'beds_per_1000_20km')[['county_name','beds_per_1000_20km']].to_string(index=False))
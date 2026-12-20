import os,pathlib,pandas as pd,numpy as np
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=pd.read_csv(ws/'tract_distance_sensitivity.csv')
methods=['centroid','interior','census_internal','mic_pole']
print('rows',len(r),'unique GEOID',r.GEOID.nunique(),'missing',r.isna().sum().sum())
print('distances')
for m in methods:
 d=r[f'{m}_distance_km']; print(m,'mean',round(d.mean(),3),'median',round(d.median(),3),'p90',round(d.quantile(.9),3),'max',round(d.max(),3),'nearest outside AZ',int((r[f'{m}_hospital_state']!='AZ').sum()))
 if m!='centroid':
  delta=r[f'{m}_delta_km_vs_centroid']; ad=delta.abs()
  print(' vs centroid signed mean/median',round(delta.mean(),3),round(delta.median(),3),'abs median/p90/max',round(ad.median(),3),round(ad.quantile(.9),3),round(ad.max(),3),'increase/decrease/equal',int((delta>1e-6).sum()),int((delta< -1e-6).sum()),int((ad<=1e-6).sum()),'switch',int(r[f'{m}_nearest_hospital_changed_vs_centroid'].sum()),'switch pct',round(100*r[f'{m}_nearest_hospital_changed_vs_centroid'].mean(),1),'absdelta >=1km',int((ad>=1).sum()),'>5km',int((ad>=5).sum()))
print('range envelope km median/p90/max',r.max_minus_min_distance_km.median(),r.max_minus_min_distance_km.quantile(.9),r.max_minus_min_distance_km.max(),'tracts >1',int((r.max_minus_min_distance_km>1).sum()),'>5',int((r.max_minus_min_distance_km>5).sum()))
print('centroid outside')
# recreate metadata via input to map
import geopandas as gpd
src=pathlib.Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(src/'tracts_az.gpkg'); t=t[(t.STATEFP=='04')&(t.COUNTYFP=='013')]
tp=t.to_crs(26912); covered=[geom.covers(geom.centroid) for geom in tp.geometry]
print(t.loc[[not x for x in covered],['GEOID','NAMELSAD','ALAND','AWATER']].to_string(index=False))
print('nearest hospital state dist',r.groupby('centroid_hospital_state').size().to_dict())
print('facilities nearest overall',r.centroid_hospital_id.nunique())

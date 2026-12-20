import os, geopandas as gpd, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
t=gpd.read_file(D+'/tracts_az.gpkg'); t=t[(t.STATEFP=='04')&(t.COUNTYFP=='013')].copy()
r=gpd.read_file(D+'/roads_az.gpkg')
base=pd.read_csv(W+'/results.csv',dtype={'GEOID':str})
# Compare measurement CRS alternatives, preserving identical source features and clipped intersections.
for crs in ['EPSG:26912','EPSG:5070']:
 tt=t.to_crs(crs).reset_index(drop=True); rr=r.to_crs(crs); si=rr.sindex; den=[]
 for _,tr in tt.iterrows():
  ix=si.query(tr.geometry,predicate='intersects'); L=0
  for i in ix:
   inter=rr.geometry.iloc[i].intersection(tr.geometry)
   if inter.length>0: L+=inter.length
  den.append(L*1000/tr.geometry.area)
 comp=pd.DataFrame({'GEOID':tt.GEOID,'d':den})
 print(crs,'top5',comp.nlargest(5,'d')[['GEOID','d']].to_dict('records'),'median',comp.d.median(),'max',comp.d.max())
 if crs.endswith('26912'): basecomp=comp
 else:
  join=basecomp.merge(comp,on='GEOID',suffixes=('_utm','_aea')).merge(base[['GEOID','clipped_density_km_per_km2']],on='GEOID')
  print('AEA vs UTM density max abs pct',(((join.d_aea/join.d_utm)-1).abs().max()*100),'median abs pct',(((join.d_aea/join.d_utm)-1).abs().median()*100),'top tract change %',join.loc[join.GEOID=='04013420213',['d_utm','d_aea']].assign(pct=lambda x:(x.d_aea/x.d_utm-1)*100).to_dict('records'))
import geopandas as gpd,pandas as pd,numpy as np,pathlib,os
from shapely.geometry import GeometryCollection
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); tr=gpd.read_file(root/'tracts_az.gpkg',layer='tracts',where="STATEFP='04' AND COUNTYFP='005'"); r=gpd.read_file(root/'roads_az.gpkg',layer='roads',where="county_geoid='04005'"); r=r[r.MTFCC.str.startswith('S1') & r.MTFCC.ne('S1820')].copy().to_crs(26912)
r['geomkey']=r.geometry.normalize().to_wkb(hex=True)
# Exact duplicate geometries have consistent MTFCC, but different names/LINEARIDs. Count one centerline per exact geometry.
groups=r.groupby('geomkey')
print('MTFCC consistency',groups.MTFCC.nunique().max(),'groups',r.geomkey.nunique(),'removed records',len(r)-r.geomkey.nunique())
all_length=r.length.sum()/1000; unique=r.drop_duplicates('geomkey').copy(); unique_length=unique.length.sum()/1000
print('input with exact copies km',all_length,'unique line geometry km',unique_length,'removed excess km',all_length-unique_length)
trp=tr[['GEOID','ALAND','NAME','geometry']].to_crs(26912); rp=unique[['LINEARID','MTFCC','geometry']].copy()
clip=gpd.overlay(rp,trp[['GEOID','geometry']],how='intersection',keep_geom_type=True).sort_values(['LINEARID','GEOID']).reset_index(drop=True); clip['len_km']=clip.length/1000
lens={}; cnts={}
for lid,g in clip.groupby('LINEARID',sort=False):
 prior=None
 for row in g.itertuples(index=False):
  geom=row.geometry; u=geom if prior is None else geom.difference(prior)
  if u.length>1e-7:
   lens[row.GEOID]=lens.get(row.GEOID,0)+u.length/1000; cnts[row.GEOID]=cnts.get(row.GEOID,0)+1
  prior=geom if prior is None else prior.union(geom)
out=tr.merge(pd.DataFrame({'GEOID':list(lens),'road_length_km':[lens[k] for k in lens],'assigned_source_feature_count':[cnts[k] for k in lens]}),on='GEOID',how='left',validate='one_to_one')
out[['road_length_km','assigned_source_feature_count']]=out[['road_length_km','assigned_source_feature_count']].fillna(0); out['land_area_km2']=out.ALAND/1e6; out['road_length_km_per_land_km2']=out.road_length_km/out.land_area_km2
out['density_quintile']=pd.qcut(out.road_length_km_per_land_km2,q=5,labels=False)+1; out['total_length_quintile']=pd.qcut(out.road_length_km,q=5,labels=False)+1
print('overlay raw',clip.len_km.sum(),'unique-source total',unique_length,'allocation total',out.road_length_km.sum(),'boundarydup',clip.len_km.sum()-out.road_length_km.sum())
print('density',out.road_length_km_per_land_km2.describe().to_dict(),'total',out.road_length_km.describe().to_dict())
print('corr',out.road_length_km_per_land_km2.corr(out.road_length_km,method='spearman'))
print('xtab',pd.crosstab(out.density_quintile,out.total_length_quintile).to_dict())
for field,q in [('road_length_km_per_land_km2','density_quintile'),('road_length_km','total_length_quintile')]:
 print(q,[(i,float(out.loc[out[q]==i,field].min()),float(out.loc[out[q]==i,field].max()),int((out[q]==i).sum())) for i in range(1,6)])
print('sum counts',out.assigned_source_feature_count.sum())
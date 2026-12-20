import os, numpy as np, pandas as pd, geopandas as gpd, pyogrio, matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib import patheffects
from pathlib import Path
from scipy.stats import spearmanr
W=Path(os.environ['AGENT_WORKSPACE']); R=Path(os.environ['AGENT_DATA_DIR'])
t=pyogrio.read_dataframe(R/'tracts_az.gpkg',where="COUNTYFP = '005'")
r=pyogrio.read_dataframe(R/'roads_az.gpkg',where="county_geoid = '04005'",columns=['LINEARID','FULLNAME','RTTYP','MTFCC','county_geoid'])
t=t.to_crs(26912); r=r.to_crs(26912)
pairs=gpd.sjoin(r[['geometry']],t[['GEOID','geometry']],how='inner',predicate='intersects')
lengths=[]
for _, row in pairs.iterrows():
    ln=row.geometry.intersection(t.geometry.loc[row['index_right']]).length
    lengths.append((row['index_right'],ln))
agg=pd.DataFrame(lengths,columns=['tract_idx','m']).groupby('tract_idx').m.sum()
feature_n=pairs.groupby('index_right').size()
t['road_length_km']=agg.reindex(t.index).fillna(0)/1000
t['land_area_km2']=t['ALAND']/1e6
t['road_km_per_land_km2']=t.road_length_km/t.land_area_km2
t['road_km_per_100_land_km2']=100*t.road_km_per_land_km2
t['intersecting_source_feature_count']=feature_n.reindex(t.index).fillna(0).astype(int)
t['rank_density_desc']=t.road_km_per_100_land_km2.rank(ascending=False,method='min').astype(int)
t['rank_total_length_desc']=t.road_length_km.rank(ascending=False,method='min').astype(int)
t['density_quintile']=pd.qcut(t.road_km_per_100_land_km2,5,labels=False,duplicates='drop').astype(int)+1
t['total_length_quintile']=pd.qcut(t.road_length_km,5,labels=False,duplicates='drop').astype(int)+1
# Ensure low-to-high class labels
out=t[['GEOID','NAME','NAMELSAD','land_area_km2','intersecting_source_feature_count','road_length_km','road_km_per_land_km2','road_km_per_100_land_km2','rank_density_desc','rank_total_length_desc','density_quintile','total_length_quintile']].copy()
out=out.rename(columns={'GEOID':'tract_geoid','NAME':'tract_name','NAMELSAD':'tract_label'})
out=out.sort_values('tract_geoid')
out.to_csv(W/'tract_road_values.csv',index=False,float_format='%.6f')
rho,p=spearmanr(t.road_km_per_100_land_km2,t.road_length_km)
print('rank correlation',rho,'p',p,'density median',t.road_km_per_100_land_km2.median(),'total median',t.road_length_km.median())
print('density top3')
print(t.nlargest(3,'road_km_per_100_land_km2')[['GEOID','NAME','road_km_per_100_land_km2','road_length_km','rank_total_length_desc']].to_string(index=False))
print('total top3')
print(t.nlargest(3,'road_length_km')[['GEOID','NAME','road_km_per_100_land_km2','road_length_km','rank_density_desc']].to_string(index=False))
print('quintile matches', (t.density_quintile==t.total_length_quintile).sum(), 'top 5 density median total rank',t.nsmallest(5,'rank_density_desc').rank_total_length_desc.median())

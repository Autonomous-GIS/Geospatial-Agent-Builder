import geopandas as gpd,os
from scipy.stats import spearmanr
b=os.environ['AGENT_DATA_DIR']; p=gpd.read_file(os.path.join(b,'nta_population_brooklyn.gpkg')); k=gpd.read_file(os.path.join(b,'park_property_area_nta.gpkg')); x=p.merge(k[['nta2020','park_property_fraction']],on='nta2020')
print('spearman share park',spearmanr(x.age65_share_pct,x.park_property_fraction,nan_policy='omit'))
print('count park',spearmanr(x.age65_count_estimate,x.park_property_fraction,nan_policy='omit'))
for _,r in x.sort_values('age65_count_estimate',ascending=False).head(10).iterrows(): print(r.ntaname, int(r.age65_count_estimate),round(r.age65_share_pct,1),round(r.park_property_fraction*100,2))
print('park coverage bins', (x.park_property_fraction.eq(0).sum(),(x.park_property_fraction<.01).sum(),(x.park_property_fraction>=.2).sum()))
print('missing pop',x.age65_share_pct.isna().sum(),x.age65_count_estimate.isna().sum())
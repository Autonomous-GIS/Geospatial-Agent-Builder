import geopandas as gpd, pandas as pd, numpy as np, pathlib, os, time, shapely
from shapely.ops import unary_union
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
tr=gpd.read_file(root/'tracts_az.gpkg',layer='tracts',where="STATEFP='04' AND COUNTYFP='005'")
r=gpd.read_file(root/'roads_az.gpkg',layer='roads',where="county_geoid='04005'")
r=r[r.MTFCC.str.startswith('S1') & r.MTFCC.ne('S1820')].copy()
trp=tr[['GEOID','ALAND','NAME','geometry']].to_crs(26912)
rp=r[['LINEARID','MTFCC','geometry']].to_crs(26912)
clip=gpd.overlay(rp,trp[['GEOID','geometry']],how='intersection',keep_geom_type=True)
clip['raw_km']=clip.length/1000
# Deduplicate boundary-coincident portions within each original feature, allocating shared lines to lexically first GEOID.
clip=clip.sort_values(['LINEARID','GEOID']).reset_index(drop=True)
alloc=[]; lengths={}; assigned_count={}
for lid, group in clip.groupby('LINEARID',sort=False):
    prior=None
    for row in group.itertuples(index=False):
        geom=row.geometry
        unique=geom if prior is None else geom.difference(prior)
        l=unique.length
        if l>1e-7:
            lengths[row.GEOID]=lengths.get(row.GEOID,0)+l/1000
            assigned_count[row.GEOID]=assigned_count.get(row.GEOID,0)+1
        prior=geom if prior is None else prior.union(geom)
out=tr.merge(pd.DataFrame({'GEOID':list(lengths),'road_km':[lengths[k] for k in lengths],'assigned_source_features':[assigned_count[k] for k in lengths]}),on='GEOID',how='left',validate='one_to_one')
out[['road_km','assigned_source_features']]=out[['road_km','assigned_source_features']].fillna(0)
out['land_km2']=out.ALAND/1e6
out['road_km_per_land_km2']=out.road_km/out.land_km2
print('rows',len(clip),'raw sum',clip.raw_km.sum(),'allocated',out.road_km.sum(),'input',rp.length.sum()/1000,'net boundary duplication',clip.raw_km.sum()-out.road_km.sum(),'unmatched/outside loss',rp.length.sum()/1000-out.road_km.sum())
print('max coverage deficit? county length ratio',out.road_km.sum()/(rp.length.sum()/1000))
print('cross tract shared length removed km',clip.raw_km.sum()-out.road_km.sum())
# quantile classification + rank
for field,label in [('road_km_per_land_km2','density'),('road_km','total')]:
 codes,bins=pd.qcut(out[field],q=5,labels=False,retbins=True,duplicates='drop')
 out[label+'_q']=codes.astype(int)+1
 print(label,'breaks',bins,'counts',out[label+'_q'].value_counts().sort_index().to_dict())
print(out[['GEOID','NAME','land_km2','road_km','road_km_per_land_km2','density_q','total_q']].sort_values('road_km_per_land_km2',ascending=False).head(18).to_string(index=False))
print('quantile ranks cross',pd.crosstab(out.density_q,out.total_q).to_string())
print('spearman',out.road_km_per_land_km2.corr(out.road_km,method='spearman'),'pearson log',np.corrcoef(np.log1p(out.road_km_per_land_km2),np.log1p(out.road_km))[0,1])
import geopandas as gpd, pandas as pd, numpy as np, os, shapely, scipy.stats as stats
base=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
tracts=gpd.read_file(os.path.join(base,'tracts_pa.gpkg'),layer='tracts')
tracts=tracts[(tracts.STATEFP=='42')&(tracts.COUNTYFP=='027')].copy()
roads=gpd.read_file(os.path.join(base,'roads_pa.gpkg'),layer='roads',where="county_geoid = '42027'")
print('loaded',len(tracts),len(roads),tracts.crs,roads.crs,'shapely',shapely.__version__)
acs=pd.read_csv(os.path.join(base,'acs_pa.csv'),dtype={'GEOID':str})
acs=acs[acs.GEOID.str.startswith('42027')].copy()
tracts=tracts.to_crs('EPSG:26918'); roads=roads.to_crs('EPSG:26918')
# use sindex candidate lookup, exact clip and sum; spatial index query polygon
sidx=roads.sindex
results=[]
for _, tr in tracts.iterrows():
    ids=list(sidx.query(tr.geometry, predicate='intersects'))
    inter=roads.geometry.iloc[ids].intersection(tr.geometry)
    length=float(inter.length.sum())
    results.append({'GEOID':tr.GEOID,'land_area_sqkm':tr.ALAND/1e6,'road_length_km':length/1000})
out=pd.DataFrame(results).merge(acs[['GEOID','NAME','total_population_est']],on='GEOID',how='left',validate='one_to_one')
out['population_density_per_sqkm']=out.total_population_est/out.land_area_sqkm
out['road_density_km_per_sqkm']=out.road_length_km/out.land_area_sqkm
print('missing',out.isna().sum().to_dict())
print(out.shape, out[['road_length_km','road_density_km_per_sqkm','population_density_per_sqkm']].describe().to_string())
rho,p=stats.spearmanr(out.road_density_km_per_sqkm,out.population_density_per_sqkm)
r,ppear=stats.pearsonr(out.road_density_km_per_sqkm,out.population_density_per_sqkm)
print('spearman',rho,p,'pearson',r,ppear)
print(out.sort_values('population_density_per_sqkm',ascending=False)[['GEOID','NAME','population_density_per_sqkm','road_density_km_per_sqkm','road_length_km','land_area_sqkm']].head(8).to_string(index=False))
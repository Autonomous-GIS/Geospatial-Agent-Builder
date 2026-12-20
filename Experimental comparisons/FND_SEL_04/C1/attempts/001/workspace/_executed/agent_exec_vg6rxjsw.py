import os, geopandas as gpd, pandas as pd, numpy as np, rasterio, rasterio.features, rasterio.windows
from shapely.geometry import mapping
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE']); w.mkdir(parents=True,exist_ok=True)
# Arizona county boundaries
co0=gpd.read_file(b/'counties.geojson'); co=co0.loc[co0.STATEFP.astype(str)=='04'].copy(); co['GEOID']=co.GEOID.astype(str).str.zfill(5); co=co.to_crs('EPSG:5070').sort_values('GEOID').reset_index(drop=True)
# Census road lines: remove exact repeated records within county; clip to county polygon and measure in metres.
roads=gpd.read_file(b/'roads_az.gpkg'); input_n=len(roads)
roads['geom_key']=roads.geometry.to_wkb(); roads=roads.drop_duplicates(['county_geoid','geom_key']).drop(columns='geom_key').to_crs('EPSG:5070')
dedup_n=input_n-len(roads)
vehicle_classes={'S1100','S1200','S1400','S1500','S1630','S1640','S1730','S1740','S1750','S1780'}
road_len=[]; clipped_total=0
for _,county in co.iterrows():
    q=roads.loc[roads.county_geoid==county.GEOID].copy()
    q=gpd.clip(q,county.geometry)
    q=q.loc[q.geometry.notna() & ~q.geometry.is_empty]
    clipped_total+=len(q)
    q=q.loc[q.MTFCC.isin(vehicle_classes)]
    road_len.append((county.GEOID,float(q.geometry.length.sum()/1000)))
road_df=pd.DataFrame(road_len,columns=['GEOID','mapped_road_km'])
# Land-cover developed footprint. Values 21-24 interpreted as NLCD developed classes (open space through high intensity).
with rasterio.open(b/'landcover_az.tif') as ds:
    win=rasterio.windows.from_bounds(*co.total_bounds,transform=ds.transform).round_offsets().round_lengths()
    arr=ds.read(1,window=win); transform=ds.window_transform(win)
    labels=rasterio.features.rasterize([(mapping(g),i+1) for i,g in enumerate(co.geometry)],out_shape=arr.shape,transform=transform,fill=0,dtype='uint8',all_touched=False)
    dev=[]
    for i,g in enumerate(co.geometry):
        m=(labels==i+1)
        ndev=int(np.count_nonzero(m & np.isin(arr,[21,22,23,24])))
        dev.append((co.iloc[i].GEOID,ndev*ds.res[0]*ds.res[1]/1e6))
dev_df=pd.DataFrame(dev,columns=['GEOID','developed_land_km2'])
# Population file is national; retain Arizona and normalize GEOID to 5 characters.
pop=pd.read_csv(b/'county_population.csv',dtype={'GEOID':str}); pop=pop.loc[pop.state_fips==4].copy(); pop['GEOID']=pop.GEOID.str.zfill(5)
base=co0.loc[co0.STATEFP.astype(str)=='04',['GEOID','NAME','CENSUSAREA']].copy(); base['GEOID']=base.GEOID.astype(str).str.zfill(5)
out=base.merge(pop[['GEOID','population_2024']],on='GEOID',validate='one_to_one').merge(road_df,on='GEOID',validate='one_to_one').merge(dev_df,on='GEOID',validate='one_to_one')
out=out.rename(columns={'NAME':'county_name'})
out['census_land_area_km2']=out.CENSUSAREA*2.589988110336
out['developed_share_pct']=out.developed_land_km2/out.census_land_area_km2*100
out['road_km_per_1000_residents']=out.mapped_road_km/out.population_2024*1000
out['road_km_per_km2_land']=out.mapped_road_km/out.census_land_area_km2
out['road_km_per_km2_developed_land']=out.mapped_road_km/out.developed_land_km2
metric_cols=[('road_km_per_1000_residents','rank_low_per_resident'),('road_km_per_km2_land','rank_low_per_total_land'),('road_km_per_km2_developed_land','rank_low_per_developed_land')]
for metric,rcol in metric_cols:
    out[rcol]=out[metric].rank(method='min',ascending=True).astype(int)
    out[rcol.replace('rank_low','bottom_quartile')]=out[rcol]<=4
out=out.rename(columns={'GEOID':'county_geoid'})
cols=['county_geoid','county_name','population_2024','census_land_area_km2','developed_land_km2','developed_share_pct','mapped_road_km','road_km_per_1000_residents','road_km_per_km2_land','road_km_per_km2_developed_land','rank_low_per_resident','rank_low_per_total_land','rank_low_per_developed_land','bottom_quartile_per_resident','bottom_quartile_per_total_land','bottom_quartile_per_developed_land']
out=out[cols].sort_values('county_name').reset_index(drop=True)
out.to_csv(w/'county_indicators.csv',index=False,float_format='%.4f')
# Gather ranking output for recommendation.
print('counts',len(out),'roads deduplicated',dedup_n,'road features after county clip',clipped_total)
print('bottom four:')
for metric,rcol in metric_cols:
    print(rcol, list(out.nsmallest(4,metric).county_name))
print('rank table:')
print(out.sort_values('rank_low_per_developed_land')[['county_name','rank_low_per_resident','rank_low_per_total_land','rank_low_per_developed_land']].to_string(index=False))
print('correlations',out[[m for m,_ in metric_cols]].corr(method='spearman').round(3).to_dict())
print('csv',w/'county_indicators.csv',(w/'county_indicators.csv').stat().st_size)

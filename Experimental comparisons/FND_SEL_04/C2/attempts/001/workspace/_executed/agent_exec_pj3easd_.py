import os, geopandas as gpd, pandas as pd, numpy as np, rasterio, json, shapely
from rasterio.features import rasterize
from rasterio.windows import from_bounds
from shapely.geometry import mapping
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
roads=gpd.read_file(D+'/roads_az.gpkg'); counties=gpd.read_file(D+'/counties.geojson'); az=counties[counties.STATEFP=='04'].copy().to_crs('EPSG:5070')
rp=roads.to_crs('EPSG:5070')
# source GEOID midpoints, correct CRS comparison
mid=rp[['county_geoid','geometry']].copy(); mid.geometry=rp.geometry.interpolate(.5,normalized=True)
j=gpd.sjoin(mid,az[['GEOID','geometry']],how='left',predicate='within'); mis=(j.GEOID.notna())&(j.GEOID!=j.county_geoid)
print('midpoint QA unmatched/mismatch',j.GEOID.isna().sum(),mis.sum())
# Clip each line to its source attributed county polygon. County IDs are used as mutually exclusive assignment for boundary lines.
polys=dict(zip(az.GEOID,az.geometry)); clipped_len=np.zeros(len(rp),dtype='float64')
for geoid,idx in rp.groupby('county_geoid').groups.items():
 if geoid not in polys: continue
 geomarr=rp.geometry.iloc[list(idx)].array
 clipped=shapely.intersection(geomarr,polys[geoid])
 clipped_len[np.asarray(list(idx),dtype=int)]=shapely.length(clipped)
print('clip totals raw/clipped km',rp.length.sum()/1000,clipped_len.sum()/1000,'out', (rp.length.sum()-clipped_len.sum())/1000)
rp['clip_km']=clipped_len/1000
core={'S1100','S1200','S1400','S1500','S1630','S1640','S1730','S1740','S1750','S1780'}
rp['core_km']=np.where(rp.MTFCC.isin(core),rp.clip_km,0)
lengths=rp.groupby('county_geoid')[['clip_km','core_km']].sum()
# 30m raster categorical summaries
with rasterio.open(D+'/landcover_az.tif') as ds:
 win=from_bounds(*az.total_bounds,transform=ds.transform).round_offsets().round_lengths()
 tr=ds.window_transform(win); arr=ds.read(1,window=win)
 labs=rasterize([(mapping(g),i+1) for i,g in enumerate(az.geometry)],out_shape=arr.shape,transform=tr,fill=0,all_touched=False,dtype='uint8')
 raster_rows=[]
 for i,(_,row) in enumerate(az.iterrows(),start=1):
  x=arr[labs==i]; v,n=np.unique(x,return_counts=True); d=dict(zip(v.tolist(),n.tolist()))
  pixels=len(x); valid=sum(num for k,num in d.items() if k!=0); water=d.get(11,0); developed=sum(d.get(k,0) for k in [21,22,23,24])
  raster_rows.append({'GEOID':row.GEOID,'landcover_pixel_count':pixels,'landcover_zero_count':d.get(0,0),'landcover_valid_pixel_count':valid,'water_pixels_code11':water,'developed_pixels_codes21_24':developed,'landcover_water_km2':water*.0009,'landcover_nonwater_km2':(valid-water)*.0009,'landcover_developed_km2':developed*.0009})
rf=pd.DataFrame(raster_rows)
ap=az[['GEOID','NAME','geometry']].copy(); ap['county_area_km2']=ap.area/1e6; ap=ap.drop(columns='geometry').merge(rf,on='GEOID')
pop=pd.read_csv(D+'/county_population.csv'); pop=pop[pop.state_fips.astype(str).str.zfill(2)=='04'].copy(); pop['GEOID']=pop.GEOID.astype(str).str.zfill(5)
df=ap.merge(pop[['GEOID','population_2024']],on='GEOID',validate='one_to_one')
df['road_length_all_mapped_km']=df.GEOID.map(lengths.clip_km).fillna(0)
df['road_length_vehicle_oriented_km']=df.GEOID.map(lengths.core_km).fillna(0)
df['road_length_nonvehicle_sensitivity_km']=df.road_length_all_mapped_km-df.road_length_vehicle_oriented_km
df['all_road_km_per_100_km2']=100*df.road_length_all_mapped_km/df.county_area_km2
df['vehicle_road_km_per_100_km2']=100*df.road_length_vehicle_oriented_km/df.county_area_km2
df['vehicle_road_km_per_100_km2_nonwater']=100*df.road_length_vehicle_oriented_km/df.landcover_nonwater_km2
df['vehicle_road_km_per_1000_residents']=1000*df.road_length_vehicle_oriented_km/df.population_2024
df['vehicle_road_km_per_100_km2_developed']=100*df.road_length_vehicle_oriented_km/df.landcover_developed_km2
df['developed_area_share_pct']=100*df.landcover_developed_km2/(df.landcover_valid_pixel_count*.0009)
metrics=['road_length_all_mapped_km','vehicle_road_km_per_100_km2','vehicle_road_km_per_1000_residents','vehicle_road_km_per_100_km2_nonwater','vehicle_road_km_per_100_km2_developed']
for m in metrics: df[m+'_low_rank']=df[m].rank(method='min',ascending=True).astype(int)
# write csv
cols=['GEOID','NAME','population_2024','county_area_km2','landcover_nonwater_km2','landcover_developed_km2','developed_area_share_pct','road_length_all_mapped_km','road_length_vehicle_oriented_km','road_length_nonvehicle_sensitivity_km','all_road_km_per_100_km2','vehicle_road_km_per_100_km2','vehicle_road_km_per_100_km2_nonwater','vehicle_road_km_per_1000_residents','vehicle_road_km_per_100_km2_developed']+[m+'_low_rank' for m in metrics]
df[cols].sort_values('NAME').to_csv(W+'/county_indicators.csv',index=False,float_format='%.5f')
# QA output
census=counties[counties.STATEFP=='04'][['GEOID','CENSUSAREA']]
tmp=df.merge(census,on='GEOID'); area_ratio=(tmp.county_area_km2*0.3861021585/tmp.CENSUSAREA)
print('area ratio mean/min/max projected area vs CENSUSAREA',round(area_ratio.mean(),5),round(area_ratio.min(),5),round(area_ratio.max(),5))
print('road lengths total/core km',round(df.road_length_all_mapped_km.sum(),2),round(df.road_length_vehicle_oriented_km.sum(),2),'core share',round(df.road_length_vehicle_oriented_km.sum()/df.road_length_all_mapped_km.sum()*100,3))
print('landcover valid pct',100*df.landcover_valid_pixel_count.sum()/df.landcover_pixel_count.sum(),'zero pixels',df.landcover_zero_count.sum())
print(df[['NAME','population_2024','county_area_km2','road_length_all_mapped_km','vehicle_road_km_per_100_km2','vehicle_road_km_per_1000_residents','vehicle_road_km_per_100_km2_nonwater','vehicle_road_km_per_100_km2_developed']].sort_values('NAME').round(2).to_string(index=False))
for m in metrics: print('BOTTOM',m,df.nsmallest(4,m)[['NAME',m]].round(2).to_dict('records'))
print('overlap bottom quartile w/ area', {m:sorted(set(df.nsmallest(4,m).NAME)&set(df.nsmallest(4,'vehicle_road_km_per_100_km2').NAME)) for m in metrics})
print('population extreme',df.nsmallest(4,'vehicle_road_km_per_1000_residents')[['NAME','vehicle_road_km_per_1000_residents']].round(2).to_dict('records'),df.nlargest(4,'vehicle_road_km_per_1000_residents')[['NAME','vehicle_road_km_per_1000_residents']].round(2).to_dict('records'))
print('nonroad lengths',rp.groupby('MTFCC').clip_km.sum().sort_values(ascending=False).round(1).to_dict())
# Update state
state=json.load(open(W+'/skill_task_state.json')); state['definitions']['roads']='All centerline features reported as mapped inventory; primary planning denominator includes MTFCC S1100, S1200, S1400, S1500, S1630, S1640, S1730, S1740, S1750, S1780; excludes S1710, S1720, S1820 as pedestrian/stair/bicycle oriented from main vehicular measure.'; state['selected_method']='Reproject to EPSG:5070. Clip each feature to its source county_geoid polygon (source attribution resolves boundary-line assignment), calculate core/all length, compare km/100 km2 total polygon, km/1,000 supplied 2024 population; rasterize counties to 30m land-cover raster for non-water and built-up sensitivity denominators.'; state['verified_evidence'].update({'road_midpoint_county_assignment':{'unmatched':int(j.GEOID.isna().sum()),'mismatched':int(mis.sum()),'note':'unmatched/mismatched midpoints clipped to source-attributed county polygon; source GEOID governs assignment; no geometrical piece duplicated'},'road_geometry_QA':{'feature_count':len(rp),'null':int(rp.geometry.isna().sum()),'empty':int(rp.geometry.is_empty.sum()),'invalid':int((~rp.geometry.is_valid).sum()),'zero_length':int((rp.length==0).sum()),'raw_km':round(float(rp.length.sum()/1000),3),'within_county_clipped_km':round(float(rp.clip_km.sum()),3),'vehicle_core_km':round(float(rp.core_km.sum()),3),'core_MTFCC':sorted(core),'excluded_MTFCC':sorted(set(roads.MTFCC.unique())-core)},'area_QA':{'EPSG:5070 area vs Census CENSUSAREA ratio mean_min_max':[round(float(area_ratio.mean()),5),round(float(area_ratio.min()),5),round(float(area_ratio.max()),5)]},'raster_area_QA':{'counties':15,'pixel_size_m':30,'zero_code_pixels':int(df.landcover_zero_count.sum()),'valid_pixel_coverage_pct':round(float(df.landcover_valid_pixel_count.sum()/df.landcover_pixel_count.sum()*100),5),'legend':'not included; class interpretation provisional NLCD-like'},'outputs':{'county_indicators.csv':W+'/county_indicators.csv'},'metric_results':{m:df.nsmallest(4,m).NAME.tolist() for m in metrics}}); state['completed_operations']=['input inventory and schema/CRS inspection','road class, geometry and source county attribution QA','projected line clipping by source-assigned county and length aggregation','county area comparison against supplied Census area field','county population and 30m landcover data aggregation','calculated five indicator sensitivities and low-rank order','wrote county_indicators.csv']; state['next_action']='Draft recommendation, validate output rows, metric values, ranks and assumptions.'; json.dump(state,open(W+'/skill_task_state.json','w'),indent=2)

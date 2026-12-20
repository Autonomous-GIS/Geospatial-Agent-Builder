import os, geopandas as gpd, pandas as pd, numpy as np, rasterio, json
from rasterio.features import rasterize
from rasterio.windows import from_bounds
from shapely.geometry import mapping
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
roads=gpd.read_file(D+'/roads_az.gpkg'); counties=gpd.read_file(D+'/counties.geojson'); az=counties[counties.STATEFP=='04'].copy().to_crs('EPSG:5070')
# QA road midpoint county attribution in matching projected CRS
rp=roads.to_crs('EPSG:5070')
mid=rp[['county_geoid','geometry']].copy(); mid.geometry=rp.geometry.interpolate(0.5,normalized=True)
j=gpd.sjoin(mid,az[['GEOID','geometry']],how='left',predicate='within')
mis=((j.GEOID.notna())&(j.GEOID!=j.county_geoid))
print('midpoints',len(j),'unmatched',int(j.GEOID.isna().sum()),'mismatch',int(mis.sum()),'multi',int(j.index.value_counts().gt(1).sum()))
# Geometry QA
print('roads empty/null/invalid/zero',int(rp.geometry.is_empty.sum()),int(rp.geometry.isna().sum()),int((~rp.geometry.is_valid).sum()),int((rp.length==0).sum()))
# lengths by county and class
rp['length_km']=rp.length/1000
lengths=rp.groupby(['county_geoid','MTFCC']).length_km.sum().unstack(fill_value=0)
core={'S1100','S1200','S1400','S1500','S1630','S1640','S1730','S1740','S1750','S1780'}
alllen=rp.groupby('county_geoid').length_km.sum()
corelen=rp[rp.MTFCC.isin(core)].groupby('county_geoid').length_km.sum()
# landcover raster sample class counts, center pixel assigned counties
with rasterio.open(D+'/landcover_az.tif') as ds:
 win=from_bounds(*az.total_bounds,transform=ds.transform).round_offsets().round_lengths()
 tr=ds.window_transform(win); arr=ds.read(1,window=win)
 labs=rasterize([(mapping(g),i+1) for i,g in enumerate(az.geometry)],out_shape=arr.shape,transform=tr,fill=0,all_touched=False,dtype='uint8')
 raster_rows=[]
 for i,(_,row) in enumerate(az.iterrows(),start=1):
  x=arr[labs==i]; v,n=np.unique(x,return_counts=True); d=dict(zip(v.tolist(),n.tolist()))
  pixels=len(x); valid=sum(nv for k,nv in d.items() if k!=0); water=d.get(11,0); developed=sum(d.get(k,0) for k in [21,22,23,24])
  raster_rows.append({'GEOID':row.GEOID,'landcover_pixel_count':pixels,'landcover_zero_count':d.get(0,0),'landcover_valid_pixel_count':valid,'water_pixels_code11':water,'developed_pixels_codes21_24':developed,'landcover_water_km2':water*.0009,'landcover_nonwater_km2':(valid-water)*.0009,'landcover_developed_km2':developed*.0009})
rf=pd.DataFrame(raster_rows)
# spatial county areas
ap=az.copy(); ap['county_area_km2']=ap.area/1e6
ap=ap[['GEOID','NAME','county_area_km2']].merge(rf,on='GEOID')
pop=pd.read_csv(D+'/county_population.csv'); pop=pop[pop.state_fips.astype(str).str.zfill(2)=='04'].copy(); pop['GEOID']=pop.GEOID.astype(str).str.zfill(5)
print('population',pop.shape,pop.GEOID.nunique(),pop[['GEOID','population_2024']].head().to_dict('records'))
df=ap.merge(pop[['GEOID','population_2024']],on='GEOID',validate='one_to_one')
df['road_length_all_mapped_km']=df.GEOID.map(alllen).fillna(0)
df['road_length_vehicle_oriented_km']=df.GEOID.map(corelen).fillna(0)
df['road_length_nonvehicle_sensitivity_km']=df.road_length_all_mapped_km-df.road_length_vehicle_oriented_km
# indicators
df['all_road_km_per_100_km2']=df.road_length_all_mapped_km/df.county_area_km2*100
df['vehicle_road_km_per_100_km2']=df.road_length_vehicle_oriented_km/df.county_area_km2*100
df['vehicle_road_km_per_100_km2_nonwater']=df.road_length_vehicle_oriented_km/df.landcover_nonwater_km2*100
df['vehicle_road_km_per_1000_residents']=df.road_length_vehicle_oriented_km/df.population_2024*1000
df['vehicle_road_km_per_100_km2_developed']=df.road_length_vehicle_oriented_km/df.landcover_developed_km2*100
df['developed_area_share_pct']=df.landcover_developed_km2/df.landcover_valid_pixel_count*.0009*100 # denominator valid area
# ranks 1 is least mapped provision on each measure
for metric in ['road_length_all_mapped_km','vehicle_road_km_per_100_km2','vehicle_road_km_per_1000_residents','vehicle_road_km_per_100_km2_nonwater','vehicle_road_km_per_100_km2_developed']:
 df[metric+'_low_rank']=df[metric].rank(method='min',ascending=True).astype(int)
# focus summary ranks and all counties
cols=['GEOID','NAME','population_2024','county_area_km2','landcover_nonwater_km2','landcover_developed_km2','developed_area_share_pct','road_length_all_mapped_km','road_length_vehicle_oriented_km','road_length_nonvehicle_sensitivity_km','all_road_km_per_100_km2','vehicle_road_km_per_100_km2','vehicle_road_km_per_100_km2_nonwater','vehicle_road_km_per_1000_residents','vehicle_road_km_per_100_km2_developed']
for m in ['road_length_all_mapped_km','vehicle_road_km_per_100_km2','vehicle_road_km_per_1000_residents','vehicle_road_km_per_100_km2_nonwater','vehicle_road_km_per_100_km2_developed']: cols.append(m+'_low_rank')
df[cols].sort_values('NAME').to_csv(W+'/county_indicators.csv',index=False,float_format='%.5f')
print('County area consistency ratios sqmi census vs projection',((df.county_area_km2*0.3861021585)/(az.merge(counties[['GEOID','CENSUSAREA']],on='GEOID').CENSUSAREA.values)).round(3).tolist())
print(df[['NAME','road_length_all_mapped_km','vehicle_road_km_per_100_km2','vehicle_road_km_per_1000_residents','vehicle_road_km_per_100_km2_nonwater','vehicle_road_km_per_100_km2_developed']].sort_values('vehicle_road_km_per_100_km2').round(2).to_string(index=False))
for m in ['road_length_all_mapped_km','vehicle_road_km_per_100_km2','vehicle_road_km_per_1000_residents','vehicle_road_km_per_100_km2_nonwater','vehicle_road_km_per_100_km2_developed']:
 print('LOW',m,df.nsmallest(5,m)[['NAME',m]].round(2).to_dict('records'))
print('top per capita',df.nlargest(5,'vehicle_road_km_per_1000_residents')[['NAME','vehicle_road_km_per_1000_residents']].round(2).to_dict('records'))
print('core percentages',round(corelen.sum()/alllen.sum()*100,4),'all km',alllen.sum(),'core km',corelen.sum())
print('raster zeros',df.landcover_zero_count.sum(),'within counties pix',df.landcover_pixel_count.sum(),'valid%',(df.landcover_valid_pixel_count.sum()/df.landcover_pixel_count.sum()*100))
print('classwise five county sample',df[['NAME','landcover_nonwater_km2','landcover_developed_km2','developed_area_share_pct']].sort_values('NAME').round(3).to_string(index=False))
# update record
state=json.load(open(W+'/skill_task_state.json')); state['verified_evidence'].update({'road_midpoint_county_assignment':{'unmatched':int(j.GEOID.isna().sum()),'mismatched':int(mis.sum()),'multiple_county_matches':int(j.index.value_counts().gt(1).sum()),'note':'midpoints in EPSG:5070; no mismatch; does not test boundary-crossing pieces'},'road_geometry_QA':{'feature_count':len(rp),'null':int(rp.geometry.isna().sum()),'empty':int(rp.geometry.is_empty.sum()),'invalid':int((~rp.geometry.is_valid).sum()),'zero_length':int((rp.length==0).sum()),'total_centerline_km':round(float(alllen.sum()),3),'vehicle_oriented_km':round(float(corelen.sum()),3),'vehicle_filter_MTFCC':sorted(core)},'raster_area_QA':{'counties':15,'pixel_size_m':30,'zero_code_pixels_within_counties':int(df.landcover_zero_count.sum()),'valid_pixel_coverage_pct':round(float(df.landcover_valid_pixel_count.sum()/df.landcover_pixel_count.sum()*100),4),'raster_interpretation':'NLCD-like category mapping provisionally assumed; no legend supplied'},'outputs':{'county_indicators.csv':W+'/county_indicators.csv'},'metric_results':{m:df.nsmallest(5,m).NAME.tolist() for m in ['road_length_all_mapped_km','vehicle_road_km_per_100_km2','vehicle_road_km_per_1000_residents','vehicle_road_km_per_100_km2_nonwater','vehicle_road_km_per_100_km2_developed']}}); state['completed_operations']=['input inventory and schema/CRS inspection','road class, geometry and source county attribution QA; midpoint validation','projected centerline length aggregation by county and MTFCC','county area and 30m landcover pixel summary','calculated and ranked absolute, area-normalized and population-normalized metrics','wrote county_indicators.csv']; state['next_action']='Interpret rankings, document recommendation and validation caveats, then validate CSV and recommendation.'; json.dump(state,open(W+'/skill_task_state.json','w'),indent=2)

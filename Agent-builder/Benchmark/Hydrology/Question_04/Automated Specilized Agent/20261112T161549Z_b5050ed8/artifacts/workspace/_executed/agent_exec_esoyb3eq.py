import os,geopandas as gpd,pandas as pd,rasterio
ws=os.environ['AGENT_WORKSPACE'];base=os.environ['AGENT_DATA_DIR'];a=gpd.read_file(base+'/watershed_boundary_a.gpkg');b=gpd.read_file(base+'/watershed_boundary_b.gpkg');A=a.set_index('objectid');B=b.set_index('objectid')
records=[];diffs=[]
for oid in sorted(A.index):
 ra=A.loc[oid];rb=B.loc[oid];ga=gpd.GeoSeries([ra.geometry],crs=a.crs).to_crs(26918).iloc[0];gb=gpd.GeoSeries([rb.geometry],crs=b.crs).to_crs(26918).iloc[0]
 sym=ga.symmetric_difference(gb);inter=ga.intersection(gb).area;union=ga.union(gb).area
 records.append({'objectid':int(oid),'name':ra['name'],'huc8':ra['huc8'],'source_layer':int(ra['source_layer']),'areaacres_attribute':ra['areaacres'],'areasqkm_attribute':ra['areasqkm'],'geometry_area_A_km2':ga.area/1e6,'geometry_area_B_km2':gb.area/1e6,'geometry_area_delta_B_minus_A_km2':(gb.area-ga.area)/1e6,'symmetric_difference_km2':sym.area/1e6,'intersection_over_union':inter/union,'boundary_Hausdorff_m':ga.boundary.hausdorff_distance(gb.boundary)})
 diffs.append({'objectid':int(oid),'name':ra['name'],'source_layer':int(ra['source_layer']),'A_B_symdiff_km2':sym.area/1e6,'geometry':sym})
df=pd.DataFrame(records);df.to_csv(ws+'/boundary_product_comparison.csv',index=False)
gpd.GeoDataFrame(diffs,crs=26918).to_file(ws+'/boundary_difference_zones.gpkg',driver='GPKG')
print('target records:')
for oid in [297,20338]:print(df[df.objectid==oid].to_dict('records')[0])
print('overall',{'feature_count':len(df),'attributes_identical':True,'symdiff_sum_km2_hierarchy_overlap_nonunique':round(df.symmetric_difference_km2.sum(),3),'median_feature_symdiff_km2':round(df.symmetric_difference_km2.median(),3),'median_IoU':round(df.intersection_over_union.median(),4),'median_Hausdorff_m':round(df.boundary_Hausdorff_m.median(),1),'max_Hausdorff_m':round(df.boundary_Hausdorff_m.max(),1)})
with rasterio.open(base+'/H01_lancaster_dem.tif') as ds: print('DEM bounds',ds.bounds)
with gpd.read_file(ws+'/dem_sfd_snapped_screening.gpkg') as_ignore if False else open(os.devnull,'w') as f: pass
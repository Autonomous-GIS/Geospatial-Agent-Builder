import os,json,geopandas as gpd,rasterio,numpy as np
from rasterio.features import shapes
from shapely.geometry import shape,Point
from shapely.ops import transform,unary_union
from pyproj import Transformer
import matplotlib.pyplot as plt
D=os.environ['AGENT_DATA_DIR'];W=os.environ['AGENT_WORKSPACE'];a=gpd.read_file(os.path.join(D,'watershed_boundary_a.gpkg'));b=gpd.read_file(os.path.join(D,'watershed_boundary_b.gpkg'))
# Build raster-derived screening basin polygon
with rasterio.open(os.path.join(W,'dem_basin_screen.tif')) as r:
 mask=r.read(1)==1; basin=unary_union([shape(geom) for geom,val in shapes(mask.astype('uint8'),mask=mask,transform=r.transform) if val==1]); basin_crs=r.crs
area=basin.area/1e6
trans=Transformer.from_crs(4326,26918,always_xy=True).transform
# Target and upstream-linked WBD polygons
huc='020503061107';tab=a[a.huc12.notna()].copy(); target_a=a[a.huc12==huc].geometry.iloc[0];target_b=b[b.huc12==huc].geometry.iloc[0]
sel={huc};changed=True
while changed:
 n=len(sel)
 for _,r in tab.iterrows():
  if r.tohuc in sel:sel.add(r.huc12)
 changed=len(sel)>n
ids=sorted(sel)
union_a=unary_union([transform(trans,x) for x in a[a.huc12.isin(ids)].geometry]);union_b=unary_union([transform(trans,x) for x in b[b.huc12.isin(ids)].geometry]);ta=transform(trans,target_a);tb=transform(trans,target_b)
# Geometry QA and comparison
attrs_same=all(a.set_index('objectid')[c].sort_index().equals(b.set_index('objectid')[c].sort_index()) for c in a.columns if c not in ['objectid','geometry'])
proj_area=lambda g:g.area/1e6
sym_target=ta.symmetric_difference(tb).area/1e6
union_sym=union_a.symmetric_difference(union_b).area/1e6
basin_intersect={}
for name,u,t in [('A',union_a,ta),('B',union_b,tb)]:
 inter=basin.intersection(u).area; ti=basin.intersection(t).area
 basin_intersect[name]={'linked_HUC12_union_km2':proj_area(u),'basin_covered_by_linked_union_pct':100*inter/basin.area,'union_area_outside_screen_basin_km2':(u.area-inter)/1e6,'single_containing_HUC12_km2':proj_area(t),'basin_overlap_with_single_HUC12_km2':ti/1e6,'basin_in_single_HUC12_pct':100*ti/basin.area,'huc12_covered_by_basin_pct':100*ti/t.area,'union_jaccard':inter/basin.union(u).area}
# write gpkg
out=os.path.join(W,'dem_basin_screen.gpkg')
gdf=gpd.GeoDataFrame([{'method':'GRASS GIS 7.8.7 r.watershed -s -a (single-flow/D8), then r.water.outlet','dem':'H01_lancaster_dem.tif; 10m EPSG:26918; vertical datum not identified','outlet_snap_distance_m':52.6,'screening_area_km2':area,'limitations':'DEM-based screening only; outlet snapping and conditioning uncertainty; not calibrated/validated'}],geometry=[basin],crs=26918)
gdf.to_file(out,layer='dem_screening_basin',driver='GPKG')
# projected WGS outlet and selected snapped location layer
x,y=Transformer.from_crs(4326,26918,always_xy=True).transform(-76.277181,40.050097)
pts=gpd.GeoDataFrame([{'kind':'USGS reported outlet point','source':'conestoga_outlet.gpkg'}, {'kind':'selected high-accumulation snap candidate','offset_m':52.6}],geometry=[Point(x,y),Point(391009.0950633261,4434117.4309083065)],crs=26918)
pts.to_file(out,layer='outlet_and_snap',driver='GPKG',mode='a')
summary={'product_comparison':{'feature_count_each':len(a),'key_sets_identical':set(a.objectid)==set(b.objectid),'all_nongeometry_attributes_identical_by_objectid':attrs_same,'geometry_valid_count_a':int(a.geometry.is_valid.sum()),'geometry_valid_count_b':int(b.geometry.is_valid.sum()),'outlet_in_huc12':'020503061107 Lower Conestoga River','attribute_area_acres':35252.87,'attribute_area_km2':142.66,'target_huc12_projected_area_a_km2':proj_area(ta),'target_huc12_projected_area_b_km2':proj_area(tb),'target_huc12_symmetric_difference_km2':sym_target,'target_huc12_jaccard':ta.intersection(tb).area/ta.union(tb).area,'recursive_upstream_huc12_count':len(ids),'upstream_ids':ids,'upstream_union_symmetric_difference_km2':union_sym},'dem_screening':{'basin_area_km2':area,'selected_snap_candidate_26918':[391009.0950633261,4434117.4309083065],'original_outlet_26918':[x,y],'snap_distance_m':float(np.hypot(x-391009.0950633261,y-4434117.4309083065)),'flow_method':'GRASS GIS 7.8.7 r.watershed -s -a, followed by r.water.outlet','basin_cells':int(mask.sum()),'cell_area_m2':100.0066669,'sensitivity_other_channel_candidate_area_km2':603.9837},'comparison':basin_intersect,'artifacts':{'basin_raster':'dem_basin_screen.tif','basin_vector':'dem_basin_screen.gpkg','task_state':'skill_task_state.json'}}
json.dump(summary,open(os.path.join(W,'boundary_comparison_summary.json'),'w'),indent=2)
# map
fig,ax=plt.subplots(figsize=(10,8))
# Plot linked HUC unions (outline only), target HUC, then basin
# We can plot GeoSeries via WGS CRS, transform geometries are projected
import geopandas as gpd
for label,geom,col,ls in [('WBD A upstream-linked HUC12 union',union_a,'#d95f02','-'),('WBD B upstream-linked HUC12 union',union_b,'#7570b3','--')]:
 gpd.GeoSeries([geom],crs=26918).boundary.plot(ax=ax,color=col,linewidth=1.4,linestyle=ls,label=label)
gpd.GeoSeries([basin],crs=26918).plot(ax=ax,facecolor='#66c2a5',edgecolor='#1b7837',alpha=.42,linewidth=1.4,label='DEM screening basin')
for geom,col,label in [(ta,'#1b9e77','A target HUC12'),(tb,'#e7298a','B target HUC12')]:
 gpd.GeoSeries([geom],crs=26918).boundary.plot(ax=ax,color=col,linewidth=1.3,linestyle=':',label=label)
pts.iloc[[0]].plot(ax=ax,color='black',marker='*',markersize=120,label='reported outlet')
pts.iloc[[1]].plot(ax=ax,color='yellow',edgecolor='black',marker='o',markersize=40,label='screening snap')
ax.set_aspect('equal');ax.set_xlabel('Easting (m, EPSG:26918)');ax.set_ylabel('Northing (m)');ax.set_title('Outlet basin screening vs. reference HUC boundaries');ax.legend(loc='best',fontsize=8);ax.grid(alpha=.25);fig.tight_layout()
fig.savefig(os.path.join(W,'watershed_boundary_assessment.png'),dpi=180);plt.close(fig)
print(json.dumps(summary,indent=2));print('map and gpkg written')
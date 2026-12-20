import os,json,geopandas as gpd,rasterio,glob
ws=os.environ['AGENT_WORKSPACE'];print('workspace',ws)
for n in ['boundary_outlet_assessment.md','boundary_product_comparison.csv','boundary_difference_zones.gpkg','outlet_upstream_huc12_members.csv','upstream_HUC12_union_A.gpkg','upstream_HUC12_union_B.gpkg','upstream_HUC12_network_A.gpkg','upstream_HUC12_network_B.gpkg','dem_sfd_snapped_screening.gpkg','dem_basin_snap.tif','dem_basin.tif','dem_accumulation.tif','skill_task_state.json']:
 p=os.path.join(ws,n);print(n,os.path.exists(p),os.path.getsize(p) if os.path.exists(p) else None)
state=json.load(open(ws+'/skill_task_state.json'));print('state conclusion:',state['conclusion']);print('state gates',state['validation_gates'])
for n in ['upstream_HUC12_union_A.gpkg','upstream_HUC12_union_B.gpkg','dem_sfd_snapped_screening.gpkg']:
 f=os.path.join(ws,n); g=gpd.read_file(f);print(n,'count',len(g),'crs',g.crs,'area km2',g.to_crs(26918).geometry.area.sum()/1e6,'valid',g.geometry.is_valid.all(),'attrs',list(g.columns))

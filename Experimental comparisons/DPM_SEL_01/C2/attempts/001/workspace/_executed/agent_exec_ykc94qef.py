import os,pathlib,geopandas as gpd
out=pathlib.Path(os.environ['AGENT_WORKSPACE']); gp=out/'az_hospitals.gpkg'
h=gpd.read_file(gp,layer='hospitals'); c=gpd.read_file(gp,layer='county_summary')
h=h.drop(columns=['beds_reported','is_open','is_closed'],errors='ignore')
gp.unlink()
h.to_file(gp,layer='hospitals',driver='GPKG',index=False)
c.to_file(gp,layer='county_summary',driver='GPKG',mode='a',index=False)
# reopen clean deliverable
h2=gpd.read_file(gp,layer='hospitals');c2=gpd.read_file(gp,layer='county_summary')
print('readback',len(h2),len(c2),'layers crs',h2.crs,c2.crs,'fields',h2.columns.tolist())
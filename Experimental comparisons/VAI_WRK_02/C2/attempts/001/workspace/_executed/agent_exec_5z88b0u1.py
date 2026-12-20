import os,pathlib,rasterio
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for name in ['landcover_az.tif','elevation_az.tif']:
 with rasterio.open(root/name) as s:
  gcps,gcp_crs=s.gcps
  print(name,{'crs':s.crs.to_string() if s.crs else None,'transform':tuple(s.transform),'bounds':tuple(s.bounds),'gcps_count':len(gcps),'gcp_crs':str(gcp_crs),'rpcs_present':s.rpcs is not None,'descriptions':s.descriptions,'units':s.units,'nodata':s.nodata,'maskflags':[[f.name for f in band] for band in s.mask_flag_enums],'tags':s.tags()})

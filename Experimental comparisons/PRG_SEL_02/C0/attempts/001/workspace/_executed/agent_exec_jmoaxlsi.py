import os,sys,time
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
sys.path.insert(0,str(ws))
from developed_area import calculate_developed_share,write_validation_csv
start=time.time()
r=calculate_developed_share(data/'landcover_az.tif',data/'tracts_az.gpkg',county_geoid='04013',layer='tracts')
print('computed',len(r),'sec',round(time.time()-start,2),'sum pixels',int(r.valid_pixel_count.sum()),int(r.developed_pixel_count.sum()))
out=ws/'maricopa_developed.gpkg'
r.to_file(out,layer='developed_share',driver='GPKG',index=False)
write_validation_csv(r,ws/'validation.csv')
print('outputs',out.stat().st_size,(ws/'validation.csv').stat().st_size)
print(r[['GEOID','valid_pixel_count','developed_pixel_count','developed_share']].head().to_string(index=False))
